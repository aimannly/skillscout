# Guide d'Installation et d'Utilisation de SkillScout

[Indonesia](instruction.md) | [English](instruction.en.md) | [简体中文](instruction.zh-CN.md) | [日本語](instruction.ja.md) | [한국어](instruction.ko.md) | [Español](instruction.es.md) | [Français](instruction.fr.md)

Ce guide explique comment installer **SkillScout** et l'utiliser pour rechercher, auditer et installer des skills dans vos dépôts pour **OpenCode**, **Claude Code**, **Cursor**, **Gemini CLI** et **Antigravity CLI**.

## 1. Prérequis et Installation

Assurez-vous d'avoir **Python 3.11+** :

```bash
python --version
```

Extrayez `skillscout.zip`, entrez dans le dossier et installez la CLI :

```bash
cd skillscout
uv tool install .   # ou : pip install -e .
skillscout --version
```

Définissez `GITHUB_TOKEN` (lecture seule) pour éviter la limite de 60 requêtes par heure :

```bash
export GITHUB_TOKEN="votre_token_github"
```

## 2. Dossiers Cibles par Agent

| Agent | Option `--target` | Dossier dans le Dépôt | Marqueurs |
| :--- | :--- | :--- | :--- |
| OpenCode | `opencode` | `.opencode/skills/<skill-name>/` | `.opencode`, `opencode.json` |
| Claude Code | `claude` | `.claude/skills/<skill-name>/` | `.claude`, `CLAUDE.md` |
| Cursor | `cursor` | `.cursor/skills/<skill-name>/` | `.cursor`, `.cursorrules` |
| Gemini CLI | `gemini` | `.gemini/skills/<skill-name>/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/<skill-name>/` | `.agent`, `ANTIGRAVITY.md` |
| Universal | `agents` | `.agents/skills/<skill-name>/` | `.agents`, `AGENTS.md` |

## 3. Utilisation par Agent et Multi-Agent

```bash
skillscout discover . --target opencode
skillscout discover . --target claude
skillscout discover . --target cursor
skillscout discover . --target gemini
skillscout discover . --target antigravity
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
```

Commandes utiles : `skillscout scan .`, `skillscout add owner/repo:path .`, `skillscout list .`, `skillscout verify .` et `skillscout remove nom-skill .`.
