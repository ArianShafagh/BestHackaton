# Run on the laptop that ALREADY has everything installed (from the project root):
#     powershell -ExecutionPolicy Bypass -File setup\make_offline_bundle.ps1
#
# Produces offline\ (pip wheels + lock file) and models\ (Kokoro + Whisper), so another
# Windows laptop with Python 3.11 64-bit can install and run with NO internet.
# Copy the whole project folder (including offline\ and models\) via USB / shared drive.

$ErrorActionPreference = "Stop"
$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) { throw "Run from the project root after creating .venv" }

New-Item -ItemType Directory -Force offline\wheels | Out-Null

Write-Host "1/4 Kokoro voice model -> models\kokoro" -ForegroundColor Cyan
& $py -m voice.tts --export-model models\kokoro
if ($LASTEXITCODE -ne 0) { throw "Kokoro export failed" }

Write-Host "2/4 Whisper (speech-to-text) model -> models\whisper-small" -ForegroundColor Cyan
& $py -c "from huggingface_hub import snapshot_download as d; d('Systran/faster-whisper-small', local_dir='models/whisper-small')"
if ($LASTEXITCODE -ne 0) { Write-Warning "Whisper export failed (is faster-whisper installed?)" }

Write-Host "3/4 Exact package list -> offline\requirements.lock" -ForegroundColor Cyan
& $py -m pip freeze --exclude-editable | Out-File -Encoding ascii offline\requirements.lock

Write-Host "4/4 Package wheels -> offline\wheels (reuses pip's cache, so mostly no re-download)" -ForegroundColor Cyan
& $py -m pip download -r offline\requirements.lock -d offline\wheels `
    --extra-index-url https://download.pytorch.org/whl/cu124
if ($LASTEXITCODE -ne 0) { throw "pip download failed" }

$size = (Get-ChildItem -Recurse offline, models | Measure-Object Length -Sum).Sum / 1GB
Write-Host ("Done. Bundle size: {0:N1} GB. Copy the whole project folder to the other laptop," -f $size) -ForegroundColor Green
Write-Host "then run: powershell -ExecutionPolicy Bypass -File setup\install_offline.ps1" -ForegroundColor Green
