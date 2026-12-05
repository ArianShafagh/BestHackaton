# Start the app fully offline with the real examiner voice.
#     powershell -ExecutionPolicy Bypass -File setup\run.ps1
# Real speech-to-text too:   setup\run.ps1 -RealStt
param([switch]$RealStt)

$env:HF_HUB_OFFLINE = "1"          # never touch the network for models
$env:USE_FAKES_TTS = "0"           # real Kokoro voice
if (Test-Path models\whisper-small) { $env:WHISPER_MODEL = (Resolve-Path models\whisper-small).Path }
if ($RealStt) { $env:USE_FAKES_STT = "0" }

& .\.venv\Scripts\python.exe -m ui.gradio_app
