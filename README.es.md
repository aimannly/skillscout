# SkillScout

[Indonesia](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md)

CLI en Python sin dependencias externas en tiempo de ejecución que analiza el stack de tu proyecto, busca skills para agentes de IA en GitHub, ejecuta una auditoría de seguridad de la cadena de suministro y las instala en directorios multi-agente con verificación SHA-256.

## Funciones Principales

* **Detección automática del stack:** lee `package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile` y extensiones de archivo en modo de solo lectura.
* **Búsqueda curada y en GitHub:** combina repositorios curados (`anthropics/skills`, `affaan-m/everything-claude-code`) con GitHub Search API y caché local.
* **Puntuación de relevancia:** analiza el frontmatter de `SKILL.md` y ordena candidatos según coincidencia de stack, popularidad, estructura (`references/`, `scripts/`) y actividad reciente.
* **Puerta de auditoría de seguridad:** bloquea caracteres Unicode ocultos, inyecciones de prompt en comentarios HTML, acceso a rutas sensibles (`~/.ssh`, `.env`), ejecución remota *pipe-to-shell*, webhooks sospechosos y *path traversal*.
* **Soporte multi-agente:** instala en múltiples directorios de agentes a la vez y registra el *commit SHA* y los hashes SHA-256 en `skills-lock.json`.

## Agentes de IA Compatibles

| Agente | Flag `--target` | Directorio en el Repo | Marcadores de Detección |
| ----- | ----- | ----- | ----- |
| Universal Agents | `agents` | `.agents/skills/` | `.agents`, `AGENTS.md` |
| Claude Code | `claude` | `.claude/skills/` | `.claude`, `CLAUDE.md` |
| OpenCode | `opencode` | `.opencode/skills/` | `.opencode`, `opencode.json` |
| Cursor | `cursor` | `.cursor/skills/` | `.cursor`, `.cursorrules` |
| OpenAI Codex | `codex` | `.codex/skills/` | `.codex` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/` | `.agent`, `ANTIGRAVITY.md` |

## Instalación

Requiere **Python 3.11+**:

```bash
pip install -e .
```

O de forma global con `uv`:

```bash
uv tool install .
```

Configura `GITHUB_TOKEN` (solo lectura) para evitar el límite de 60 peticiones por hora:

```bash
export GITHUB_TOKEN="tu_token_de_github"
```

## Uso

```bash
skillscout scan .
skillscout discover .
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
skillscout add anthropics/skills:skills/pdf . --target claude,opencode
skillscout list .
skillscout verify .
skillscout remove nombre-skill .
```

## Pruebas

```bash
pip install -e ".[dev]"
pytest -v
```

## Licencia

Distribuido bajo la licencia [MIT](LICENSE).
