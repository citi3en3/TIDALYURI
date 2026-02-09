param(
    [Parameter(Mandatory=$true)]
    [string]$AlbumUrl,
    
    [Parameter(Mandatory=$false)]
    [string]$OutputDir = "B:\4. MUSIC\NEW DOWNLOADS\Albums",
    
    [Parameter(Mandatory=$false)]
    [string]$TiddlPath = "F:\GITHUB\Tools\TIDALDOWNLOAD\.venv\Scripts\tiddl.exe",
    
    [Parameter(Mandatory=$false)]
    [string]$FFmpegPath = "F:\GITHUB\Tools\ffmpeg-master-latest-win64-gpl-shared\ffmpeg-master-latest-win64-gpl-shared\bin\ffmpeg.exe",
    
    [Parameter(Mandatory=$false)]
    [boolean]$ConvertToMp3 = $true
)

# Set UTF-8 encoding for output to handle Cyrillic/Unicode characters
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

# Disable Rich library colors to avoid Unicode encoding issues
$env:TERM = "dumb"
$env:NO_COLOR = "1"
$env:RICH_SUPPRESS_COLORS = "1"

if (-not (Test-Path $TiddlPath)) {
    Write-Host "ERROR: tiddl not found" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $FFmpegPath)) {
    # Try to auto-detect ffmpeg from PATH
    $ffCmd = Get-Command ffmpeg -ErrorAction SilentlyContinue
    if ($ffCmd -and (Test-Path $ffCmd.Source)) {
        $FFmpegPath = $ffCmd.Source
        Write-Host "Auto-detected ffmpeg at: $FFmpegPath" -ForegroundColor Yellow
    }
    else {
        Write-Host "ERROR: ffmpeg not found" -ForegroundColor Red
        Write-Host "Tip: Install a full FFmpeg build with libmp3lame and add it to PATH" -ForegroundColor Yellow
        exit 1
    }
}

if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Path $OutputDir -Force | Out-Null
}

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "Tidal Album Converter" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "URL: $AlbumUrl"
Write-Host "Output: $OutputDir"
Write-Host ""

Write-Host "[1/3] Downloading album..." -ForegroundColor Yellow

# Add ffmpeg to PATH so tiddl can find it
$ffmpegDir = Split-Path -Parent $FFmpegPath
$env:PATH = "$ffmpegDir;$env:PATH"

# Use a unique per-run directory to avoid scanning conflicts between runs
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$runDir = Join-Path $OutputDir "run-$timestamp"
New-Item -ItemType Directory -Path $runDir -Force | Out-Null

# Add timeout and better error handling
function Invoke-TiddlDownload {
    param(
        [string]$url,
        [string]$outDir
    )
    try {
        $process = Start-Process -FilePath $TiddlPath -ArgumentList "download", "-p", "`"$outDir`"", "-q", "max", "url", "`"$url`"" -NoNewWindow -PassThru -Wait -ErrorAction Stop
        if ($process.ExitCode -ne 0) {
            Write-Host "WARNING: Download exited with code $($process.ExitCode)" -ForegroundColor Yellow
        }
        return $true
    }
    catch {
        Write-Host "ERROR: Download failed - $_" -ForegroundColor Red
        return $false
    }
}

$attempt = 1
$maxAttempts = 3
do {
    Write-Host "Attempt $attempt/$maxAttempts" -ForegroundColor Yellow
    $ok = Invoke-TiddlDownload -url $AlbumUrl -outDir $runDir
    if (-not $ok) {
        $attempt++
        Start-Sleep -Seconds 3
        continue
    }

    # Poll for audio files to appear (handles slow/large albums)
    $maxWaitSec = 600
    $startTime = Get-Date
    do {
        $flacAll = @(Get-ChildItem -Path $runDir -Filter "*.flac" -File -Recurse -ErrorAction SilentlyContinue)
        $m4aAll  = @(Get-ChildItem -Path $runDir -Filter "*.m4a"  -File -Recurse -ErrorAction SilentlyContinue)
        $audioAll = @($flacAll + $m4aAll) | Where-Object { $_.Length -gt 0 }
        if ($audioAll.Count -gt 0) { break }
        Start-Sleep -Seconds 3
    } while (((Get-Date) - $startTime).TotalSeconds -lt $maxWaitSec)

    if ($audioAll.Count -gt 0) { break }
    Write-Host "WARNING: No audio files detected yet, retrying download..." -ForegroundColor Yellow
    $attempt++
} while ($attempt -le $maxAttempts)

if ($audioAll.Count -eq 0) {
    Write-Host "ERROR: No audio files detected after $maxAttempts attempts" -ForegroundColor Red
    Write-Host "Checked folder: $runDir" -ForegroundColor Yellow
    exit 1
}

