# SkillScout インストール・利用ガイド

[Indonesia](instruction.md) | [English](instruction.en.md) | [简体中文](instruction.zh-CN.md) | [日本語](instruction.ja.md) | [한국어](instruction.ko.md) | [Español](instruction.es.md) | [Français](instruction.fr.md)

**SkillScout** を導入し、**OpenCode**、**Claude Code**、**Cursor**、**Gemini CLI**、**Antigravity CLI** 向けに AI エージェントスキルを検索・監査・インストールする手順を説明します。

## 1. 前提条件と初期セットアップ

**Python 3.11 以上** が利用可能か確認してください：

```bash
python --version
```

`skillscout.zip` を展開し、フォルダ内で CLI をインストールします：

**`uv` を使う場合（推奨）：**

```bash
cd skillscout
uv tool install .
```

**`pip` を使う場合：**

```bash
cd skillscout
pip install -e .
```

動作確認：

```bash
skillscout --version
```

### `GITHUB_TOKEN` の設定（推奨）

未認証では 1 時間あたり 60 回までに制限されます。読み取り専用の Personal Access Token を設定してください：

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_github_token"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_github_token"
```

## 2. AI エージェント別ターゲットディレクトリ

| エージェント | `--target` フラグ | リポジトリ内パス | 自動検出マーカー |
| :--- | :--- | :--- | :--- |
| OpenCode | `opencode` | `.opencode/skills/<skill-name>/` | `.opencode` / `opencode.json` |
| Claude Code | `claude` | `.claude/skills/<skill-name>/` | `.claude` / `CLAUDE.md` |
| Cursor | `cursor` | `.cursor/skills/<skill-name>/` | `.cursor` / `.cursorrules` |
| Gemini CLI | `gemini` | `.gemini/skills/<skill-name>/` | `.gemini` / `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/<skill-name>/` | `.agent` / `ANTIGRAVITY.md` |
| Universal | `agents` | `.agents/skills/<skill-name>/` | `.agents` / `AGENTS.md` |

## 3. 各エージェントでの使い方

対象リポジトリのルート（`cd /path/to/project-repo`）でコマンドを実行します：

* **OpenCode:** `skillscout discover . --target opencode`（`.opencode/skills/<skill-name>/SKILL.md` に配置後、`opencode` を再起動）
* **Claude Code:** `skillscout discover . --target claude`（`.claude/skills/<skill-name>/SKILL.md` に配置後、`claude` を起動）
* **Cursor:** `skillscout discover . --target cursor`（`.cursor/skills/<skill-name>/SKILL.md` に配置後、Cursor を再読み込み）
* **Gemini CLI:** `skillscout discover . --target gemini`（`.gemini/skills/<skill-name>/SKILL.md` に配置後、`gemini` を実行）
* **Antigravity CLI:** `skillscout discover . --target antigravity`（`.agent/skills/<skill-name>/SKILL.md` に配置後、Antigravity セッションを再開）

## 4. 複数エージェントへの一括インストール

```bash
skillscout discover . --target opencode,claude,cursor,gemini,antigravity
skillscout discover . --target all
```

## 5. よく使うコマンド

```bash
skillscout scan .
skillscout discover . --dry-run
skillscout add anthropics/skills:skills/pdf . --target opencode,claude,antigravity
skillscout list .
skillscout verify .
skillscout remove skill-name .
```

## 6. トラブルシューティング

* **GitHub API レート制限 (HTTP 403):** `GITHUB_TOKEN` を設定するか `--curated-only` を使用してください。
* **セキュリティ監査で `BLOCKED`:** 不可視 Unicode や危険なコマンドが検出されたため拒否されました。ターミナルの検出詳細を確認してください。
* **PowerShell でコマンドが見つからない:** Python の `Scripts` または `uv` の bin パスを確認するか、`python -m skillscout discover .` で実行してください。
