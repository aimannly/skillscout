# SkillScout

[Indonesia](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md)

외부 런타임 의존성 없이 동작하는 Python CLI 도구입니다. 프로젝트 기술 스택을 자동 스캔하고 GitHub에서 적합한 AI 에이전트 스킬을 찾아 공급망 보안 감사를 수행한 뒤, 여러 에이전트 디렉터리에 SHA-256 검증과 함께 설치합니다.

## 주요 기능

* **자동 스택 감지:** `package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile` 및 파일 확장자를 읽기 전용으로 분석해 프로젝트 프로필을 생성합니다.
* **큐레이션 및 GitHub 검색:** 검증된 저장소(`anthropics/skills`, `affaan-m/everything-claude-code`)와 GitHub Search API, 로컬 캐시를 결합합니다.
* **적합도 점수화:** `SKILL.md` 프론트매터를 파싱하고 스택 일치도, 저장소 인기도, 번들 완성도(`references/`, `scripts/`), 최근 업데이트 여부를 기준으로 순위를 매깁니다.
* **보안 감사 게이트:** 디스크에 쓰기 전 모든 파일을 검사하여 숨겨진 유니코드 문자, HTML 주석 내 프롬프트 인젝션, 민감 경로 접근(`~/.ssh`, `.env`), 파이프 셸 실행, 의심스러운 웹훅, 경로 탐색(path traversal)을 차단합니다.
* **멀티 에이전트 설치:** 여러 에이전트 규격 디렉터리에 동시에 설치하고 정확한 커밋 SHA와 파일 SHA-256 해시를 `skills-lock.json`에 기록합니다.

## 지원 AI 에이전트

| 에이전트 | `--target` 플래그 | 저장소 내 경로 | 자동 감지 마커 |
| ----- | ----- | ----- | ----- |
| Universal Agents | `agents` | `.agents/skills/` | `.agents`, `AGENTS.md` |
| Claude Code | `claude` | `.claude/skills/` | `.claude`, `CLAUDE.md` |
| OpenCode | `opencode` | `.opencode/skills/` | `.opencode`, `opencode.json` |
| Cursor | `cursor` | `.cursor/skills/` | `.cursor`, `.cursorrules` |
| OpenAI Codex | `codex` | `.codex/skills/` | `.codex` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/` | `.agent`, `ANTIGRAVITY.md` |

## 설치

**Python 3.11+** 환경에서 저장소 루트 디렉터리로부터 설치합니다.

```bash
pip install -e .
```

또는 `uv`로 전역 설치:

```bash
uv tool install .
```

### `GITHUB_TOKEN` 설정 (권장)

비인증 GitHub API 요청은 시간당 60회로 제한됩니다. 검색 전에 읽기 전용 Personal Access Token을 설정하세요.

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_github_token"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_github_token"
```

## 사용법

대상 프로젝트 저장소 루트에서 실행합니다.

```bash
# 1. 프로젝트 스택 및 감지된 에이전트 스캔
skillscout scan .

# 2. 대화형으로 스킬 검색 및 설치 (기본 모드)
skillscout discover .

# 3. 여러 에이전트에 동시 설치
skillscout discover . --target opencode,claude,cursor,gemini,antigravity

# 4. 특정 GitHub 저장소에서 직접 설치
skillscout add anthropics/skills:skills/pdf . --target claude,opencode

# 5. 비대화형 자동 모드 (셋업 스크립트용)
skillscout discover . --auto --min-score 60 --target agents
```

설치된 스킬 관리:

```bash
# skills-lock.json 목록 확인
skillscout list .

# 로컬 파일의 SHA-256 무결성 검증
skillscout verify .

# 모든 대상 폴더와 잠금 파일에서 스킬 제거
skillscout remove skill-name .
```

에이전트별 상세 가이드는 [panduan-install.md](panduan-install.md)를 참고하세요.

## 개발 및 테스트

```bash
pip install -e ".[dev]"
pytest -v
```

## 라이선스

[MIT](LICENSE) 라이선스로 배포됩니다.
