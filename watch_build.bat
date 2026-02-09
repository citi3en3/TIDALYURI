@echo off
REM Activate venv if present, then run the watcher
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)
python scripts\watch_and_build.py %*
