"""Model data inti untuk pemindaian proyek, kandidat skill, audit keamanan, dan lockfile."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

Severity = Literal["critical", "high", "medium", "low"]


@dataclass(frozen=True)
class AgentTarget:
    """Definisi direktori pemasangan skill untuk sebuah AI coding agent."""

    key: str
    display_name: str
    relative_dir: str
    marker_paths: tuple[str, ...] = ()

    def resolve_dir(self, project_root: Path) -> Path:
        return project_root / self.relative_dir


@dataclass
class ProjectProfile:
    """Ringkasan teknologi dan konteks repo proyek hasil pemindaian lokal."""

    root: Path
    languages: list[str] = field(default_factory=list)
    frameworks: list[str] = field(default_factory=list)
    tools: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    detected_agents: list[str] = field(default_factory=list)
    installed_skills: list[str] = field(default_factory=list)

    def all_signals(self) -> set[str]:
        return {
            item.lower()
            for item in (*self.languages, *self.frameworks, *self.tools, *self.keywords)
            if item.strip()
        }


@dataclass
class SkillCandidate:
    """Kandidat skill yang ditemukan dari GitHub atau registri kurasi."""

    name: str
    description: str
    repo: str
    skill_path: str  # Direktori tempat SKILL.md berada di dalam repo ("" jika root)
    default_branch: str = "main"
    commit_sha: str = ""
    stars: int = 0
    updated_at: str = ""
    license_spdx: str = ""
    source: Literal["curated", "github"] = "github"
    has_references: bool = False
    has_scripts: bool = False
    skill_md_content: str = ""
    score: float = 0.0
    matched_signals: list[str] = field(default_factory=list)

    @property
    def identifier(self) -> str:
        suffix = f"/{self.skill_path}" if self.skill_path else ""
        return f"{self.repo}{suffix}"

    @property
    def html_url(self) -> str:
        ref = self.commit_sha or self.default_branch
        if self.skill_path:
            return f"https://github.com/{self.repo}/tree/{ref}/{self.skill_path}"
        return f"https://github.com/{self.repo}/tree/{ref}"


@dataclass(frozen=True)
class SecurityFinding:
    """Satu temuan audit keamanan pada berkas skill."""

    severity: Severity
    code: str
    file_path: str
    message: str
    snippet: str = ""


@dataclass
class AuditReport:
    """Hasil audit keamanan supply-chain untuk satu kandidat skill."""

    skill_name: str
    findings: list[SecurityFinding] = field(default_factory=list)

    @property
    def is_blocked(self) -> bool:
        return any(f.severity in ("critical", "high") for f in self.findings)

    @property
    def status(self) -> Literal["SAFE", "WARN", "BLOCKED"]:
        if self.is_blocked:
            return "BLOCKED"
        if self.findings:
            return "WARN"
        return "SAFE"


@dataclass
class LockEntry:
    """Entri pemasangan skill yang tercatat di skills-lock.json."""

    name: str
    repo: str
    skill_path: str
    commit_sha: str
    installed_at: str
    targets: list[str]
    files: dict[str, str]  # relative_path -> sha256 hex
    license_spdx: str = ""
    audit_status: str = "SAFE"
