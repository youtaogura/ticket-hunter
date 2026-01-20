# Ticket Hunter

relief-ticket.jp のチケット自動購入アプリ

## セットアップ

```bash
# 依存関係のインストール
pip install -r requirements.txt

# 環境変数の設定（CLI版のみ）
cp .env.example .env
# .env を編集して LINE_CHANNEL_ACCESS_TOKEN と LINE_USER_ID を設定
```

## 使い方

### GUI版

```bash
python gui_main.py
```

### CLI版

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

## コマンドオプション（CLI版）

| オプション | 短縮形 | 説明 |
|-----------|--------|------|
| `--url` | `-u` | イベントページのパス（必須） |
| `--date` | `-d` | 公演日（例: 2026/01/23） |
| `--time` | `-t` | 公演時間（例: 18:00） |
| `--quantity` | `-q` | 購入するチケット枚数（デフォルト: 1） |
| `--profile` | `-p` | ブラウザプロファイル名（並列実行時に別名を指定） |
| `--wait` | `-w` | 各操作後の待機時間（秒） |

## 機能

- ログイン状態の保持（ブラウザデータを保存）
- チケット発見時に LINE 通知
- 1時間ごとに分割されたログファイル

## ビルド

### 前提条件

- Google Chrome がインストールされていること
- Python 3.10 以上

### macOS

```bash
source venv/bin/activate
pip install pyinstaller
./scripts/build_macos.sh
```

ビルド成果物:
- `dist/Ticket Hunter.app`

### Windows

```cmd
venv\Scripts\activate
pip install pyinstaller
scripts\build_windows.bat
```

ビルド成果物:
- `dist\Ticket Hunter\Ticket Hunter.exe`

## 注意事項

- 初回起動時に「開発元を検証できません」（macOS）や「WindowsによってPCが保護されました」（Windows）と表示される場合があります
  - macOS: 「システム設定 > プライバシーとセキュリティ」から許可
  - Windows: 「詳細情報」→「実行」をクリック
