# Guía de Instalación y Uso de SkillScout

[Indonesia](instruction.md) | [English](instruction.en.md) | [简体中文](instruction.zh-CN.md) | [日本語](instruction.ja.md) | [한국어](instruction.ko.md) | [Español](instruction.es.md) | [Français](instruction.fr.md)

Esta guía explica cómo instalar **SkillScout** y usarlo para buscar, auditar e instalar skills en repositorios para **OpenCode**, **Claude Code**, **Cursor**, **Gemini CLI** y **Antigravity CLI**.

## 1. Requisitos e Instalación

Asegúrate de tener **Python 3.11+**:

```bash
python --version
```

Descomprime `skillscout.zip`, entra en la carpeta e instala la CLI:

```bash
cd skillscout
uv tool install .   # o: pip install -e .
skillscout --version
```

Configura `GITHUB_TOKEN` (solo lectura) para evitar el límite de 60 peticiones/hora:

```bash
export GITHUB_TOKEN="tu_token_de_github"
```

## 2. Directorios por Agente

| Agente | Flag `--target` | Carpeta en el Repo | Marcadores |
| :--- | :--- | :--- | :--- |
| OpenCode | `opencode` | `.opencode/skills/<skill-name>/` | `.opencode`, `opencode.json` |
| Claude Code | `claude` | `.claude/skills/<skill-name>/` | `.claude`, `CLAUDE.md` |
| Cursor | `cursor` | `.cursor/skills/<skill-name>/` | `.cursor`, `.cursorrules` |
| Gemini CLI | `gemini` | `.gemini/skills/<skill-name>/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/<skill-name>/` | `.agent`, `ANTIGRAVITY.md` |
| Universal | `agents` | `.agents/skills/<skill-name>/` | `.agents`, `AGENTS.md` |

## 3. Uso por Agente y Multi-Agente

```bash
skillscout discover . --target opencode
skillscout discover . --target claude
skillscout discover . --target cursor
skillscout discover . --target gemini
skillscout discover . --target antigravity
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
```

Comandos útiles: `skillscout scan .`, `skillscout add owner/repo:path .`, `skillscout list .`, `skillscout verify .` y `skillscout remove nombre-skill .`.
