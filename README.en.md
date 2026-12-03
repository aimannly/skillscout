# SkillScout

[Indonesia](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md)

A zero-dependency Python CLI that scans your project stack, discovers matching AI agent skills on GitHub, runs a supply-chain security audit, and installs them into multi-agent skill directories with SHA-256 verification.

## Key Features

* **Automatic stack detection:** reads `package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile`, and file extensions in read-only mode to build a project profile.
* **Curated & GitHub search:** combines curated repositories (`anthropics/skills`, `affaan-m/everything-claude-code`) with the GitHub Search API and a local response cache.
* **Relevance scoring:** parses `SKILL.md` frontmatter and ranks candidates by stack match, repository popularity, bundle completeness (`references/`, `scripts/`), and recent activity.
* **Security audit gate:** inspects every file before writing to disk, blocking hidden Unicode characters, HTML-comment prompt injections, credential path access (`~/.ssh`, `.env`), pipe-to-shell commands, suspicious webhooks, and path traversal.
* **Multi-agent installation:** writes skills to multiple agent conventions at once and pins the exact commit SHA and file SHA-256 hashes in `skills-lock.json`.

## Supported AI Agent Targets

| Agent | `--target` Flag | Project Directory | Auto-Detection Markers |
| ----- | ----- | ----- | ----- |
| Universal Agents | `agents` | `.agents/skills/` | `.agents`, `AGENTS.md` |
| Claude Code | `claude` | `.claude/skills/` | `.claude`, `CLAUDE.md` |
| OpenCode | `opencode` | `.opencode/skills/` | `.opencode`, `opencode.json` |
| Cursor | `cursor` | `.cursor/skills/` | `.cursor`, `.cursorrules` |
| OpenAI Codex | `codex` | `.codex/skills/` | `.codex` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/` | `.agent`, `ANTIGRAVITY.md` |

## Installation

Make sure **Python 3.11+** is installed, then install from the repository root:

```bash
pip install -e .
```

Or install globally with `uv`:

```bash
uv tool install .
```

### Setting `GITHUB_TOKEN` (recommended)

GitHub limits unauthenticated API requests to 60 per hour. Set a read-only Personal Access Token before running discovery:

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_github_token"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_github_token"
```

## Usage

Run commands from the root directory of your target project repository.

```bash
# 1. Scan project stack and detected agents
skillscout scan .

# 2. Discover and install skills interactively (default mode)
skillscout discover .

# 3. Install to multiple agents at once
skillscout discover . --target opencode,claude,cursor,gemini,antigravity

# 4. Install a specific skill directly from a GitHub repository
skillscout add anthropics/skills:skills/pdf . --target claude,opencode

# 5. Non-interactive auto mode (for setup scripts)
skillscout discover . --auto --min-score 60 --target agents
```

Manage installed skills:

```bash
# List skills recorded in skills-lock.json
skillscout list .

# Verify local files against SHA-256 hashes in skills-lock.json
skillscout verify .

# Remove a skill from all target directories and the lockfile
skillscout remove skill-name .
```

For per-agent setup details, see [panduan-install.md](panduan-install.md).

## Project Structure

```text
skillscout/
├── pyproject.toml
├── panduan-install.md
├── src/skillscout/
│   ├── cli.py            # Interactive CLI and subcommands
│   ├── github_client.py  # GitHub REST API client, local cache, and commit-SHA downloads
│   ├── installer.py      # Multi-agent installer and skills-lock.json manager
│   ├── models.py         # Core dataclasses
│   ├── scanner.py        # Read-only project manifest scanner
│   ├── scorer.py         # SKILL.md frontmatter parser and candidate scorer
│   ├── security.py       # Supply-chain security audit gate
│   └── targets.py        # AI agent target directory registry
└── tests/                # Unit and end-to-end CLI tests
```

## Development & Testing

Install dev dependencies and run `pytest`:

```bash
pip install -e ".[dev]"
pytest -v
```

## License

Released under the [MIT](LICENSE) License.
