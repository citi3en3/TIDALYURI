$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$PythonW = Join-Path $RepoRoot ".venv\Scripts\pythonw.exe"
if (-not (Test-Path $PythonW)) {
    # Fallback if venv not found there
    $PythonW = "pythonw.exe" 
}

$GuiScript = Join-Path $RepoRoot "gui.py"
$IconFile = Join-Path $RepoRoot "resources\icon.ico"
$DesktopPath = [Environment]::GetFolderPath("Desktop")
# Remove old dev shortcut if it exists
$OldShortcut = Join-Path $DesktopPath "Tidal Downloader (Dev).lnk"
if (Test-Path $OldShortcut) { Remove-Item $OldShortcut }

$ShortcutPath = Join-Path $DesktopPath "Tidal Downloader.lnk"

$WScriptShell = New-Object -ComObject WScript.Shell
$Shortcut = $WScriptShell.CreateShortcut($ShortcutPath)

# Point directly to pythonw.exe to avoid CMD window entirely
$Shortcut.TargetPath = $PythonW
$Shortcut.Arguments = """$GuiScript"""
$Shortcut.IconLocation = $IconFile
$Shortcut.WorkingDirectory = $RepoRoot.Path

$Shortcut.Save()
Write-Host "Modern Windowless Shortcut created at $ShortcutPath"
