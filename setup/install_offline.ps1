# Run on the NEW laptop (no internet needed), from the copied project root:
#     powershell -ExecutionPolicy Bypass -File setup\install_offline.ps1
#
# Needs: Windows 64-bit + Python 3.11 64-bit (python.org, "Add to PATH" ticked).
# Uses offline\wheels + models\ made by setup\make_offline_bundle.ps1 on the first laptop.

$ErrorActionPreference = "Stop"
if (-not (Test-Path offline\requirements.lock)) { throw "offline\ folder missing: copy it from the first laptop" }

& py -3.11 --version
if ($LASTEXITCODE -ne 0) { throw "Python 3.11 not found. Install it from python.org (64-bit)." }

if (-not (Test-Path .venv)) {
    Write-Host "Creating .venv" -ForegroundColor Cyan
    & py -3.11 -m venv .venv
}
$py = ".\.venv\Scripts\python.exe"

Write-Host "Installing packages from offline\wheels (no internet)" -ForegroundColor Cyan
& $py -m pip install --no-index --find-links offline\wheels -r offline\requirements.lock
if ($LASTEXITCODE -ne 0) { throw "offline install failed" }

Write-Host "Checking the voice model loads offline" -ForegroundColor Cyan
$env:HF_HUB_OFFLINE = "1"
& $py -m voice.tts --bench
if ($LASTEXITCODE -ne 0) { throw "TTS check failed" }

Write-Host "All set. Start the app with:  setup\run.ps1" -ForegroundColor Green