Write-Host "Download complete" -ForegroundColor Green
Write-Host ""

Write-Host "[2/3] Finding album..." -ForegroundColor Yellow

# Find album directory based on detected files within this run
$albumDir = $null
$latest = $audioAll | Sort-Object CreationTime -Descending | Select-Object -First 1
if ($latest -and $latest.DirectoryName) {
    $albumDir = Get-Item -Path $latest.DirectoryName -ErrorAction SilentlyContinue
}

if (-not $albumDir) {
    Write-Host "ERROR: No album with audio files found" -ForegroundColor Red
    Write-Host "Checked folder: $runDir" -ForegroundColor Yellow
    exit 1
}

Write-Host "Album: $($albumDir.Name)" -ForegroundColor Green
Write-Host ""

if ($ConvertToMp3) {
    Write-Host "[3/3] Converting to MP3..." -ForegroundColor Yellow
} else {
    Write-Host "[3/3] Download complete!" -ForegroundColor Green
}

$flacFiles = @(Get-ChildItem -Path $albumDir.FullName -Filter "*.flac" -ErrorAction SilentlyContinue)

# Remove corrupted files (0 size files)
foreach ($file in $flacFiles) {
    if ($file.Length -eq 0) {
        Write-Host "Removing corrupted file: $($file.Name)" -ForegroundColor Yellow
        Remove-Item -Path $file.FullName -Force
    }
}

# Get valid FLAC files only
$flacFiles = @(Get-ChildItem -Path $albumDir.FullName -Filter "*.flac" -ErrorAction SilentlyContinue | Where-Object { $_.Length -gt 0 })

# Fallback: if no FLAC, try M4A (some albums are only AAC/ALAC)
if ($flacFiles.Count -eq 0) {
    $m4aFiles = @(Get-ChildItem -Path $albumDir.FullName -Filter "*.m4a" -ErrorAction SilentlyContinue)

    foreach ($file in $m4aFiles) {
        if ($file.Length -eq 0) {
            Write-Host "Removing corrupted file: $($file.Name)" -ForegroundColor Yellow
            Remove-Item -Path $file.FullName -Force
        }
    }

    $m4aFiles = @(Get-ChildItem -Path $albumDir.FullName -Filter "*.m4a" -ErrorAction SilentlyContinue | Where-Object { $_.Length -gt 0 })

    if ($m4aFiles.Count -eq 0) {
        Write-Host "ERROR: No valid FLAC or M4A files found. tiddl may have failed." -ForegroundColor Red
        Write-Host "Try: 1) Verify you have internet connection" -ForegroundColor Yellow
        Write-Host "     2) Manually delete this album folder and try again" -ForegroundColor Yellow
        Write-Host "     3) Check if ffmpeg is installed and in PATH" -ForegroundColor Yellow
        exit 1
    }

    # Explicit warning so GUI highlights it
    Write-Host "⚠ WARNING: No FLAC found. Using M4A files for conversion." -ForegroundColor Yellow
    Write-Host "⚠ Using M4A: $($m4aFiles.Count) tracks" -ForegroundColor Yellow
    $flacFiles = $m4aFiles
}

if (-not $ConvertToMp3) {
    Write-Host ""
    Write-Host "======================================" -ForegroundColor Green
    Write-Host "Complete: $($flacFiles.Count) FLAC files downloaded" -ForegroundColor Green
    Write-Host "Location: $($albumDir.FullName)" -ForegroundColor Green
    Write-Host "======================================" -ForegroundColor Green
    Write-Host ""
    exit 0
}

# Validate FFmpeg supports MP3 conversion (libmp3lame)
try {
    $encodersOut = & $FFmpegPath -hide_banner -encoders 2>&1
} catch {
    $encodersOut = ""
}

if (-not ($encodersOut -match "libmp3lame")) {
    Write-Host "⚠ WARNING: FFmpeg build missing libmp3lame encoder." -ForegroundColor Yellow
    Write-Host "   MP3 conversion requires a build with libmp3lame." -ForegroundColor Yellow
    Write-Host "   Tip: Install a full FFmpeg build or run with -ConvertToMp3 \$false" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "======================================" -ForegroundColor Green
    Write-Host "Complete: $($flacFiles.Count) FLAC files downloaded" -ForegroundColor Green
    Write-Host "Location: $($albumDir.FullName)" -ForegroundColor Green
    Write-Host "======================================" -ForegroundColor Green
    Write-Host ""
    exit 0
}

Write-Host "Found $($flacFiles.Count) tracks" -ForegroundColor Green

