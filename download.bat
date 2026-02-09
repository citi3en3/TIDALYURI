@echo off
REM Tidal Album Downloader & Converter - Simple Batch Launcher
REM This is the MOST RELIABLE method - uses the proven PowerShell script

setlocal enabledelayedexpansion

set SCRIPT_DIR=F:\GITHUB\Tools\TIDALDOWNLOAD
set PS_SCRIPT=%SCRIPT_DIR%\tidal-convert.ps1
set MUSIC_DIR=B:\4. MUSIC\NEW DOWNLOADS\Albums

cls
echo.
echo ======================================================================
echo     TIDAL ALBUM DOWNLOADER ^& CONVERTER
echo ======================================================================
echo.
echo This tool downloads albums from Tidal and converts them to MP3 320k
echo.

:GETURL
echo.
set /p ALBUM_URL="Paste Tidal album URL (https://tidal.com/album/XXXXX): "

if "!ALBUM_URL!"=="" (
    echo Error: URL cannot be empty
    goto GETURL
)

echo !ALBUM_URL! | find "tidal.com/album" >nul
if errorlevel 1 (
    echo Error: Invalid URL. Must contain: tidal.com/album
    goto GETURL
)

echo.
echo Starting download and conversion...
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& '!PS_SCRIPT!' -AlbumUrl '!ALBUM_URL!'"

echo.
echo.
echo Download and conversion complete!
echo Music saved to: !MUSIC_DIR!
echo.
pause
