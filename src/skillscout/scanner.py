"""Pemindai profil proyek lokal secara baca-saja tanpa menyentuh berkas sensitif."""

from __future__ import annotations

import json
import re
import tomllib
from pathlib import Path

from skillscout.models import ProjectProfile
from skillscout.targets import AGENT_TARGETS, detect_repo_agents

# Pemetaan nama dependensi ke framework/tool yang bermakna untuk pencarian skill
JS_FRAMEWORK_MAP: dict[str, tuple[str, str]] = {
    "next": ("nextjs", "framework"),
    "react": ("react", "framework"),
    "react-native": ("react-native", "framework"),
    "vue": ("vue", "framework"),
    "nuxt": ("nuxt", "framework"),
    "svelte": ("svelte", "framework"),
    "@angular/core": ("angular", "framework"),
    "express": ("express", "framework"),
    "fastify": ("fastify", "framework"),
    "hono": ("hono", "framework"),
    "tailwindcss": ("tailwind", "tool"),
    "prisma": ("prisma", "tool"),
    "drizzle-orm": ("drizzle", "tool"),
    "playwright": ("playwright", "tool"),
    "@playwright/test": ("playwright", "tool"),
    "vitest": ("vitest", "tool"),
    "jest": ("jest", "tool"),
    "eslint": ("eslint", "tool"),
    "oxlint": ("oxlint", "tool"),
    "typescript": ("typescript", "language"),
    "electron": ("electron", "framework"),
    "@modelcontextprotocol/sdk": ("mcp", "tool"),
}

PY_FRAMEWORK_MAP: dict[str, tuple[str, str]] = {
    "fastapi": ("fastapi", "framework"),
    "django": ("django", "framework"),
    "flask": ("flask", "framework"),
    "pytest": ("pytest", "tool"),
    "playwright": ("playwright", "tool"),
    "pydantic": ("pydantic", "tool"),
    "sqlalchemy": ("sqlalchemy", "tool"),
    "torch": ("pytorch", "framework"),
    "transformers": ("llm", "tool"),
    "langchain": ("langchain", "framework"),
    "mcp": ("mcp", "tool"),
    "fastmcp": ("mcp", "tool"),
    "python-pptx": ("pptx", "tool"),
    "python-docx": ("docx", "tool"),
    "openpyxl": ("xlsx", "tool"),
    "pypdf": ("pdf", "tool"),
    "ruff": ("ruff", "tool"),
}

IGNORED_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        "node_modules",
        ".venv",
        "venv",
        "__pycache__",
        "dist",
        "build",
        ".next",
        "target",
    }
)


def _add_unique(target_list: list[str], value: str) -> None:
    normalized = value.strip().lower()
    if normalized and normalized not in target_list:
        target_list.append(normalized)


def _scan_package_json(path: Path, profile: ProjectProfile) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return

    _add_unique(profile.languages, "javascript")
    deps: dict[str, str] = {}
    for section in ("dependencies", "devDependencies", "peerDependencies"):
        sec = data.get(section)
        if isinstance(sec, dict):
            deps.update(sec)

    for dep_name in deps:
        lower_dep = dep_name.lower()
        if lower_dep in JS_FRAMEWORK_MAP:
            label, bucket = JS_FRAMEWORK_MAP[lower_dep]
            if bucket == "language":
                _add_unique(profile.languages, label)
            elif bucket == "framework":
                _add_unique(profile.frameworks, label)
            else:
                _add_unique(profile.tools, label)


def _extract_py_dep_names(raw_deps: list[str]) -> list[str]:
    names: list[str] = []
    for item in raw_deps:
        match = re.match(r"^\s*([A-Za-z0-9_.-]+)", str(item))
        if match:
            names.append(match.group(1).lower().replace("_", "-"))
    return names


def _apply_py_deps(dep_names: list[str], profile: ProjectProfile) -> None:
    for dep in dep_names:
        if dep in PY_FRAMEWORK_MAP:
            label, bucket = PY_FRAMEWORK_MAP[dep]
            if bucket == "framework":
                _add_unique(profile.frameworks, label)
            else:
                _add_unique(profile.tools, label)


