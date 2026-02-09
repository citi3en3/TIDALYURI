# Tiddl + FFmpeg Setup Guide

## Current Status
✅ **Tiddl** is installed and working at `f:\GITHUB\Tools\TIDALDOWNLOAD\tiddl`
✅ **FFmpeg** is available at `F:\GITHUB\Tools\ffmpeg-master-latest-win64-gpl-shared`

## Quick Start

### PowerShell Method (Recommended)
Run this command in PowerShell:
```powershell
& 'F:\GITHUB\Tools\TIDALDOWNLOAD\setup-env.ps1'
```

This will:
- Set up the environment with helpful aliases
- Verify both tiddl and ffmpeg are working
- Show you quick commands to use

### Command Prompt Method
Run this command:
```cmd
F:\GITHUB\Tools\TIDALDOWNLOAD\setup.bat
```

## FFmpeg Setup

ffmpeg is available at: `F:\GITHUB\Tools\ffmpeg-master-latest-win64-gpl-shared\ffmpeg-master-latest-win64-gpl-shared\bin`

## Using Tiddl

Once ffmpeg is available in your PATH:

1. Authenticate with Tidal:
```powershell
F:/GITHUB/Tools/TIDALDOWNLOAD/.venv/Scripts/tiddl.exe auth login
```

2. Download tracks:
```powershell
F:/GITHUB/Tools/TIDALDOWNLOAD/.venv/Scripts/tiddl.exe download url <tidal-url>
```

## Notes
- The ffmpeg source code is cloned at: `f:\GITHUB\Tools\TIDALDOWNLOAD\ffmpeg`
- Python venv is at: `f:\GITHUB\Tools\TIDALDOWNLOAD\.venv`
- Tiddl is installed in editable mode, so you can modify the source and changes take effect immediately

## Application icon
A modern multi-resolution Windows icon is available at `resources/icon.ico`.
To regenerate it run:
```powershell
python scripts/generate_icon.py
```
When building with PyInstaller the EXE will embed this icon; re-run the installer build to pick it up.  
Note: Windows may cache icons — unpin and re-pin the taskbar entry after you install the new EXE to see updates immediately.

## Auto-rebuild on changes
If you want the EXE to be rebuilt automatically whenever you change source files or resources, you can run the watcher:

```powershell
# activate venv (if used)
.\.venv\Scripts\activate.ps1
# start watcher (runs build_exe.bat on changes)
python scripts\watch_and_build.py
# or use the convenient batch wrapper:
watch_build.bat
```

The watcher will run `build_exe.bat` automatically on changes and will perform one initial build when started. If you want to test without actually building, run it with `--dry-run`.

The watcher requires the Python package `watchdog` (added to `requirements.txt`). Run `pip install -r requirements.txt` to install it.
