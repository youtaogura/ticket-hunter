@echo off
setlocal

echo === Ticket Hunter Windows Build Script ===

REM 仮想環境のアクティベート確認
if not defined VIRTUAL_ENV (
    echo 警告: 仮想環境がアクティブではありません
    echo venv をアクティベートしてから実行してください:
    echo   venv\Scripts\activate
    exit /b 1
)

REM 依存関係のインストール確認
echo 依存関係を確認しています...
pip install pyinstaller --quiet

REM ビルド
echo PyInstallerでビルドしています...
pyinstaller ticket-hunter-windows.spec --noconfirm

echo.
echo === ビルド完了 ===
echo アプリケーション: dist\Ticket Hunter\Ticket Hunter.exe
echo.

endlocal