$coverFile = $null
$covers = @(Get-ChildItem -Path $albumDir.FullName -Filter "cover.*" -ErrorAction SilentlyContinue)
if ($covers.Count -gt 0) {
    $coverFile = $covers[0]
    Write-Host "Found cover: $($coverFile.Name)" -ForegroundColor Green
}

Write-Host ""

$converted = 0

foreach ($flacFile in $flacFiles) {
    # Support both .flac and .m4a inputs
    $mp3File = $flacFile.FullName -replace '\.(flac|m4a)$', '.mp3'
    $trackName = [System.IO.Path]::GetFileNameWithoutExtension($flacFile.Name)
    
    Write-Host "Converting: $trackName..." -ForegroundColor Cyan
    
    # Build command using string directly, not array (cleaner handling of quotes)
    $cmd = "-y -i `"$($flacFile.FullName)`""
    
    if ($coverFile) {
        $cmd += " -i `"$($coverFile.FullName)`""
    }
    
    $cmd += " -map 0:a"
    
    if ($coverFile) {
        $cmd += " -map 1 -disposition:v:0 attached_pic"
    }
    
    $cmd += " -c:a libmp3lame -b:a 320k -id3v2_version 3"
    $cmd += " -metadata:s:v title=`"Album cover`""
    $cmd += " -metadata:s:v comment=`"Cover (front)`""
    $cmd += " `"$mp3File`""
    
    # Capture errors for better diagnostics
    $tempErr = [System.IO.Path]::GetTempFileName()
    $tempOut = [System.IO.Path]::GetTempFileName()
    
    $convStart = Get-Date
    $proc = Start-Process -FilePath $FFmpegPath -ArgumentList $cmd -NoNewWindow -PassThru -ErrorAction SilentlyContinue -RedirectStandardError $tempErr -RedirectStandardOutput $tempOut
    $proc.WaitForExit()
    $exitCode = $proc.ExitCode
    
    # Some filesystems can lag; wait briefly for output to appear
    if (-not (Test-Path $mp3File)) {
        $tries = 0
        while ($tries -lt 10 -and -not (Test-Path $mp3File)) {
            Start-Sleep -Milliseconds 300
            $tries++
        }
    }

    # Fallback: search by track name in album directory
    if (-not (Test-Path $mp3File)) {
        $guess = Get-ChildItem -Path $albumDir.FullName -Filter "*.mp3" -File -ErrorAction SilentlyContinue |
            Where-Object { [System.IO.Path]::GetFileNameWithoutExtension($_.Name) -eq $trackName } |
            Select-Object -First 1
        if ($guess) { $mp3File = $guess.FullName }
    }

    if (Test-Path $mp3File) {
        $sizeMB = [math]::Round((Get-Item $mp3File).Length / 1MB, 1)
        Write-Host "  OK ($($sizeMB)MB)" -ForegroundColor Green
        $converted++
    }
    else {
        # Last-ditch detection: any new MP3 created during this conversion
        $postMp3 = Get-ChildItem -Path $albumDir.FullName -Filter "*.mp3" -File -ErrorAction SilentlyContinue |
            Where-Object { $_.CreationTime -ge $convStart.AddSeconds(-2) -and $_.Length -gt 0 } |
            Sort-Object CreationTime -Descending |
            Select-Object -First 1
        if ($postMp3) {
            $mp3File = $postMp3.FullName
            $sizeMB = [math]::Round((Get-Item $mp3File).Length / 1MB, 1)
            Write-Host "  OK (detected) ($($sizeMB)MB)" -ForegroundColor Green
            $converted++
            Remove-Item $tempErr -Force -ErrorAction SilentlyContinue
            Remove-Item $tempOut -Force -ErrorAction SilentlyContinue
            continue
        }

        # Retry once without cover art (covers occasionally trigger failures)
        if ($coverFile) {
            Write-Host "  Retrying without cover art..." -ForegroundColor Yellow
            try { Remove-Item -Path $mp3File -Force -ErrorAction SilentlyContinue } catch {}
            $retryCmd = "-y -i `"$($flacFile.FullName)`" -map 0:a -c:a libmp3lame -b:a 320k -id3v2_version 3 `"$mp3File`""
            $rErr = [System.IO.Path]::GetTempFileName()
            $rOut = [System.IO.Path]::GetTempFileName()
            $rProc = Start-Process -FilePath $FFmpegPath -ArgumentList $retryCmd -NoNewWindow -PassThru -ErrorAction SilentlyContinue -RedirectStandardError $rErr -RedirectStandardOutput $rOut
            $rProc.WaitForExit()
            $rExit = $rProc.ExitCode
            if (-not (Test-Path $mp3File)) {
                $tries2 = 0; while ($tries2 -lt 10 -and -not (Test-Path $mp3File)) { Start-Sleep -Milliseconds 300; $tries2++ }
            }
            if (Test-Path $mp3File) {
                $sizeMB = [math]::Round((Get-Item $mp3File).Length / 1MB, 1)
                Write-Host "  OK (no cover) ($($sizeMB)MB)" -ForegroundColor Green
                $converted++
                Remove-Item $rErr -Force -ErrorAction SilentlyContinue
                Remove-Item $rOut -Force -ErrorAction SilentlyContinue
                Remove-Item $tempErr -Force -ErrorAction SilentlyContinue
                Remove-Item $tempOut -Force -ErrorAction SilentlyContinue
                continue
            }
            else {
                $errContent = Get-Content $rErr -Raw -ErrorAction SilentlyContinue
                if ($errContent -and $errContent.Trim().Length -gt 0) {
                    $linesRetry = $errContent -split "\r?\n"
                    $tailRetry = ($linesRetry | Where-Object { $_.Trim().Length -gt 0 } | Select-Object -Last 12) -join "`n"
                    Write-Host "  ERROR (retry no cover): $tailRetry" -ForegroundColor Red
                }
                Remove-Item $rErr -Force -ErrorAction SilentlyContinue
                Remove-Item $rOut -Force -ErrorAction SilentlyContinue
            }
        }

        # Show ffmpeg error if conversion failed (show tail for useful context)
        $errContent = Get-Content $tempErr -Raw -ErrorAction SilentlyContinue
        if ($errContent -and $errContent.Trim().Length -gt 0) {
            $lines = $errContent -split "\r?\n"
            $tail = ($lines | Where-Object { $_.Trim().Length -gt 0 } | Select-Object -Last 12) -join "`n"
            if ($tail -match "Unknown encoder 'libmp3lame'" -or $tail -match "codec mp3") {
                Write-Host "  ERROR: FFmpeg build lacks MP3 encoder (libmp3lame)." -ForegroundColor Red
                Write-Host "         Install full FFmpeg or skip MP3 conversion." -ForegroundColor Yellow
            }
            elseif ($tail -match "Invalid argument" -or $tail -match "Could not") {
                Write-Host "  ERROR: $tail" -ForegroundColor Red
            }
            else {
                # If ffmpeg exited successfully, treat as warning rather than error
                if ($exitCode -eq 0 -and ($tail -match "^frame=|out#0/mp3")) {
                    if ($tail.Length -gt 400) { $summary = $tail.Substring($tail.Length - 400) } else { $summary = $tail }
                    Write-Host "  WARNING: MP3 not found yet; ffmpeg output:\n$summary" -ForegroundColor Yellow
                }
                else {
                    # Print trimmed tail to avoid banner spam
                    if ($tail.Length -gt 400) { $summary = $tail.Substring($tail.Length - 400) } else { $summary = $tail }
                    Write-Host "  ERROR: $summary" -ForegroundColor Red
                }
            }
        }
        else {
            Write-Host "  FAILED" -ForegroundColor Red
        }
    }
    
    # Clean up temp files
    Remove-Item $tempErr -Force -ErrorAction SilentlyContinue
    Remove-Item $tempOut -Force -ErrorAction SilentlyContinue
}

