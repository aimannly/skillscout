# SkillScout

[Indonesia](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md)

一款无外部运行时依赖的 Python CLI 工具：自动扫描项目技术栈，在 GitHub 上搜索匹配的 AI Agent Skills，执行供应链安全审计，并将其安装到多 Agent 技能目录中且附带 SHA-256 校验。

## 核心功能

* **自动技术栈检测：** 以只读方式解析 `package.json`、`pyproject.toml`、`requirements.txt`、`Cargo.toml`、`go.mod`、`Dockerfile` 及源码后缀，生成项目画像。
* **精选仓库与 GitHub 搜索结合：** 将精选仓库（`anthropics/skills`、`affaan-m/everything-claude-code`）与 GitHub Search API 及本地缓存相结合。
* **匹配度评分：** 解析 `SKILL.md` 前置元数据（frontmatter），依据技术栈匹配度、仓库星标、结构完整度（`references/`、`scripts/`）与近期活跃度进行排序。
* **安全审计关卡：** 写入本地前检查所有文件，拦截隐藏 Unicode 字符、HTML 注释中的提示词注入、敏感路径访问（`~/.ssh`、`.env`）、管道远程执行（pipe-to-shell）、可疑 Webhook 及路径穿越。
* **多 Agent 同步安装：** 一次安装到多个 Agent 目录规范，并将精确的 Commit SHA 与文件 SHA-256 哈希记录到 `skills-lock.json`。

## 支持的 AI Agent 目录

| Agent | `--target` 参数 | 项目内目录 | 自动检测标识 |
| ----- | ----- | ----- | ----- |
| Universal Agents | `agents` | `.agents/skills/` | `.agents`, `AGENTS.md` |
| Claude Code | `claude` | `.claude/skills/` | `.claude`, `CLAUDE.md` |
| OpenCode | `opencode` | `.opencode/skills/` | `.opencode`, `opencode.json` |
| Cursor | `cursor` | `.cursor/skills/` | `.cursor`, `.cursorrules` |
| OpenAI Codex | `codex` | `.codex/skills/` | `.codex` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/` | `.agent`, `ANTIGRAVITY.md` |

## 安装

请确保已安装 **Python 3.11+**，然后在仓库根目录执行：

```bash
pip install -e .
```

或使用 `uv` 全局安装：

```bash
uv tool install .
```

### 配置 `GITHUB_TOKEN`（推荐）

未认证的 GitHub API 请求每小时仅限 60 次。建议在搜索前设置只读权限的 Personal Access Token：

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_github_token"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_github_token"
```

## 使用方法

进入目标项目仓库根目录后按需运行：

```bash
# 1. 扫描项目技术栈与已检测到的 Agent
skillscout scan .

# 2. 交互式搜索并安装 Skill（默认模式）
skillscout discover .

# 3. 同时安装到多个 Agent 目录
skillscout discover . --target opencode,claude,cursor,gemini,antigravity

# 4. 从指定 GitHub 仓库直接安装特定 Skill
skillscout add anthropics/skills:skills/pdf . --target claude,opencode

# 5. 无交互自动模式（适合初始化脚本）
skillscout discover . --auto --min-score 60 --target agents
```

管理已安装的 Skill：

```bash
# 查看 skills-lock.json 中记录的 Skill
skillscout list .

# 校验本地文件与 skills-lock.json 中的 SHA-256 哈希
skillscout verify .

# 从所有目标目录和锁文件中移除 Skill
skillscout remove skill-name .
```

各 Agent 的详细配置步骤请参阅 [panduan-install.md](panduan-install.md)。

## 项目结构

```text
skillscout/
├── pyproject.toml
├── panduan-install.md
├── src/skillscout/
│   ├── cli.py            # 交互式 CLI 与子命令入口
│   ├── github_client.py  # GitHub REST API 客户端、本地缓存与 Commit SHA 下载
│   ├── installer.py      # 多 Agent 安装器与 skills-lock.json 管理器
│   ├── models.py         # 核心数据模型
│   ├── scanner.py        # 只读项目清单扫描器
│   ├── scorer.py         # SKILL.md 元数据解析与候选评分器
│   ├── security.py       # 供应链安全审计关卡
│   └── targets.py        # AI Agent 目标目录注册表
└── tests/                # 单元测试与端到端 CLI 测试
```

## 开发与测试

安装开发依赖并运行 `pytest`：

```bash
pip install -e ".[dev]"
pytest -v
```

## 许可证

本项目基于 [MIT](LICENSE) 许可证开源。
