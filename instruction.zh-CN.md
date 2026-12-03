# SkillScout 安装与使用指南

[Indonesia](instruction.md) | [English](instruction.en.md) | [简体中文](instruction.zh-CN.md) | [日本語](instruction.ja.md) | [한국어](instruction.ko.md) | [Español](instruction.es.md) | [Français](instruction.fr.md)

本指南介绍如何在本地安装 **SkillScout**，并面向 **OpenCode**、**Claude Code**、**Cursor**、**Gemini CLI** 与 **Antigravity CLI** 搜索、审计并安装 AI Agent Skills 到项目仓库。

## 1. 环境要求与初始安装

请确认系统已安装 **Python 3.11 或更高版本**：

```bash
python --version
```

解压 `skillscout.zip`，进入目录后安装全局 CLI 命令：

**使用 `uv`（推荐）：**

```bash
cd skillscout
uv tool install .
```

**或使用 `pip`：**

```bash
cd skillscout
pip install -e .
```

验证命令是否可用：

```bash
skillscout --version
```

### 配置 `GITHUB_TOKEN`（推荐）

未认证请求每小时上限为 60 次。建议配置只读权限的 GitHub Personal Access Token：

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_github_token"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_github_token"
```

## 2. 各 AI Agent 目标目录映射

SkillScout 会将技能文件（`SKILL.md`、`references/`、`scripts/`）写入对应 Agent 的约定目录，并在仓库根目录的 `skills-lock.json` 中记录 Commit SHA 与 SHA-256 哈希。

| Agent | `--target` 参数 | 项目目录 | 自动检测标识 |
| :--- | :--- | :--- | :--- |
| OpenCode | `opencode` | `.opencode/skills/<skill-name>/` | `.opencode` 或 `opencode.json` |
| Claude Code | `claude` | `.claude/skills/<skill-name>/` | `.claude` 或 `CLAUDE.md` |
| Cursor | `cursor` | `.cursor/skills/<skill-name>/` | `.cursor` 或 `.cursorrules` |
| Gemini CLI | `gemini` | `.gemini/skills/<skill-name>/` | `.gemini` 或 `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/<skill-name>/` | `.agent` 或 `ANTIGRAVITY.md` |
| Universal | `agents` | `.agents/skills/<skill-name>/` | `.agents` 或 `AGENTS.md` |

## 3. 各 Agent 使用方式

先进入目标项目仓库根目录（`cd /path/to/project-repo`），再执行对应命令：

* **OpenCode：** `skillscout discover . --target opencode`（写入 `.opencode/skills/<skill-name>/SKILL.md`，重启 `opencode` 会话生效）
* **Claude Code：** `skillscout discover . --target claude`（写入 `.claude/skills/<skill-name>/SKILL.md`，在项目目录启动 `claude` 即可加载）
* **Cursor：** `skillscout discover . --target cursor`（写入 `.cursor/skills/<skill-name>/SKILL.md`，重新加载 Cursor 窗口生效）
* **Gemini CLI：** `skillscout discover . --target gemini`（写入 `.gemini/skills/<skill-name>/SKILL.md`，在根目录运行 `gemini` 即可使用）
* **Antigravity CLI：** `skillscout discover . --target antigravity`（写入 `.agent/skills/<skill-name>/SKILL.md`，重新打开 Antigravity 会话生效）

## 4. 同时为多个 Agent 安装

使用逗号分隔多个目标，或直接使用 `all`：

```bash
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
skillscout discover . --target all
```

## 5. 交互流程与常用命令

运行 `skillscout discover .` 后，工具会扫描项目依赖文件、对候选 Skill 评分与初审、由你选择编号与目标目录，并在写入前完成完整安全审计（`BLOCKED` 候选会自动拦截）。

```bash
skillscout scan .
skillscout discover . --dry-run
skillscout add anthropics/skills:skills/pdf . --target opencode,claude,antigravity
skillscout list .
skillscout verify .
skillscout remove skill-name .
```

## 6. 常见问题

* **遇到 GitHub API 速率限制（HTTP 403）：** 配置 `GITHUB_TOKEN` 或加上 `--curated-only`。
* **Skill 被安全审计拦截（`BLOCKED`）：** 查看终端输出的风险项；隐藏 Unicode、外传 Webhook 或破坏性命令会被自动拒绝。
* **PowerShell 找不到 `skillscout`：** 请确认 Python `Scripts` 或 `uv` bin 目录在 `PATH` 中，或使用 `python -m skillscout discover .`。
