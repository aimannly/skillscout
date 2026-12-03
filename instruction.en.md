# SkillScout Installation and Usage Guide

[Indonesia](instruction.md) | [English](instruction.en.md) | [简体中文](instruction.zh-CN.md) | [日本語](instruction.ja.md) | [한국어](instruction.ko.md) | [Español](instruction.es.md) | [Français](instruction.fr.md)

This guide explains how to install **SkillScout** once on your machine and use it to discover, security-audit, and install AI agent skills into project repositories for **OpenCode**, **Claude Code**, **Cursor**, **Gemini CLI**, and **Antigravity CLI**.

## 1. Prerequisites and Initial Setup

Ensure **Python 3.11 or newer** is installed on your system:

```bash
python --version
```

Extract `skillscout.zip`, enter the extracted folder, and install the CLI globally.

**Using `uv` (recommended):**

```bash
cd skillscout
uv tool install .
```

**Or using `pip`:**

```bash
cd skillscout
pip install -e .
```

Verify that `skillscout` is available:

```bash
skillscout --version
```

### Setting `GITHUB_TOKEN` (optional, recommended)

Unauthenticated GitHub API requests are limited to 60 per hour. Create a read-only Personal Access Token for public repositories and set it before running discovery.

**Windows (PowerShell):**

```powershell
$env:GITHUB_TOKEN = "your_github_token"
```

**macOS / Linux (Bash/Zsh):**

```bash
export GITHUB_TOKEN="your_github_token"
```

## 2. Target Directory Mapping per AI Agent

SkillScout writes skill files (`SKILL.md`, `references/`, `scripts/`) into each agent's convention directory and records the pinned commit SHA and SHA-256 hashes in `skills-lock.json` at the repository root.

| Agent | `--target` Flag | Directory in Project Repo | Auto-Detection Markers |
| :--- | :--- | :--- | :--- |
| OpenCode | `opencode` | `.opencode/skills/<skill-name>/` | `.opencode` or `opencode.json` |
| Claude Code | `claude` | `.claude/skills/<skill-name>/` | `.claude` or `CLAUDE.md` |
| Cursor | `cursor` | `.cursor/skills/<skill-name>/` | `.cursor` or `.cursorrules` |
| Gemini CLI | `gemini` | `.gemini/skills/<skill-name>/` | `.gemini` or `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/<skill-name>/` | `.agent` or `ANTIGRAVITY.md` |
| Universal / Cross-Agent | `agents` | `.agents/skills/<skill-name>/` | `.agents` or `AGENTS.md` |

## 3. Usage per AI Agent

Change into your target project repository root (`cd /path/to/project-repo`), then run the command for your agent.

### OpenCode

```bash
skillscout discover . --target opencode
```

Files are saved to `.opencode/skills/<skill-name>/SKILL.md`. Restart your `opencode` session in that repository so the new skills are loaded.

### Claude Code

```bash
skillscout discover . --target claude
```

Files are saved to `.claude/skills/<skill-name>/SKILL.md`. Opening `claude` in the project directory loads those skills automatically.

### Cursor

```bash
skillscout discover . --target cursor
```

Files are saved to `.cursor/skills/<skill-name>/SKILL.md`. Reload or reopen the project window in Cursor to activate the installed skills.

### Gemini CLI

```bash
skillscout discover . --target gemini
```

Files are saved to `.gemini/skills/<skill-name>/SKILL.md`. Run `gemini` in the repository root to use the newly installed skills.

### Antigravity CLI

```bash
skillscout discover . --target antigravity
```

Files are saved to `.agent/skills/<skill-name>/SKILL.md`. Reopen your Antigravity session in the project repository so the workspace skills list refreshes.

## 4. Installing for Multiple Agents at Once

Combine target names with commas or pass `all`:

```bash
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
```

Or install to every registered target:

```bash
skillscout discover . --target all
```

If you run `skillscout discover .` without `--target`, SkillScout detects existing agent config folders in the repository and asks you to confirm the targets interactively.

## 5. Interactive Flow and Daily Commands

1. SkillScout scans `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, or `Dockerfile` to identify your project stack.
2. Candidates from curated repositories and GitHub Search are ranked by match score alongside their initial audit status (`SAFE`, `WARN`, or `BLOCKED`).
3. Select the skill numbers to install (for example `1,3`, `1-2`, or `all`), then confirm the target agents.
4. Before writing to disk, every file is re-audited for hidden Unicode, HTML-comment prompt injection, dangerous shell commands, and path traversal. Any `BLOCKED` candidate is rejected automatically.

```bash
skillscout scan .
skillscout discover . --dry-run
skillscout add anthropics/skills:skills/pdf . --target opencode,claude,antigravity
skillscout list .
skillscout verify .
skillscout remove skill-name .
```

## 6. Troubleshooting

* **GitHub API rate limit reached (HTTP 403):** set `GITHUB_TOKEN` or pass `--curated-only`.
* **Skill blocked by security audit (`BLOCKED`):** review the findings printed in the terminal; SkillScout blocks hidden characters, exfiltration webhooks, and destructive shell commands.
* **`skillscout` not found in PowerShell:** ensure Python's `Scripts` folder or `uv`'s bin directory is in `PATH`, or run `python -m skillscout discover .`.
