# Ticket Hunter

relief-ticket.jp のチケット自動購入アプリ

## セットアップ

```bash
# 依存関係のインストール
pip install -r requirements.txt

# Playwright ブラウザのインストール
playwright install chromium

# 環境変数の設定
cp .env.example .env
# .env を編集して LINE_CHANNEL_ACCESS_TOKEN と LINE_USER_ID を設定
```

## 使い方

```bash
# 基本実行
python main.py --url /events/artist/40/127

# 公演日でフィルター
python main.py --url /events/artist/40/127 --date "2026/01/23"

# 公演日・時間でフィルター
python main.py --url /events/artist/40/127 --date "2026/01/23" --time "18:00"

# チケット枚数を指定
python main.py --url /events/artist/40/127 --quantity 2

# 別プロファイルで並列実行
python main.py --url /events/artist/40/127 --profile p1
python main.py --url /events/artist/40/128 --profile p2
```

## コマンドオプション

| オプション | 短縮形 | 説明 |
|-----------|--------|------|
| `--url` | `-u` | イベントページのパス（必須） |
| `--date` | `-d` | 公演日（例: 2026/01/23） |
| `--time` | `-t` | 公演時間（例: 18:00） |
| `--quantity` | `-q` | 購入するチケット枚数（デフォルト: 1） |
| `--profile` | `-p` | ブラウザプロファイル名（並列実行時に別名を指定） |

## 機能

- ログイン状態の保持（ブラウザデータを `.browser_data/` に保存）
- チケット発見時に LINE 通知
- 1時間ごとに分割されたログファイル（`logs/` に保存）
