@echo off
REM Setup script to add ffmpeg to PATH and test both tiddl and ffmpeg

echo.
echo ========================================
echo Tiddl + FFmpeg Setup
echo ========================================
echo.

REM Add ffmpeg to PATH
set "FFMPEG_PATH=F:\GITHUB\Tools\ffmpeg-master-latest-win64-gpl-shared\ffmpeg-master-latest-win64-gpl-shared\bin"
set "PATH=%FFMPEG_PATH%;%PATH%"

echo [✓] Added ffmpeg to PATH: %FFMPEG_PATH%
echo.

REM Test ffmpeg
echo Testing ffmpeg...
"%FFMPEG_PATH%\ffmpeg.exe" -version | findstr /I "ffmpeg version" >nul
if %errorlevel% equ 0 (
    echo [✓] ffmpeg is working
) else (
    echo [✗] ffmpeg test failed
)

echo.

REM Test tiddl
echo Testing tiddl...
F:/GITHUB/Tools/TIDALDOWNLOAD/.venv/Scripts/tiddl.exe --help | findstr /I "tiddl" >nul
if %errorlevel% equ 0 (
    echo [✓] tiddl is working
) else (
    echo [✗] tiddl test failed
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Authenticate: tiddl auth login
echo 2. Download: tiddl download url ^<tidal-url^>
echo.
pause