def _scan_pyproject_toml(path: Path, profile: ProjectProfile) -> None:
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return

    _add_unique(profile.languages, "python")
    project = data.get("project", {})
    raw_deps: list[str] = []
    if isinstance(project.get("dependencies"), list):
        raw_deps.extend(project["dependencies"])
    opt = project.get("optional-dependencies", {})
    if isinstance(opt, dict):
        for group_deps in opt.values():
            if isinstance(group_deps, list):
                raw_deps.extend(group_deps)

    poetry_deps = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
    if isinstance(poetry_deps, dict):
        raw_deps.extend(poetry_deps.keys())

    _apply_py_deps(_extract_py_dep_names(raw_deps), profile)


def _scan_requirements_txt(path: Path, profile: ProjectProfile) -> None:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    _add_unique(profile.languages, "python")
    cleaned = [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]
    _apply_py_deps(_extract_py_dep_names(cleaned), profile)


def _scan_installed_skills(project_root: Path) -> list[str]:
    installed: list[str] = []
    for target in AGENT_TARGETS.values():
        skill_dir = target.resolve_dir(project_root)
        if not skill_dir.is_dir():
            continue
        for child in sorted(skill_dir.iterdir()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                _add_unique(installed, child.name)

    lock_file = project_root / "skills-lock.json"
    if lock_file.is_file():
        try:
            lock_data = json.loads(lock_file.read_text(encoding="utf-8"))
            for name in lock_data.get("skills", {}):
                _add_unique(installed, name)
        except (OSError, json.JSONDecodeError):
            pass
    return installed


def scan_project(project_root: Path) -> ProjectProfile:
    """Memindai struktur dan manifest proyek untuk membangun ProjectProfile."""
    root = project_root.resolve()
    profile = ProjectProfile(root=root)

    if (root / "package.json").is_file():
        _scan_package_json(root / "package.json", profile)
    if (root / "tsconfig.json").is_file():
        _add_unique(profile.languages, "typescript")
    if (root / "pyproject.toml").is_file():
        _scan_pyproject_toml(root / "pyproject.toml", profile)
    if (root / "requirements.txt").is_file():
        _scan_requirements_txt(root / "requirements.txt", profile)
    if (root / "Cargo.toml").is_file():
        _add_unique(profile.languages, "rust")
    if (root / "go.mod").is_file():
        _add_unique(profile.languages, "go")
    if (root / "composer.json").is_file():
        _add_unique(profile.languages, "php")
    if (root / "Gemfile").is_file():
        _add_unique(profile.languages, "ruby")
    if (root / "pom.xml").is_file() or (root / "build.gradle").is_file():
        _add_unique(profile.languages, "java")
    if (root / "Dockerfile").is_file() or (root / "docker-compose.yml").is_file():
        _add_unique(profile.tools, "docker")
    if (root / ".github" / "workflows").is_dir():
        _add_unique(profile.tools, "github-actions")
    if any(root.glob("*.tf")):
        _add_unique(profile.tools, "terraform")

    # Deteksi ekstensi berkas tingkat atas jika manifest tidak ada
    if not profile.languages:
        for entry in root.iterdir():
            if entry.name in IGNORED_DIRS or entry.name.startswith("."):
                continue
            if entry.is_file():
                ext = entry.suffix.lower()
                if ext == ".py":
                    _add_unique(profile.languages, "python")
                elif ext in (".ts", ".tsx"):
                    _add_unique(profile.languages, "typescript")
                elif ext in (".js", ".jsx"):
                    _add_unique(profile.languages, "javascript")
                elif ext == ".go":
                    _add_unique(profile.languages, "go")
                elif ext == ".rs":
                    _add_unique(profile.languages, "rust")

    # Deteksi kata kunci tambahan dari nama direktori proyek
    if "mcp" in root.name.lower():
        _add_unique(profile.tools, "mcp")

    profile.detected_agents = detect_repo_agents(root)
    profile.installed_skills = _scan_installed_skills(root)
    return profile
