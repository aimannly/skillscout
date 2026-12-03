"""Registri target direktori skill untuk berbagai AI coding agent."""

from __future__ import annotations

from pathlib import Path

from skillscout.models import AgentTarget

AGENT_TARGETS: dict[str, AgentTarget] = {
    "agents": AgentTarget(
        key="agents",
        display_name="Universal Agents (.agents/skills)",
        relative_dir=".agents/skills",
        marker_paths=(".agents", "AGENTS.md"),
    ),
    "claude": AgentTarget(
        key="claude",
        display_name="Claude Code (.claude/skills)",
        relative_dir=".claude/skills",
        marker_paths=(".claude", "CLAUDE.md"),
    ),
    "opencode": AgentTarget(
        key="opencode",
        display_name="OpenCode (.opencode/skills)",
        relative_dir=".opencode/skills",
        marker_paths=(".opencode", "opencode.json"),
    ),
    "cursor": AgentTarget(
        key="cursor",
        display_name="Cursor (.cursor/skills)",
        relative_dir=".cursor/skills",
        marker_paths=(".cursor", ".cursorrules"),
    ),
    "codex": AgentTarget(
        key="codex",
        display_name="OpenAI Codex (.codex/skills)",
        relative_dir=".codex/skills",
        marker_paths=(".codex",),
    ),
    "gemini": AgentTarget(
        key="gemini",
        display_name="Gemini CLI (.gemini/skills)",
        relative_dir=".gemini/skills",
        marker_paths=(".gemini", "GEMINI.md"),
    ),
    "antigravity": AgentTarget(
        key="antigravity",
        display_name="Antigravity CLI (.agent/skills)",
        relative_dir=".agent/skills",
        marker_paths=(".agent", "ANTIGRAVITY.md"),
    ),
}

DEFAULT_TARGET_KEYS: tuple[str, ...] = ("agents",)


def detect_repo_agents(project_root: Path) -> list[str]:
    """Mendeteksi AI agent yang sudah memiliki jejak konfigurasi di repo proyek."""
    detected: list[str] = []
    for key, target in AGENT_TARGETS.items():
        if any((project_root / marker).exists() for marker in target.marker_paths):
            detected.append(key)
    return detected


def resolve_targets(target_names: list[str] | None, project_root: Path) -> list[AgentTarget]:
    """Mengubah daftar nama target (atau 'all' / None) menjadi objek AgentTarget."""
    if not target_names:
        detected = detect_repo_agents(project_root)
        keys = detected if detected else list(DEFAULT_TARGET_KEYS)
    elif "all" in [t.lower() for t in target_names]:
        keys = list(AGENT_TARGETS.keys())
    else:
        keys = []
        for raw in target_names:
            for part in raw.split(","):
                normalized = part.strip().lower()
                if not normalized:
                    continue
                if normalized not in AGENT_TARGETS:
                    valid = ", ".join(AGENT_TARGETS.keys())
                    raise ValueError(
                        f"Target agent tidak dikenal: '{normalized}'. Pilihan: {valid}, all"
                    )
                if normalized not in keys:
                    keys.append(normalized)
    return [AGENT_TARGETS[k] for k in keys]
