#!/bin/bash
set -e

cd "$(dirname "$0")/.."

echo "=== Ticket Hunter macOS Build Script ==="

# 仮想環境のアクティベート確認
if [ -z "$VIRTUAL_ENV" ]; then
    echo "警告: 仮想環境がアクティブではありません"
    echo "venv をアクティベートしてから実行してください:"
    echo "  source venv/bin/activate"
    exit 1
fi

# 依存関係のインストール確認
echo "依存関係を確認しています..."
pip install pyinstaller --quiet

# Playwrightブラウザの確認
if [ ! -d "$HOME/Library/Caches/ms-playwright/chromium-1200" ]; then
    echo "Playwrightブラウザをインストールしています..."
    playwright install chromium
fi

# ビルド
echo "PyInstallerでビルドしています..."
pyinstaller ticket-hunter.spec --noconfirm

echo ""
echo "=== ビルド完了 ==="
echo "アプリケーション: dist/Ticket Hunter.app"
echo ""

# DMG作成（create-dmgがインストールされている場合）
if command -v create-dmg &> /dev/null; then
    echo "DMGを作成しています..."

    # 既存のDMGを削除
    rm -f "dist/Ticket Hunter.dmg"

    create-dmg \
        --volname "Ticket Hunter" \
        --window-size 600 400 \
        --icon-size 100 \
        --app-drop-link 400 200 \
        --icon "Ticket Hunter.app" 200 200 \
        "dist/Ticket Hunter.dmg" \
        "dist/Ticket Hunter.app" \
        || echo "DMG作成に失敗しました（create-dmgの設定を確認してください）"

    if [ -f "dist/Ticket Hunter.dmg" ]; then
        echo ""
        echo "=== DMG作成完了 ==="
        echo "DMGファイル: dist/Ticket Hunter.dmg"
    fi
else
    echo ""
    echo "ヒント: DMGを作成するには create-dmg をインストールしてください:"
    echo "  brew install create-dmg"
fi
