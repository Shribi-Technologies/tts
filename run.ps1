# Starts the API and web page on http://localhost:8020
param([int]$Port = 8020, [string]$BindHost = "127.0.0.1")
Set-Location $PSScriptRoot
if (-not (Test-Path .venv\Scripts\python.exe)) { Write-Host "Run setup.cmd first."; exit 1 }
Write-Host "Shribi TTS: http://localhost:$Port"
& .venv\Scripts\python.exe -m uvicorn shribi_tts.server:app --host $BindHost --port $Port
