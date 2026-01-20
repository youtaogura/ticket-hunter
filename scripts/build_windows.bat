@echo off
setlocal

echo === Ticket Hunter Windows Build Script ===

REM Check virtual environment
if not defined VIRTUAL_ENV (
    echo Warning: Virtual environment is not active
    echo Please activate venv first:
    echo   venv\Scripts\activate
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
pip install pyinstaller --quiet

REM Build
echo Building with PyInstaller...
pyinstaller ticket-hunter-win.spec --noconfirm

echo.
echo === Build Complete ===
echo Application: dist\Ticket Hunter\Ticket Hunter.exe
echo.

endlocal
