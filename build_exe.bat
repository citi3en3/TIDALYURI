@echo off
REM Build standalone EXE for Tidal Downloader GUI
REM No installation needed after - just run the .exe

setlocal enabledelayedexpansion

echo.
echo ==========================================
echo   Tidal Downloader - Build Executable
echo ==========================================
echo.

REM Check if venv exists
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate venv
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Install PyInstaller
echo Installing PyInstaller...
pip install pyinstaller --quiet

REM Build executable
echo.
echo Building executable (this may take a minute)...
echo.

python -m PyInstaller --onefile --windowed --name TidalDownloader ^
    --hidden-import=tkinter ^
    --hidden-import=webbrowser ^
    --hidden-import=subprocess ^
    --hidden-import=threading ^
    --collect-all=tkinter ^
    gui.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==========================================
    echo   ✓ BUILD SUCCESS!
    echo ==========================================
    echo.
    echo Executable: dist\TidalDownloader.exe
    echo.
    echo Next steps:
    echo 1. Run: dist\TidalDownloader.exe
    echo 2. To create desktop shortcut:
    echo    - Right-click TidalDownloader.exe
    echo    - Send to ^> Desktop (create shortcut)
    echo.
    echo To run the installer version:
    echo   Run: build_installer.bat
    echo.
) else (
    echo.
    echo ✗ BUILD FAILED
    echo Check the errors above
    echo.
)

pause
