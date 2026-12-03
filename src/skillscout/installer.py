"""Pemasang mandiri multi-agent dan pengelola skills-lock.json."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from skillscout.models import AgentTarget, AuditReport, LockEntry, SkillCandidate
from skillscout.security import audit_skill_files, ensure_within_root, validate_relative_path
from skillscout.targets import AGENT_TARGETS

LOCKFILE_NAME = "skills-lock.json"
LOCKFILE_VERSION = 1


def sanitize_skill_dirname(name: str) -> str:
    """Membersihkan nama skill agar aman dijadikan nama folder lintas OS (Windows/Linux/macOS)."""
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "-", name.strip().lower()).strip("-.")
    if not cleaned:
        raise ValueError(f"Nama skill tidak valid untuk direktori: {name!r}")
    return cleaned


def sha256_text(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def load_lockfile(project_root: Path) -> dict[str, Any]:
    lock_path = project_root / LOCKFILE_NAME
    if not lock_path.is_file():
        return {"version": LOCKFILE_VERSION, "skills": {}}
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("skills"), dict):
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return {"version": LOCKFILE_VERSION, "skills": {}}


def save_lockfile(project_root: Path, data: dict[str, Any]) -> Path:
    lock_path = project_root / LOCKFILE_NAME
    lock_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return lock_path


class SkillBlockedError(RuntimeError):
    """Dilempar saat skill ditolak oleh gerbang audit keamanan."""

    def __init__(self, report: AuditReport) -> None:
        self.report = report
        super().__init__(
            f"Skill '{report.skill_name}' diblokir audit keamanan ({len(report.findings)} temuan)."
        )


def install_skill_bundle(
    project_root: Path,
    candidate: SkillCandidate,
    commit_sha: str,
    files: dict[str, str],
    targets: list[AgentTarget],
    *,
    allow_blocked: bool = False,
) -> tuple[LockEntry, AuditReport]:
    """Mengaudit dan memasang berkas skill ke seluruh folder target agent serta mencatat lockfile."""
    report = audit_skill_files(candidate.name, files)
    if report.is_blocked and not allow_blocked:
        raise SkillBlockedError(report)

    folder_name = sanitize_skill_dirname(candidate.name)
    file_hashes: dict[str, str] = {}

    for rel_path, content in sorted(files.items()):
        pure = validate_relative_path(rel_path)
        file_hashes[pure.as_posix()] = sha256_text(content)

    written_targets: list[str] = []
    for target in targets:
        base_dir = target.resolve_dir(project_root)
        skill_dir = ensure_within_root(base_dir / folder_name, base_dir)
        skill_dir.mkdir(parents=True, exist_ok=True)

        for rel_path, content in sorted(files.items()):
            pure = validate_relative_path(rel_path)
            dest_file = ensure_within_root(skill_dir / Path(*pure.parts), skill_dir)
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            dest_file.write_text(content, encoding="utf-8")

        written_targets.append(target.key)

    entry = LockEntry(
        name=folder_name,
        repo=candidate.repo,
        skill_path=candidate.skill_path,
        commit_sha=commit_sha,
        installed_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        targets=written_targets,
        files=file_hashes,
        license_spdx=candidate.license_spdx,
        audit_status=report.status,
    )

    lock_data = load_lockfile(project_root)
    lock_data["version"] = LOCKFILE_VERSION
    lock_data["skills"][folder_name] = {
        "repo": entry.repo,
        "skill_path": entry.skill_path,
        "commit_sha": entry.commit_sha,
        "installed_at": entry.installed_at,
        "targets": entry.targets,
        "license_spdx": entry.license_spdx,
        "audit_status": entry.audit_status,
        "files": entry.files,
    }
    save_lockfile(project_root, lock_data)
    return entry, report


def remove_skill(project_root: Path, skill_name: str) -> list[Path]:
    """Menghapus folder skill dari semua target yang tercatat dan memperbarui skills-lock.json."""
    folder_name = sanitize_skill_dirname(skill_name)
    lock_data = load_lockfile(project_root)
    entry = lock_data.get("skills", {}).pop(folder_name, None)

    target_keys = entry.get("targets", []) if isinstance(entry, dict) else list(AGENT_TARGETS.keys())
    removed_paths: list[Path] = []
    for key in target_keys:
        target = AGENT_TARGETS.get(key)
        if not target:
            continue
        base_dir = target.resolve_dir(project_root)
        skill_dir = base_dir / folder_name
        if skill_dir.is_dir():
            safe_dir = ensure_within_root(skill_dir, base_dir)
            shutil.rmtree(safe_dir)
            removed_paths.append(safe_dir)

    if entry is not None:
        save_lockfile(project_root, lock_data)
    return removed_paths


def verify_installed_skills(project_root: Path) -> list[str]:
    """Memverifikasi integritas SHA-256 setiap skill yang tercatat di skills-lock.json."""
    lock_data = load_lockfile(project_root)
    issues: list[str] = []
    for skill_name, meta in sorted(lock_data.get("skills", {}).items()):
        targets = meta.get("targets", [])
        expected_files: dict[str, str] = meta.get("files", {})
        for key in targets:
            target = AGENT_TARGETS.get(key)
            if not target:
                issues.append(f"[{skill_name}] Target tidak dikenal di lockfile: {key}")
                continue
            skill_dir = target.resolve_dir(project_root) / skill_name
            if not skill_dir.is_dir():
                issues.append(f"[{skill_name}] Folder hilang di {target.relative_dir}/{skill_name}")
                continue
            for rel_path, expected_hash in expected_files.items():
                file_path = skill_dir / Path(*validate_relative_path(rel_path).parts)
                if not file_path.is_file():
                    issues.append(f"[{skill_name}] Berkas hilang: {target.relative_dir}/{skill_name}/{rel_path}")
                    continue
                actual_hash = sha256_text(file_path.read_text(encoding="utf-8"))
                if actual_hash != expected_hash:
                    issues.append(
                        f"[{skill_name}] Hash berubah (modifikasi lokal): {target.relative_dir}/{skill_name}/{rel_path}"
                    )
    return issues
