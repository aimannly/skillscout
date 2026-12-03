from __future__ import annotations

import json
from pathlib import Path

from skillscout.scanner import scan_project


def test_scan_python_and_js_project_detects_stack_and_agents(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "demo"\ndependencies = ["fastapi>=0.115", "pytest>=8.0", "mcp"]\n',
        encoding="utf-8",
    )
    (tmp_path / "package.json").write_text(
        json.dumps(
            {
                "dependencies": {"next": "15.0.0", "react": "19.0.0"},
                "devDependencies": {"tailwindcss": "4.0.0", "typescript": "5.7.0"},
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "Dockerfile").write_text("FROM python:3.12\n", encoding="utf-8")
    (tmp_path / ".claude").mkdir()
    (tmp_path / "opencode.json").write_text("{}", encoding="utf-8")

    # Skill sudah terpasang di .opencode/skills/my-skill
    existing = tmp_path / ".opencode" / "skills" / "my-skill"
    existing.mkdir(parents=True)
    (existing / "SKILL.md").write_text("---\nname: my-skill\n---\n# Demo\n", encoding="utf-8")

    profile = scan_project(tmp_path)

    assert "python" in profile.languages
    assert "typescript" in profile.languages
    assert "fastapi" in profile.frameworks
    assert "nextjs" in profile.frameworks
    assert "docker" in profile.tools
    assert "mcp" in profile.tools
    assert "claude" in profile.detected_agents
    assert "opencode" in profile.detected_agents
    assert "my-skill" in profile.installed_skills


def test_scan_fallback_extension_detection(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text("print('hi')\n", encoding="utf-8")
    profile = scan_project(tmp_path)
    assert profile.languages == ["python"]
