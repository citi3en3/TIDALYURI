"""Watch for code/resource changes and auto-run build_exe.bat

Usage:
  python scripts/watch_and_build.py [--paths path1,path2] [--debounce 2] [--dry-run]

By default it watches these patterns:
 - *.py, *.spec, resources/*, gui.py, installer.nsi

It will run 'build_exe.bat' in repo root when a change is detected.

Note: The script performs a real build command when not run with --dry-run. It will not ask for confirmation.
"""
import argparse
import os
import sys
import subprocess
import time
from pathlib import Path

try:
    from watchdog.observers import Observer
    from watchdog.events import PatternMatchingEventHandler
except Exception:
    Observer = None
    PatternMatchingEventHandler = None

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PATTERNS = ["*.py", "*.spec", "installer.nsi", "gui.py", "resources/*"]
BUILD_CMD = ["build_exe.bat"] if os.name == 'nt' else ["./build_exe.bat"]

BaseEventHandler = PatternMatchingEventHandler if PatternMatchingEventHandler is not None else object

class RebuildHandler(BaseEventHandler):
    def __init__(self, patterns, debounce, dry_run):
        # If we don't have a real PatternMatchingEventHandler, avoid calling super
        if PatternMatchingEventHandler is not None:
            super().__init__(patterns=patterns, ignore_directories=False, case_sensitive=False)
        self.debounce = debounce
        self._last = 0
        self.dry_run = dry_run

    def on_any_event(self, event):
        now = time.time()
        if now - self._last < self.debounce:
            return
        self._last = now
        src_path = Path(event.src_path)
        print(f"Change detected: {event.event_type} -> {src_path}")
        self.run_build()

    def run_build(self):
        if self.dry_run:
            print("[dry-run] Would run:", " ".join(BUILD_CMD))
            return
        print("Running build:", " ".join(BUILD_CMD))
        try:
            res = subprocess.run(BUILD_CMD, cwd=REPO_ROOT, shell=False)
            if res.returncode == 0:
                print("Build finished successfully.")
            else:
                print(f"Build failed (exit {res.returncode}).")
        except FileNotFoundError:
            # Fallback: try pyinstaller command
            print("build_exe.bat not found, trying 'pyinstaller TidalDownloader.spec'")
            subprocess.run([sys.executable, "-m", "PyInstaller", "TidalDownloader.spec"], cwd=REPO_ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paths", help="comma-separated paths to watch", default=None)
    ap.add_argument("--debounce", help="seconds to debounce events", type=float, default=1.5)
    ap.add_argument("--dry-run", help="don't actually run the build", action='store_true')
    args = ap.parse_args()

    patterns = DEFAULT_PATTERNS
    if args.paths:
        patterns = [p.strip() for p in args.paths.split(',') if p.strip()]

    print("Watching patterns:", patterns)
    print("Repo root:", REPO_ROOT)
    print("Debounce:", args.debounce, "sec")
    print("Dry run:", args.dry_run)

    if Observer is None or PatternMatchingEventHandler is None:
        print("watchdog not installed or incomplete; please run: pip install watchdog")
        print("Exiting.")
        sys.exit(1)

    handler = RebuildHandler(patterns=patterns, debounce=args.debounce, dry_run=args.dry_run)
    observer = Observer()
    observer.schedule(handler, str(REPO_ROOT), recursive=True)
    observer.start()
    try:
        # initial build once on start (user requested always rebuild on changes)
        if not args.dry_run:
            handler.run_build()
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == '__main__':
    main()
