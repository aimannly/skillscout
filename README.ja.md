# SkillScout

[Indonesia](README.md) | [English](README.en.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md) | [Français](README.fr.md)

外部ランタイム依存なしの Python CLI ツールです。プロジェクトの技術スタックを自動スキャンし、GitHub 上の AI エージェント向けスキルを検索・サプライチェーン監査したうえで、マルチエージェント用ディレクトリへ SHA-256 検証付きで導入します。

## 主な機能

* **技術スタックの自動検出:** `package.json`、`pyproject.toml`、`requirements.txt`、`Cargo.toml`、`go.mod`、`Dockerfile` や拡張子を読み取り専用で解析し、プロジェクトプロファイルを作成します。
* **キュレーション＋GitHub 検索:** 厳選リポジトリ（`anthropics/skills`、`affaan-m/everything-claude-code`）と GitHub Search API、ローカルキャッシュを組み合わせて候補を収集します。
* **適合度スコアリング:** `SKILL.md` のフロントマターを解析し、スタック一致度、スター数、構成の充実度（`references/`、`scripts/`）、更新頻度から順位付けします。
* **セキュリティ監査ゲート:** 書き込み前に全ファイルを検査し、不可視 Unicode 文字、HTML コメント内のプロンプトインジェクション、機密パス参照（`~/.ssh`、`.env`）、パイプ経由のシェル実行、不審な Webhook、パストラバーサルを遮断します。
* **マルチエージェント対応:** 複数のエージェント規約ディレクトリへ一括配置し、コミット SHA と SHA-256 ハッシュを `skills-lock.json` に記録します。

## 対応 AI エージェント

| エージェント | `--target` フラグ | リポジトリ内ディレクトリ | 自動検出マーカー |
| ----- | ----- | ----- | ----- |
| Universal Agents | `agents` | `.agents/skills/` | `.agents`, `AGENTS.md` |
| Claude Code | `claude` | `.claude/skills/` | `.claude`, `CLAUDE.md` |
| OpenCode | `opencode` | `.opencode/skills/` | `.opencode`, `opencode.json` |
| Cursor | `cursor` | `.cursor/skills/` | `.cursor`, `.cursorrules` |
| OpenAI Codex | `codex` | `.codex/skills/` | `.codex` |
| Gemini CLI | `gemini` | `.gemini/skills/` | `.gemini`, `GEMINI.md` |
| Antigravity CLI | `antigravity` | `.agent/skills/` | `.agent`, `ANTIGRAVITY.md` |

## インストール

**Python 3.11 以上** を用意し、リポジトリのルートで実行します。

```bash
pip install -e .
```

`uv` でグローバルインストールする場合:

```bash
uv tool install .
```

### `GITHUB_TOKEN` の設定（推奨）

未認証の GitHub API リクエストは 1 時間あたり 60 回に制限されます。検索前に読み取り専用の Personal Access Token を設定してください。

```powershell
# Windows (PowerShell)
$env:GITHUB_TOKEN = "your_github_token"
```

```bash
# macOS / Linux
export GITHUB_TOKEN="your_github_token"
```

## 使い方

対象プロジェクトのルートディレクトリで実行します。

```bash
# 1. プロジェクト構成と検出されたエージェントを確認
skillscout scan .

# 2. 対話形式でスキルを検索・インストール（既定モード）
skillscout discover .

# 3. 複数のエージェントへ同時にインストール
skillscout discover . --target opencode,claude,cursor,gemini,antigravity

# 4. 指定した GitHub リポジトリから直接インストール
skillscout add anthropics/skills:skills/pdf . --target claude,opencode

# 5. 自動モード（セットアップスクリプト向け）
skillscout discover . --auto --min-score 60 --target agents
```

導入済みスキルの管理コマンド:

```bash
# skills-lock.json に記録されたスキル一覧を表示
skillscout list .

# ローカルファイルの SHA-256 ハッシュを検証
skillscout verify .

# すべてのターゲットとロックファイルからスキルを削除
skillscout remove skill-name .
```

エージェントごとの詳細な手順は [panduan-install.md](panduan-install.md) を参照してください。

## プロジェクト構成

```text
skillscout/
├── pyproject.toml
├── panduan-install.md
├── src/skillscout/
│   ├── cli.py            # 対話型 CLI とサブコマンド
│   ├── github_client.py  # GitHub REST API クライアント・キャッシュ・SHA 指定取得
│   ├── installer.py      # マルチエージェントインストーラーと lockfile 管理
│   ├── models.py         # コアデータモデル
│   ├── scanner.py        # 読み取り専用マニフェストスキャナー
│   ├── scorer.py         # SKILL.md 解析とスコア算出
│   ├── security.py       # サプライチェーン監査ゲート
│   └── targets.py        # AI エージェント別ディレクトリ定義
└── tests/                # 単体テスト・E2E CLI テスト
```

## 開発とテスト

開発用依存関係をインストールして `pytest` を実行します。

```bash
pip install -e ".[dev]"
pytest -v
```

## ライセンス

[MIT](LICENSE) ライセンスの下で公開されています。
