"""Client GitHub REST API berbasis stdlib dengan cache lokal dan registri kurasi."""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from skillscout.models import ProjectProfile, SkillCandidate
from skillscout.scorer import parse_skill_frontmatter

GITHUB_API_BASE = "https://api.github.com"

# Daftar repositori kurasi yang terstruktur rapi dengan SKILL.md
CURATED_REPOS: tuple[str, ...] = (
    "anthropics/skills",
    "affaan-m/everything-claude-code",
)

MAX_DOWNLOAD_FILE_BYTES = 512_000  # 512 KB per berkas teks skill


class GitHubAPIError(RuntimeError):
    """Kesalahan saat berkomunikasi dengan GitHub API."""


class GitHubSkillClient:
    """Mengambil daftar kandidat skill, metadata repo, commit SHA, dan isi berkas dari GitHub."""

    def __init__(
        self,
        token: str | None = None,
        cache_dir: Path | None = None,
        cache_ttl_seconds: int = 1800,
        timeout: int = 15,
    ) -> None:
        self.token = token if token is not None else os.environ.get("GITHUB_TOKEN", "")
        self.cache_dir = cache_dir or (Path.home() / ".cache" / "skillscout")
        self.cache_ttl_seconds = cache_ttl_seconds
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "skillscout-cli/0.1.0",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _cache_path(self, url: str) -> Path:
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]
        return self.cache_dir / f"{digest}.json"

    def _get_json(self, url: str, *, use_cache: bool = True) -> Any:
        cache_file = self._cache_path(url)
        if use_cache and cache_file.is_file():
            age = time.time() - cache_file.stat().st_mtime
            if age <= self.cache_ttl_seconds:
                try:
                    return json.loads(cache_file.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    pass

        req = urllib.request.Request(url, headers=self._headers())
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                data = json.loads(raw)
        except urllib.error.HTTPError as exc:
            detail = ""
            try:
                detail = exc.read().decode("utf-8", errors="ignore")[:200]
            except OSError:
                pass
            if exc.code == 403 and "rate limit" in detail.lower():
                raise GitHubAPIError(
                    "Batas permintaan GitHub API tercapai. Setel environment variable GITHUB_TOKEN."
                ) from exc
            raise GitHubAPIError(f"GitHub API HTTP {exc.code} untuk {url}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise GitHubAPIError(f"Gagal terhubung ke GitHub: {exc.reason}") from exc

        if use_cache:
            try:
                self.cache_dir.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(json.dumps(data), encoding="utf-8")
            except OSError:
                pass
        return data

    def get_repo_info(self, repo: str) -> dict[str, Any]:
        return self._get_json(f"{GITHUB_API_BASE}/repos/{repo}")

    def resolve_commit_sha(self, repo: str, branch: str) -> str:
        data = self._get_json(f"{GITHUB_API_BASE}/repos/{repo}/commits/{branch}", use_cache=False)
        sha = data.get("sha", "")
        if not sha:
            raise GitHubAPIError(f"Gagal mendapatkan commit SHA untuk {repo}@{branch}")
        return str(sha)

    def list_repo_tree(self, repo: str, ref: str) -> list[dict[str, Any]]:
        url = f"{GITHUB_API_BASE}/repos/{repo}/git/trees/{ref}?recursive=1"
        data = self._get_json(url)
        tree = data.get("tree", [])
        return tree if isinstance(tree, list) else []

    def fetch_file_text(self, repo: str, file_path: str, ref: str) -> str:
        encoded_path = urllib.parse.quote(file_path, safe="/")
        url = f"{GITHUB_API_BASE}/repos/{repo}/contents/{encoded_path}?ref={urllib.parse.quote(ref)}"
        data = self._get_json(url)
        if isinstance(data, dict) and data.get("encoding") == "base64":
            size = int(data.get("size", 0))
            if size > MAX_DOWNLOAD_FILE_BYTES:
                raise GitHubAPIError(f"Berkas terlalu besar ({size} byte): {file_path}")
            return base64.b64decode(data["content"]).decode("utf-8", errors="replace")
        raise GitHubAPIError(f"Format konten tidak didukung untuk {repo}/{file_path}")

    def discover_from_repo(
        self,
        repo: str,
        *,
        source: str = "curated",
        limit: int = 30,
    ) -> list[SkillCandidate]:
        """Menemukan semua folder yang mengandung SKILL.md di dalam satu repositori GitHub."""
        info = self.get_repo_info(repo)
        branch = str(info.get("default_branch", "main"))
        stars = int(info.get("stargazers_count", 0))
        updated_at = str(info.get("updated_at", ""))
        license_info = info.get("license") or {}
        license_spdx = str(license_info.get("spdx_id", "")) if isinstance(license_info, dict) else ""

        tree = self.list_repo_tree(repo, branch)
        skill_md_paths = [
            entry["path"]
            for entry in tree
            if entry.get("type") == "blob" and entry.get("path", "").endswith("SKILL.md")
        ]

        tree_paths = {entry.get("path", "") for entry in tree}
        candidates: list[SkillCandidate] = []
        for md_path in skill_md_paths[:limit]:
            skill_dir = str(Path(md_path).parent).replace("\\", "/")
            if skill_dir == ".":
                skill_dir = ""
            try:
                content = self.fetch_file_text(repo, md_path, branch)
            except GitHubAPIError:
                continue

            fm = parse_skill_frontmatter(content)
            fallback_name = Path(skill_dir).name if skill_dir else repo.split("/")[-1]
            name = fm.get("name") or fallback_name
            description = fm.get("description") or str(info.get("description") or "")

            prefix = f"{skill_dir}/" if skill_dir else ""
            has_refs = any(p.startswith(f"{prefix}references/") for p in tree_paths)
            has_scripts = any(p.startswith(f"{prefix}scripts/") for p in tree_paths)

            candidates.append(
                SkillCandidate(
                    name=name,
                    description=description,
                    repo=repo,
                    skill_path=skill_dir,
                    default_branch=branch,
                    stars=stars,
                    updated_at=updated_at,
                    license_spdx=license_spdx,
                    source="curated" if source == "curated" else "github",
                    has_references=has_refs,
                    has_scripts=has_scripts,
                    skill_md_content=content,
                )
            )
        return candidates

    def search_github_repos(self, query_terms: list[str], *, per_page: int = 8) -> list[str]:
        """Mencari repositori GitHub bertopik atau berisi AI agent skills sesuai kata kunci."""
        terms = [t for t in query_terms if t.strip()][:4]
        keyword_part = " ".join(terms)
        query = f"({keyword_part} agent skills OR claude skills OR SKILL.md) in:name,description,topics"
        if not keyword_part:
            query = "agent-skills OR claude-skills in:topics,name"

        encoded_q = urllib.parse.quote(query)
        url = f"{GITHUB_API_BASE}/search/repositories?q={encoded_q}&sort=stars&order=desc&per_page={per_page}"
        data = self._get_json(url)
        items = data.get("items", [])
        return [str(item["full_name"]) for item in items if isinstance(item, dict) and item.get("full_name")]

    def discover_for_profile(
        self,
        profile: ProjectProfile,
        *,
        extra_query: str = "",
        curated_repos: tuple[str, ...] = CURATED_REPOS,
        include_github_search: bool = True,
        max_repos: int = 6,
    ) -> list[SkillCandidate]:
        """Menggabungkan penemuan dari repo kurasi dan hasil GitHub Search."""
        candidates: list[SkillCandidate] = []
        visited_repos: set[str] = set()

        for repo in curated_repos:
            visited_repos.add(repo.lower())
            try:
                candidates.extend(self.discover_from_repo(repo, source="curated"))
            except GitHubAPIError:
                continue

        if include_github_search:
            terms = list(profile.frameworks[:2]) + list(profile.languages[:2]) + list(profile.tools[:1])
            if extra_query.strip():
                terms = [extra_query.strip(), *terms]
            try:
                found_repos = self.search_github_repos(terms, per_page=max_repos)
            except GitHubAPIError:
                found_repos = []

            for repo in found_repos:
                if repo.lower() in visited_repos:
                    continue
                visited_repos.add(repo.lower())
                try:
                    candidates.extend(self.discover_from_repo(repo, source="github", limit=10))
                except GitHubAPIError:
                    continue

        return candidates

    def download_skill_bundle(self, candidate: SkillCandidate) -> tuple[str, dict[str, str]]:
        """Mengunduh seluruh berkas teks dalam folder skill berdasarkan commit SHA yang dipin."""
        sha = candidate.commit_sha or self.resolve_commit_sha(candidate.repo, candidate.default_branch)
        tree = self.list_repo_tree(candidate.repo, sha)
        prefix = f"{candidate.skill_path}/" if candidate.skill_path else ""

        files: dict[str, str] = {}
        for entry in tree:
            if entry.get("type") != "blob":
                continue
            full_path = str(entry.get("path", ""))
            if prefix:
                if not full_path.startswith(prefix):
                    continue
                rel_path = full_path[len(prefix) :]
            else:
                rel_path = full_path

            if not rel_path or rel_path.startswith("."):
                continue
            size = int(entry.get("size", 0))
            if size > MAX_DOWNLOAD_FILE_BYTES:
                continue

            files[rel_path] = self.fetch_file_text(candidate.repo, full_path, sha)

        if "SKILL.md" not in files:
            raise GitHubAPIError(f"SKILL.md tidak ditemukan pada {candidate.identifier}@{sha[:8]}")
        return sha, files
