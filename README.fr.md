# SkillScout

[Indonesia](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md)

Un outil CLI Python sans dépendance externe qui analyse la stack de votre projet, recherche des skills d'agents IA sur GitHub, exécute un audit de sécurité de la chaîne d'approvisionnement et les installe dans les dossiers multi-agents avec vérification SHA-256.

## Fonctionnalités Clés

* **Détection automatique de stack :** analyse `package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile` et les extensions de fichiers en lecture seule.
* **Recherche curatée et GitHub :** combine des dépôts curatés (`anthropics/skills`, `affaan-m/everything-claude-code`) avec l'API GitHub Search et un cache local.
* **Score de pertinence :** parse le frontmatter `SKILL.md` et classe les résultats selon la stack, la popularité, la structure (`references/`, `scripts/`) et l'activité récente.
* **Audit de sécurité :** bloque les caractères Unicode invisibles, injections de prompt dans les commentaires HTML, accès aux fichiers sensibles (`~/.ssh`, `.env`), commandes *pipe-to-shell*, webhooks suspects et traversée de chemin.
* **Installation multi-agent :** déploie vers plusieurs conventions d'agents simultanément et enregistre le *commit SHA* ainsi que les empreintes SHA-256 dans `skills-lock.json`.

## Agents IA Pris en Charge

| Agent | Option `--target` | Dossier du Projet | Marqueurs Détectés |
| ----- | ----- | ----- | ----- |
| Universal Agents | `agents` | `.agents/skills/` | `.agents`, `AGENTS.md` |
| Claude Code | `claude` | `.claude/skills/` | `.claude`, `CLAUDE.md` |
| OpenCode | `opencode` | `.opencode/skills/` | `.opencode`, `opencode.json` |
| Cursor | `cursor` | `.cursor/skills/` | `.cursor`, `.cursorrules` |
| OpenAI Codex | `codex` | `.codex/skills/` | `.codex` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/` | `.agent`, `ANTIGRAVITY.md` |

## Installation

Avec **Python 3.11+** :

```bash
pip install -e .
```

Ou globalement avec `uv` :

```bash
uv tool install .
```

Définissez `GITHUB_TOKEN` (lecture seule) pour éviter la limite de 60 requêtes par heure :

```bash
export GITHUB_TOKEN="votre_token_github"
```

## Utilisation

```bash
skillscout scan .
skillscout discover .
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
skillscout add anthropics/skills:skills/pdf . --target claude,opencode
skillscout list .
skillscout verify .
skillscout remove nom-skill .
```

## Tests

```bash
pip install -e ".[dev]"
pytest -v
```

## Licence

Distribué sous licence [MIT](LICENSE).
