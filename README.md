# SkillScout

[Indonesia](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md)

CLI Python tanpa dependensi runtime eksternal untuk memindai stack proyek, mencari AI agent skills di GitHub, mengaudit keamanan *supply-chain*, dan memasangnya ke folder multi-agent secara terverifikasi.

## Fitur Utama

* **Deteksi stack otomatis:** membaca `package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile`, dan ekstensi berkas untuk menyusun profil proyek secara baca-saja.
* **Pencarian terkurasi dan GitHub Search:** menggabungkan repositori kurasi (`anthropics/skills`, `affaan-m/everything-claude-code`) dengan GitHub Search API dan cache lokal.
* **Penilaian kecocokan:** mengurai frontmatter `SKILL.md` dan memberi skor berdasarkan kesesuaian stack, popularitas repo, kelengkapan struktur (`references/`, `scripts/`), serta keterkinian pembaruan.
* **Gerbang audit keamanan:** memeriksa setiap berkas sebelum ditulis ke repo untuk memblokir karakter Unicode tersembunyi, *prompt injection* di komentar HTML, akses path rahasia (`~/.ssh`, `.env`), *pipe-to-shell*, webhook mencurigakan, dan *path traversal*.
* **Dukungan multi-agent:** memasang skill sekaligus ke beberapa konvensi direktori agent dan mencatat *commit SHA* serta hash SHA-256 ke `skills-lock.json`.

## Target AI Agent yang Didukung

| Agent | Flag `--target` | Direktori di Repo | Penanda Deteksi Otomatis |
| ----- | ----- | ----- | ----- |
| Universal Agents | `agents` | `.agents/skills/` | `.agents`, `AGENTS.md` |
| Claude Code | `claude` | `.claude/skills/` | `.claude`, `CLAUDE.md` |
| OpenCode | `opencode` | `.opencode/skills/` | `.opencode`, `opencode.json` |
| Cursor | `cursor` | `.cursor/skills/` | `.cursor`, `.cursorrules` |
| OpenAI Codex | `codex` | `.codex/skills/` | `.codex` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/` | `.agent`, `ANTIGRAVITY.md` |

## Instalasi

Pastikan **Python 3.11+** sudah terpasang, lalu instal dari root repositori:

```bash
pip install -e .
```

Atau pasang secara global menggunakan `uv`:

```bash
uv tool install .
```

### Menyetel `GITHUB_TOKEN` (disarankan)

GitHub membatasi permintaan tanpa autentikasi hingga 60 kali per jam. Setel *Personal Access Token* (izin baca repositori publik saja) sebelum menjalankan pencarian:

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "ghp_token_anda"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="ghp_token_anda"
```

## Pemakaian

Masuk ke direktori root repo proyek target, lalu jalankan perintah sesuai kebutuhan.

```bash
# 1. Pindai profil proyek dan agent yang terdeteksi
skillscout scan .

# 2. Cari dan pasang skill secara interaktif (mode bawaan)
skillscout discover .

# 3. Pasang ke beberapa agent sekaligus
skillscout discover . --target opencode,claude,cursor,gemini,antigravity

# 4. Pasang langsung skill tertentu dari repositori GitHub
skillscout add anthropics/skills:skills/pdf . --target claude,opencode

# 5. Mode otomatis tanpa prompt (misalnya untuk skrip setup)
skillscout discover . --auto --min-score 60 --target agents
```

Perintah pengelolaan skill terpasang:

```bash
# Lihat daftar skill di skills-lock.json
skillscout list .

# Verifikasi integritas hash SHA-256 berkas lokal
skillscout verify .

# Hapus skill dari seluruh folder target dan lockfile
skillscout remove nama-skill .
```

Untuk panduan langkah demi langkah per masing-masing agent, lihat [panduan-install.md](panduan-install.md).

## Struktur Proyek

```text
skillscout/
├── pyproject.toml
├── panduan-install.md
├── src/skillscout/
│   ├── cli.py            # Antarmuka CLI interaktif dan subperintah
│   ├── github_client.py  # Client GitHub REST API, cache lokal, dan unduhan berbasis commit SHA
│   ├── installer.py      # Pemasang multi-agent dan pengelola skills-lock.json
│   ├── models.py         # Model data inti
│   ├── scanner.py        # Pemindai manifest proyek secara baca-saja
│   ├── scorer.py         # Parser frontmatter SKILL.md dan penghitung skor
│   ├── security.py       # Gerbang audit keamanan supply-chain
│   └── targets.py        # Registri folder target AI agent
└── tests/                # Pengujian unit dan CLI end-to-end
```

## Pengembangan dan Pengujian

Instal dependensi pengembangan lalu jalankan `pytest`:

```bash
pip install -e ".[dev]"
pytest -v
```

## Lisensi

Proyek ini dirilis di bawah lisensi [MIT](LICENSE).