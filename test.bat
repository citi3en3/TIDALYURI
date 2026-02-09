@echo off
setlocal enabledelayedexpansion

set "FFMPEG_BIN=F:\GITHUB\Tools\ffmpeg-master-latest-win64-gpl-shared\ffmpeg-master-latest-win64-gpl-shared\bin"
set "TIDDL_VENV=F:\GITHUB\Tools\TIDALDOWNLOAD\.venv\Scripts"

cls
echo.
echo ====================================
echo   Tiddl + FFmpeg - All Set!
echo ====================================
echo.

echo Testing ffmpeg...
"%FFMPEG_BIN%\ffmpeg.exe" -version 2>&1 | findstr "ffmpeg version" >nul
if %errorlevel% equ 0 (
    echo [OK] FFmpeg is working
) else (
    echo [FAIL] FFmpeg not found
)

echo.
echo Testing tiddl...
"%TIDDL_VENV%\tiddl.exe" --help 2>nul | findstr "tiddl" >nul
if %errorlevel% equ 0 (
    echo [OK] Tiddl is working
) else (
    echo [FAIL] Tiddl not found
)

echo.
echo ====================================
echo Quick Start:
echo.
echo 1. Add ffmpeg to PATH (Windows):
echo    setx PATH "%FFMPEG_BIN%;%%PATH%%"
echo.
echo 2. Authenticate with Tidal:
echo    tiddl auth login
echo.
echo 3. Download tracks:
echo    tiddl download url https://tidal.com/track/...
echo.
echo ====================================
echo.
pause
