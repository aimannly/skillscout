"""Antarmuka CLI interaktif dan multi-agent untuk SkillScout."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Callable, Sequence

from skillscout import __version__
from skillscout.github_client import CURATED_REPOS, GitHubAPIError, GitHubSkillClient
from skillscout.installer import (
    SkillBlockedError,
    install_skill_bundle,
    load_lockfile,
    remove_skill,
    verify_installed_skills,
)
from skillscout.models import AgentTarget, ProjectProfile, SkillCandidate
from skillscout.scanner import scan_project
from skillscout.scorer import rank_candidates
from skillscout.security import audit_skill_files
from skillscout.targets import AGENT_TARGETS, resolve_targets


def _parse_selection(raw: str, max_index: int) -> list[int]:
    """Mengurai input pilihan nomor seperti '1,3' atau '1-3' atau 'all' menjadi indeks 0-based."""
    cleaned = raw.strip().lower()
    if not cleaned or cleaned in ("n", "no", "q", "quit", "0"):
        return []
    if cleaned in ("all", "a", "*"):
        return list(range(max_index))

    indices: list[int] = []
    for part in cleaned.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            start_s, _, end_s = token.partition("-")
            if start_s.isdigit() and end_s.isdigit():
                start_i, end_i = int(start_s), int(end_s)
                for num in range(min(start_i, end_i), max(start_i, end_i) + 1):
                    if 1 <= num <= max_index and (num - 1) not in indices:
                        indices.append(num - 1)
        elif token.isdigit():
            num = int(token)
            if 1 <= num <= max_index and (num - 1) not in indices:
                indices.append(num - 1)
    return indices


def _print_profile(profile: ProjectProfile) -> None:
    print(f"Proyek : {profile.root}")
    print(f"Bahasa : {', '.join(profile.languages) or '-'}")
    print(f"Framework: {', '.join(profile.frameworks) or '-'}")
    print(f"Tools  : {', '.join(profile.tools) or '-'}")
    print(f"Agent terdeteksi : {', '.join(profile.detected_agents) or 'belum ada (default: agents)'}")
    print(f"Skill terpasang  : {', '.join(profile.installed_skills) or '-'}")


def _prompt_targets(
    project_root: Path,
    explicit_targets: list[str] | None,
    input_fn: Callable[[str], str],
    auto_mode: bool,
) -> list[AgentTarget]:
    if explicit_targets or auto_mode:
        return resolve_targets(explicit_targets, project_root)

    default_targets = resolve_targets(None, project_root)
    default_keys = ",".join(t.key for t in default_targets)
    print("\nTarget folder AI agent yang tersedia:")
    for key, target in AGENT_TARGETS.items():
        marker = " [terdeteksi]" if key in [t.key for t in default_targets] else ""
        print(f"  - {key:<10} -> {target.relative_dir}{marker}")

    answer = input_fn(
        f"Pilih target (pisahkan dengan koma, 'all', atau Enter untuk [{default_keys}]): "
    ).strip()
    if not answer:
        return default_targets
    return resolve_targets([answer], project_root)


def _install_selected(
    project_root: Path,
    selected: list[SkillCandidate],
    targets: list[AgentTarget],
    client: GitHubSkillClient,
) -> int:
    installed_count = 0
    for cand in selected:
        print(f"\nMengunduh & mengaudit '{cand.name}' dari {cand.identifier}...")
        try:
            sha, files = client.download_skill_bundle(cand)
        except GitHubAPIError as exc:
            print(f"  [GAGAL] {exc}")
            continue

        try:
            entry, report = install_skill_bundle(
                project_root=project_root,
                candidate=cand,
                commit_sha=sha,
                files=files,
                targets=targets,
            )
        except SkillBlockedError as exc:
            print(f"  [DIBLOKIR] {exc}")
            for finding in exc.report.findings:
                print(
                    f"    - [{finding.severity.upper()}] {finding.file_path}: {finding.message}"
                )
            continue

        installed_count += 1
        target_dirs = ", ".join(AGENT_TARGETS[t].relative_dir for t in entry.targets)
        print(
            f"  [TERPASANG] {entry.name} @ {entry.commit_sha[:8]} "
            f"(audit: {report.status}, berkas: {len(entry.files)}) -> {target_dirs}"
        )
        for finding in report.findings:
            print(f"    ! [{finding.severity.upper()}] {finding.file_path}: {finding.message}")
    return installed_count


def cmd_scan(args: argparse.Namespace) -> int:
    profile = scan_project(Path(args.path))
    _print_profile(profile)
    return 0


def cmd_discover(
    args: argparse.Namespace,
    *,
    client: GitHubSkillClient | None = None,
    input_fn: Callable[[str], str] = input,
) -> int:
    project_root = Path(args.path).resolve()
    profile = scan_project(project_root)
    _print_profile(profile)

    gh = client or GitHubSkillClient()
    curated = tuple(args.repo) if args.repo else CURATED_REPOS

    print("\nMencari skill yang cocok di GitHub...")
    raw_candidates = gh.discover_for_profile(
        profile,
        extra_query=args.query or "",
        curated_repos=curated,
        include_github_search=not args.curated_only,
        max_repos=args.max_repos,
    )
    ranked = rank_candidates(raw_candidates, profile, exclude_installed=not args.include_installed)
    top_candidates = ranked[: args.limit]

    if not top_candidates:
        print("Tidak ada kandidat skill baru yang cocok ditemukan.")
        return 0

    print("\nKandidat skill yang direkomendasikan:")
    for idx, cand in enumerate(top_candidates, start=1):
        # Audit cepat pada SKILL.md yang sudah diunduh saat discovery
        quick_audit = audit_skill_files(cand.name, {"SKILL.md": cand.skill_md_content})
        signals = ", ".join(cand.matched_signals) or "umum"
        desc = (cand.description[:72] + "...") if len(cand.description) > 75 else cand.description
        print(
            f"  {idx:>2}. {cand.name:<24} | skor {cand.score:>5.1f} | "
            f"{quick_audit.status:<7} | *{cand.stars:<5} | cocok: {signals}"
        )
        print(f"      {cand.identifier} — {desc}")

    if args.dry_run:
        return 0

    if args.auto:
        selected = [
            cand
            for cand in top_candidates
            if cand.score >= args.min_score
            and not audit_skill_files(cand.name, {"SKILL.md": cand.skill_md_content}).is_blocked
        ][: args.max_install]
        if not selected:
            print(f"\nTidak ada kandidat dengan skor >= {args.min_score} yang lolos audit.")
            return 0
        print(f"\nMode otomatis memilih {len(selected)} skill teratas.")
    else:
        raw_choice = input_fn(
            "\nPilih nomor skill untuk dipasang (contoh: 1,3 atau 1-2 atau 'all', Enter untuk batal): "
        )
        chosen_indices = _parse_selection(raw_choice, len(top_candidates))
        if not chosen_indices:
            print("Pemasangan dibatalkan.")
            return 0
        selected = [top_candidates[i] for i in chosen_indices]

    targets = _prompt_targets(project_root, args.target, input_fn, args.auto)
    installed = _install_selected(project_root, selected, targets, gh)
    print(f"\nSelesai: {installed} skill terpasang dan tercatat di skills-lock.json.")
    return 0


def cmd_add(
    args: argparse.Namespace,
    *,
    client: GitHubSkillClient | None = None,
    input_fn: Callable[[str], str] = input,
) -> int:
    project_root = Path(args.path).resolve()
    spec = args.source.strip()
    if ":" in spec:
        repo, _, skill_path = spec.partition(":")
    else:
        repo, skill_path = spec, ""

    gh = client or GitHubSkillClient()
    try:
        candidates = gh.discover_from_repo(repo, source="github", limit=50)
    except GitHubAPIError as exc:
        print(f"Gagal membaca repo {repo}: {exc}", file=sys.stderr)
        return 1

    if skill_path:
        clean_path = skill_path.strip("/")
        matched = [
            c for c in candidates if c.skill_path == clean_path or c.name.lower() == clean_path.lower()
        ]
    else:
        matched = candidates

    if not matched:
        print(f"Skill '{spec}' tidak ditemukan di {repo}.", file=sys.stderr)
        return 1

    if len(matched) > 1 and not args.auto:
        print(f"\nDitemukan {len(matched)} skill di {repo}:")
        for idx, cand in enumerate(matched, start=1):
            print(f"  {idx:>2}. {cand.name:<24} ({cand.skill_path or 'root'})")
        choice = input_fn("Pilih nomor skill untuk dipasang (contoh: 1,2 atau 'all'): ")
        indices = _parse_selection(choice, len(matched))
        if not indices:
            print("Pemasangan dibatalkan.")
            return 0
        selected = [matched[i] for i in indices]
    else:
        selected = matched

    targets = _prompt_targets(project_root, args.target, input_fn, args.auto)
    installed = _install_selected(project_root, selected, targets, gh)
    print(f"\nSelesai: {installed} skill terpasang.")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    project_root = Path(args.path).resolve()
    lock_data = load_lockfile(project_root)
    skills = lock_data.get("skills", {})
    if not skills:
        print("Belum ada skill yang tercatat di skills-lock.json.")
        return 0

    for name, meta in sorted(skills.items()):
        targets = ", ".join(meta.get("targets", []))
        sha = str(meta.get("commit_sha", ""))[:8]
        status = meta.get("audit_status", "UNKNOWN")
        print(f"- {name:<24} | {meta.get('repo')}@{sha} | audit: {status} | target: {targets}")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    project_root = Path(args.path).resolve()
    issues = verify_installed_skills(project_root)
    if not issues:
        print("Semua skill terpasang sesuai hash SHA-256 di skills-lock.json.")
        return 0

    print("Ditemukan ketidaksesuaian integritas:")
    for issue in issues:
        print(f"  - {issue}")
    return 1


def cmd_remove(args: argparse.Namespace) -> int:
    project_root = Path(args.path).resolve()
    removed = remove_skill(project_root, args.name)
    if not removed:
        print(f"Skill '{args.name}' tidak ditemukan di repo.")
        return 1
    print(f"Skill '{args.name}' dihapus dari:")
    for path in removed:
        print(f"  - {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="skillscout",
        description="Cari, audit keamanan, dan pasang AI agent skills dari GitHub ke repo proyek (multi-agent).",
    )
    parser.add_argument("--version", action="version", version=f"skillscout {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Pindai stack proyek, agent terdeteksi, dan skill terpasang.")
    p_scan.add_argument("path", nargs="?", default=".", help="Direktori repo proyek (default: .)")

    p_disc = sub.add_parser(
        "discover",
        help="Cari skill cocok di GitHub lalu pasang secara interaktif (atau --auto).",
    )
    p_disc.add_argument("path", nargs="?", default=".", help="Direktori repo proyek (default: .)")
    p_disc.add_argument("-q", "--query", default="", help="Kata kunci tambahan untuk pencarian GitHub")
    p_disc.add_argument(
        "-t",
        "--target",
        action="append",
        help="Target agent (agents, claude, opencode, cursor, codex, gemini, antigravity, all). Bisa diulang/koma.",
    )
    p_disc.add_argument("--repo", action="append", help="Override daftar repo kurasi (owner/repo)")
    p_disc.add_argument("--curated-only", action="store_true", help="Cari hanya di repo kurasi")
    p_disc.add_argument("--include-installed", action="store_true", help="Tampilkan juga skill yang sudah terpasang")
    p_disc.add_argument("--limit", type=int, default=12, help="Jumlah maksimal kandidat ditampilkan (default: 12)")
    p_disc.add_argument("--max-repos", type=int, default=5, help="Jumlah maksimal repo dari GitHub Search")
    p_disc.add_argument("--dry-run", action="store_true", help="Hanya tampilkan hasil tanpa memasang")
    p_disc.add_argument("--auto", action="store_true", help="Pasang otomatis tanpa prompt interaktif")
    p_disc.add_argument("--min-score", type=float, default=50.0, help="Ambang skor minimum untuk --auto")
    p_disc.add_argument("--max-install", type=int, default=3, help="Batas jumlah pasang untuk --auto")

    p_add = sub.add_parser("add", help="Pasang skill langsung dari repo GitHub (owner/repo atau owner/repo:path).")
    p_add.add_argument("source", help="Sumber skill, mis. anthropics/skills:skills/pdf")
    p_add.add_argument("path", nargs="?", default=".", help="Direktori repo proyek (default: .)")
    p_add.add_argument("-t", "--target", action="append", help="Target agent (bisa diulang/koma atau 'all')")
    p_add.add_argument("--auto", action="store_true", help="Pasang tanpa prompt interaktif")

    p_list = sub.add_parser("list", help="Tampilkan daftar skill terpasang dari skills-lock.json.")
    p_list.add_argument("path", nargs="?", default=".", help="Direktori repo proyek (default: .)")

    p_verify = sub.add_parser("verify", help="Verifikasi integritas SHA-256 skill terpasang.")
    p_verify.add_argument("path", nargs="?", default=".", help="Direktori repo proyek (default: .)")

    p_rm = sub.add_parser("remove", help="Hapus skill dari semua folder target dan lockfile.")
    p_rm.add_argument("name", help="Nama skill yang akan dihapus")
    p_rm.add_argument("path", nargs="?", default=".", help="Direktori repo proyek (default: .)")

    return parser


def main(
    argv: Sequence[str] | None = None,
    *,
    client: GitHubSkillClient | None = None,
    input_fn: Callable[[str], str] = input,
) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "scan":
        return cmd_scan(args)
    if args.command == "discover":
        return cmd_discover(args, client=client, input_fn=input_fn)
    if args.command == "add":
        return cmd_add(args, client=client, input_fn=input_fn)
    if args.command == "list":
        return cmd_list(args)
    if args.command == "verify":
        return cmd_verify(args)
    if args.command == "remove":
        return cmd_remove(args)
    return 1