Write-Host ""

if ($converted -gt 0) {
    Write-Host "Cleaning up FLAC files..." -ForegroundColor Yellow
    
    foreach ($flacFile in $flacFiles) {
        Remove-Item -Path $flacFile.FullName -Force -ErrorAction SilentlyContinue
    }
    
    if ($coverFile) {
        Remove-Item -Path $coverFile.FullName -Force -ErrorAction SilentlyContinue
    }
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "Complete: $converted MP3 files created" -ForegroundColor Green
Write-Host "Location: $($albumDir.FullName)" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""

# Move final album out of run-* folder into artist/album under OutputDir
try {
    $destArtistDir = Join-Path $OutputDir $albumDir.Parent.Name
    $destAlbumDir = Join-Path $destArtistDir $albumDir.Name
    New-Item -ItemType Directory -Path $destArtistDir -Force | Out-Null
    if (Test-Path $destAlbumDir) { Remove-Item -Path $destAlbumDir -Recurse -Force -ErrorAction SilentlyContinue }
    Move-Item -Path $albumDir.FullName -Destination $destArtistDir -Force -ErrorAction Stop
    $albumDir = Get-Item -Path $destAlbumDir -ErrorAction SilentlyContinue
    # Clean up now-empty run directory
    if (Test-Path $runDir) {
        Remove-Item -Path $runDir -Recurse -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Moved album to: $destAlbumDir" -ForegroundColor Green
}
catch {
    Write-Host "⚠ WARNING: Could not move album to root output: $_" -ForegroundColor Yellow
}
