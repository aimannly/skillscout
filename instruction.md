# Panduan Instalasi dan Pemakaian SkillScout

[Indonesia](instruction.md) | [English](instruction.en.md) | [简体中文](instruction.zh-CN.md) | [日本語](instruction.ja.md) | [한국어](instruction.ko.md) | [Español](instruction.es.md) | [Français](instruction.fr.md)

Panduan ini menjelaskan cara memasang **SkillScout** sekali di komputer kamu lalu memakainya untuk mencari, mengaudit keamanan, dan memasang AI agent skills langsung ke repo proyek bagi **OpenCode**, **Claude Code**, **Cursor**, **Gemini CLI**, dan **Antigravity CLI**.

## 1. Prasyarat dan Instalasi Awal

Pastikan **Python 3.11 atau lebih baru** sudah terpasang di sistemmu. Cek versinya di terminal:

```bash
python --version
```

Ekstrak arsip `skillscout.zip`, lalu masuk ke folder hasil ekstraknya dan pasang sebagai perintah CLI global.

**Menggunakan `uv` (disarankan):**

```bash
cd skillscout
uv tool install .
```

**Atau menggunakan `pip`:**

```bash
cd skillscout
pip install -e .
```

Pastikan perintah `skillscout` sudah aktif:

```bash
skillscout --version
```

### Menyetel `GITHUB_TOKEN` (opsional, disarankan)

Tanpa token, GitHub membatasi pencarian publik menjadi 60 permintaan per jam. Buat *Personal Access Token* (izin baca repositori publik) di GitHub, lalu setel di terminal sebelum menjalankan pencarian.

**Windows (PowerShell):**

```powershell
$env:GITHUB_TOKEN = "ghp_token_kamu"
```

**macOS / Linux (Bash/Zsh):**

```bash
export GITHUB_TOKEN="ghp_token_kamu"
```

## 2. Pemetaan Folder Target Tiap AI Agent

SkillScout menulis berkas skill (`SKILL.md`, `references/`, `scripts/`) ke folder konvensi masing-masing agent dan mencatat *commit SHA* serta hash SHA-256 ke `skills-lock.json` di root repo proyek.

| Agent | Flag `--target` | Folder di Repo Proyek | Penanda Deteksi Otomatis |
| :--- | :--- | :--- | :--- |
| OpenCode | `opencode` | `.opencode/skills/<nama-skill>/` | `.opencode` atau `opencode.json` |
| Claude Code | `claude` | `.claude/skills/<nama-skill>/` | `.claude` atau `CLAUDE.md` |
| Cursor | `cursor` | `.cursor/skills/<nama-skill>/` | `.cursor` atau `.cursorrules` |
| Gemini CLI | `gemini` | `.gemini/skills/<nama-skill>/` | `.gemini` atau `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/<nama-skill>/` | `.agent` atau `ANTIGRAVITY.md` |
| Universal / Lintas Agent | `agents` | `.agents/skills/<nama-skill>/` | `.agents` atau `AGENTS.md` |

## 3. Cara Memakai di Tiap AI Agent

Masuk ke folder root repo proyekmu terlebih dahulu (`cd /path/ke/repo-proyek`), lalu jalankan perintah sesuai agent yang dipakai.

### OpenCode

Jalankan pencarian interaktif dan arahkan langsung ke folder OpenCode:

```bash
skillscout discover . --target opencode
```

Setelah terpasang, berkas skill tersimpan di `.opencode/skills/<nama-skill>/SKILL.md`. Mulai ulang sesi `opencode` di repo tersebut agar daftar skill terbaru terbaca otomatis.

### Claude Code

Pasang skill ke direktori proyek Claude Code:

```bash
skillscout discover . --target claude
```

Berkas skill akan berada di `.claude/skills/<nama-skill>/SKILL.md`. Saat membuka `claude` di direktori proyek, Claude Code memuat skill dari folder tersebut secara langsung.

### Cursor

Pasang skill ke folder proyek Cursor:

```bash
skillscout discover . --target cursor
```

Berkas skill ditulis ke `.cursor/skills/<nama-skill>/SKILL.md`. Buka atau muat ulang jendela proyek di Cursor agar agent dapat memakai skill baru tersebut.

### Gemini CLI

Pasang skill ke direktori proyek Gemini CLI:

```bash
skillscout discover . --target gemini
```

Berkas skill tersimpan di `.gemini/skills/<nama-skill>/SKILL.md`. Jalankan `gemini` di root repo untuk memakai skill yang baru dipasang.

### Antigravity CLI

Pasang skill ke direktori proyek Antigravity CLI:

```bash
skillscout discover . --target antigravity
```

Berkas skill tersimpan di `.agent/skills/<nama-skill>/SKILL.md`. Buka ulang sesi Antigravity di repo proyek agar skill langsung tersedia di daftar workspace skills.

## 4. Memasang untuk Banyak Agent Sekaligus

Jika satu repo proyek dipakai bergantian oleh beberapa AI agent, kamu cukup menggabungkan nama target dengan koma atau memakai `all`:

```bash
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
```

Atau pasang ke semua target terdaftar sekaligus:

```bash
skillscout discover . --target all
```

Kalau kamu menjalankan `skillscout discover .` tanpa flag `--target`, SkillScout akan memindai folder konfigurasi yang sudah ada di repo (misalnya `.claude`, `.opencode`, `.agent`) lalu menanyakan konfirmasi target secara interaktif.

## 5. Alur Interaktif dan Perintah Harian

Saat `skillscout discover .` dijalankan:

1. SkillScout memindai `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, atau `Dockerfile` untuk mengenali stack proyekmu.
2. Kandidat skill dari repo kurasi dan GitHub Search ditampilkan berurutan dari skor kecocokan tertinggi lengkap dengan status audit awal (`SAFE`, `WARN`, atau `BLOCKED`).
3. Kamu memilih nomor skill yang ingin dipasang (misalnya `1,3`, `1-2`, atau `all`), lalu mengonfirmasi target agent.
4. Sebelum berkas ditulis, seluruh isi folder skill diaudit ulang (cek karakter Unicode tersembunyi, *prompt injection* di komentar HTML, pola perintah berbahaya, dan *path traversal*). Kandidat berstatus `BLOCKED` ditolak otomatis.

Perintah harian lain yang sering dipakai:

```bash
# Cek profil repo tanpa mencari ke GitHub
skillscout scan .

# Lihat rekomendasi tanpa memasang apa pun
skillscout discover . --dry-run

# Pasang skill spesifik dari repo GitHub tertentu
skillscout add anthropics/skills:skills/pdf . --target opencode,claude,antigravity

# Lihat daftar skill terpasang di repo
skillscout list .

# Verifikasi integritas SHA-256 terhadap skills-lock.json
skillscout verify .

# Hapus skill dari semua folder target dan lockfile
skillscout remove nama-skill .
```

## 6. Pemecahan Masalah Singkat

* **Batas permintaan GitHub API tercapai (HTTP 403):** setel variabel lingkungan `GITHUB_TOKEN` atau gunakan `--curated-only` agar pencarian hanya membaca repo kurasi.
* **Skill diblokir audit keamanan (`BLOCKED`):** periksa baris temuan yang dicetak di terminal. SkillScout sengaja memblokir skill yang mengandung karakter tersembunyi, tautan webhook eksfiltrasi, atau perintah shell destruktif.
* **Perintah `skillscout` tidak dikenali di PowerShell:** pastikan folder `Scripts` milik Python atau direktori bin milik `uv` sudah masuk ke `PATH`, atau jalankan lewat `python -m skillscout discover .`.
