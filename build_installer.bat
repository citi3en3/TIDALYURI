@echo off
REM Build installer with desktop shortcut for Tidal Downloader
REM Requires NSIS to be installed: https://nsis.sourceforge.io/

setlocal enabledelayedexpansion

echo.
echo ==========================================
echo   Tidal Downloader - Build Installer
echo ==========================================
echo.

REM Step 1: Build executable
echo Step 1: Building executable...
call build_exe.bat

if not exist "dist\TidalDownloader.exe" (
    echo.
    echo ✗ ERROR: Executable not found. Build failed.
    pause
    exit /b 1
)

echo Step 2: Checking for NSIS...

REM Check if NSIS is installed
set "nsis_path="
if exist "F:\Programs\NSIS\makensis.exe" (
    set "nsis_path=F:\Programs\NSIS"
) else if exist "C:\Program Files\NSIS\makensis.exe" (
    set "nsis_path=C:\Program Files\NSIS"
) else if exist "C:\Program Files (x86)\NSIS\makensis.exe" (
    set "nsis_path=C:\Program Files (x86)\NSIS"
)

if "!nsis_path!"=="" (
    echo.
    echo ⚠  NSIS not found. Download installer from:
    echo    https://nsis.sourceforge.io/Download
    echo.
    echo    After installing NSIS, run this script again.
    echo.
    echo Standalone EXE created: dist\TidalDownloader.exe
    echo.
    pause
    exit /b 1
)

echo ✓ NSIS found at: !nsis_path!
echo.
echo Step 3: Building installer...

REM Build installer
"!nsis_path!\makensis.exe" installer.nsi

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ==========================================
    echo   ✓ INSTALLER BUILD SUCCESS!
    echo ==========================================
    echo.
    echo Installer: TidalDownloader-Setup.exe
    echo.
    echo Run this to install and create desktop shortcut
    echo.
) else (
    echo.
    echo ✗ Installer build failed
    echo.
)

pause
