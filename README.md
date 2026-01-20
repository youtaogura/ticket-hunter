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

### 通常モード

全アーティスト・イベントをスキャンしてチケットをチェックします。

```bash
# 基本実行（1回のみ）
python main.py

# アーティスト名でフィルター
python main.py --artist "アーティスト名"

# アーティスト + イベント名でフィルター
python main.py --artist "アーティスト名" --event "イベント名"

# 公演日・時間でフィルター
python main.py --artist "アーティスト名" --date "2026/01/23" --time "18:00"

# 定期実行（60秒ごと）
python main.py --artist "アーティスト名" --interval 60
```

### 高速モード

イベントページを直接指定して高速にチェックします。

```bash
# 高速モード（1回のみ）
python main.py --url /events/artist/40/127

# 高速モード + 日付フィルター
python main.py --url /events/artist/40/127 --date "2026/01/23"

# 高速モード + 定期実行（1秒ごと）
python main.py --url /events/artist/40/127 --interval 1
```

## コマンドオプション

| オプション | 短縮形 | 説明 |
|-----------|--------|------|
| `--artist` | `-a` | アーティスト名（部分一致） |
| `--event` | `-e` | イベント名（部分一致） |
| `--date` | `-d` | 公演日（例: 2026/01/23） |
| `--time` | `-t` | 公演時間（例: 18:00） |
| `--interval` | `-i` | 定期実行のインターバル（秒） |
| `--url` | `-u` | 高速モード: イベントページのパスを直接指定 |

## 機能

- ログイン状態の保持（ブラウザデータを `.browser_data/` に保存）
- チケット発見時に LINE 通知
- 1時間ごとに分割されたログファイル（`logs/` に保存）
- 販売期間内の公演のみをチェック（公演5日前 11:00 〜 2日前 11:59）
