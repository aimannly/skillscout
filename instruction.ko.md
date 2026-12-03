# SkillScout 설치 및 사용 가이드

[Indonesia](instruction.md) | [English](instruction.en.md) | [简体中文](instruction.zh-CN.md) | [日本語](instruction.ja.md) | [한국어](instruction.ko.md) | [Español](instruction.es.md) | [Français](instruction.fr.md)

이 가이드는 **SkillScout**을 설치하고 **OpenCode**, **Claude Code**, **Cursor**, **Gemini CLI**, **Antigravity CLI** 프로젝트 저장소에 AI 에이전트 스킬을 검색·감사·설치하는 방법을 설명합니다.

## 1. 사전 요구 사항 및 초기 설치

**Python 3.11 이상**이 설치되어 있는지 확인하세요:

```bash
python --version
```

`skillscout.zip` 압축을 풀고 폴더로 이동해 전역 CLI로 설치합니다:

**`uv` 사용 (권장):**

```bash
cd skillscout
uv tool install .
```

**또는 `pip` 사용:**

```bash
cd skillscout
pip install -e .
```

설치 확인:

```bash
skillscout --version
```

### `GITHUB_TOKEN` 설정 (권장)

비인증 요청은 시간당 60회로 제한됩니다. 읽기 전용 Personal Access Token을 설정하세요:

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_github_token"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_github_token"
```

## 2. AI 에이전트별 대상 디렉터리

| 에이전트 | `--target` 플래그 | 저장소 내 경로 | 자동 감지 마커 |
| :--- | :--- | :--- | :--- |
| OpenCode | `opencode` | `.opencode/skills/<skill-name>/` | `.opencode` 또는 `opencode.json` |
| Claude Code | `claude` | `.claude/skills/<skill-name>/` | `.claude` 또는 `CLAUDE.md` |
| Cursor | `cursor` | `.cursor/skills/<skill-name>/` | `.cursor` 또는 `.cursorrules` |
| Gemini CLI | `gemini` | `.gemini/skills/<skill-name>/` | `.gemini` 또는 `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/<skill-name>/` | `.agent` 또는 `ANTIGRAVITY.md` |
| Universal | `agents` | `.agents/skills/<skill-name>/` | `.agents` 또는 `AGENTS.md` |

## 3. 에이전트별 사용 방법

대상 프로젝트 루트(`cd /path/to/project-repo`)에서 실행하세요:

* **OpenCode:** `skillscout discover . --target opencode` (`.opencode/skills/<skill-name>/SKILL.md`에 저장 후 `opencode` 세션 재시작)
* **Claude Code:** `skillscout discover . --target claude` (`.claude/skills/<skill-name>/SKILL.md`에 저장 후 `claude` 실행)
* **Cursor:** `skillscout discover . --target cursor` (`.cursor/skills/<skill-name>/SKILL.md`에 저장 후 Cursor 창 새로고침)
* **Gemini CLI:** `skillscout discover . --target gemini` (`.gemini/skills/<skill-name>/SKILL.md`에 저장 후 `gemini` 실행)
* **Antigravity CLI:** `skillscout discover . --target antigravity` (`.agent/skills/<skill-name>/SKILL.md`에 저장 후 Antigravity 세션 재오픈)

## 4. 여러 에이전트에 동시 설치

```bash
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
skillscout discover . --target all
```

## 5. 주요 명령어

```bash
skillscout scan .
skillscout discover . --dry-run
skillscout add anthropics/skills:skills/pdf . --target opencode,claude,antigravity
skillscout list .
skillscout verify .
skillscout remove skill-name .
```

## 6. 문제 해결

* **GitHub API 요청 제한 (HTTP 403):** `GITHUB_TOKEN`을 설정하거나 `--curated-only`를 사용하세요.
* **보안 감사 차단 (`BLOCKED`):** 숨겨진 유니코드, 유출 웹훅, 파괴적 셸 명령이 감지되면 자동 차단됩니다.
* **PowerShell에서 명령을 찾을 수 없음:** Python `Scripts` 또는 `uv` bin 경로를 `PATH`에 추가하거나 `python -m skillscout discover .`를 실행하세요.
