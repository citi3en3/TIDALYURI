# Tiddl Development Environment Setup
# This script configures your environment for tiddl and ffmpeg

$TIDDL_HOME = "F:\GITHUB\Tools\TIDALDOWNLOAD"
$FFMPEG_PATH = "F:\GITHUB\Tools\ffmpeg-master-latest-win64-gpl-shared\ffmpeg-master-latest-win64-gpl-shared\bin"
$VENV_PATH = "$TIDDL_HOME\.venv\Scripts"

# Add paths to environment
$env:PATH = "$FFMPEG_PATH;$env:PATH"

# Create helpful aliases
function tiddl {
    & "$VENV_PATH\tiddl.exe" @args
}

function tiddl-login {
    Write-Host "Logging into Tidal..." -ForegroundColor Cyan
    & "$VENV_PATH\tiddl.exe" auth login
}

function tiddl-download {
    if ($args.Count -eq 0) {
        Write-Host "Usage: tiddl-download <url>" -ForegroundColor Yellow
        Write-Host "Example: tiddl-download https://tidal.com/track/103805726" -ForegroundColor Gray
        return
    }
    Write-Host "Downloading from Tidal..." -ForegroundColor Cyan
    & "$VENV_PATH\tiddl.exe" download url $args[0]
}

function tiddl-help {
    & "$VENV_PATH\tiddl.exe" --help
}

# Verify setup
Write-Host ""
Write-Host "╭─ Tiddl Environment Setup ─────────────────────────────╮" -ForegroundColor Green
Write-Host "│" -ForegroundColor Green

# Check ffmpeg
$ffmpeg_version = & "$FFMPEG_PATH\ffmpeg.exe" -version 2>&1 | Select-Object -First 1
if ($ffmpeg_version -match "ffmpeg version") {
    Write-Host "│ [✓] ffmpeg: Ready" -ForegroundColor Green
} else {
    Write-Host "│ [✗] ffmpeg: Not found" -ForegroundColor Red
}

# Check tiddl
$tiddl_version = & "$VENV_PATH\tiddl.exe" --help 2>&1 | Select-Object -First 1
if ($tiddl_version -match "tiddl") {
    Write-Host "│ [✓] tiddl:   Ready" -ForegroundColor Green
} else {
    Write-Host "│ [✗] tiddl:   Not found" -ForegroundColor Red
}

Write-Host "│" -ForegroundColor Green
Write-Host "│ Quick Commands:" -ForegroundColor Green
Write-Host "│   tiddl-login      - Login to Tidal account" -ForegroundColor Cyan
Write-Host "│   tiddl-download   - Download tracks" -ForegroundColor Cyan
Write-Host "│   tiddl-help       - Show all options" -ForegroundColor Cyan
Write-Host "│   tiddl            - Run any tiddl command" -ForegroundColor Cyan
Write-Host "│" -ForegroundColor Green
Write-Host "╰────────────────────────────────────────────────────────╯" -ForegroundColor Green
Write-Host ""
