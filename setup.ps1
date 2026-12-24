# Installs the engine and any missing voices. Run again any time; it skips what is already there.
#   setup.cmd            engine + Piper voices for 7 languages (about 540 MB)
#   setup.cmd -Hindi     also builds the two MIT-licensed SYSPIN Hindi voices (needs PyTorch, a few GB of disk while building)
param([switch]$Hindi)
Set-Location $PSScriptRoot
$ErrorActionPreference = "Stop"
function Stop-OnError($what) { if ($LASTEXITCODE -ne 0) { Write-Host "$what failed." -ForegroundColor Red; exit 1 } }

if (-not (Test-Path .venv\Scripts\python.exe)) { py -3.11 -m venv .venv; Stop-OnError "Creating the environment" }
if (-not (Test-Path .venv\Scripts\pip.exe)) { .venv\Scripts\python.exe -m ensurepip; Stop-OnError "Installing pip" }
.venv\Scripts\python.exe -m pip install -q -r requirements.txt; Stop-OnError "Installing packages"

New-Item -ItemType Directory -Force voices | Out-Null
$base = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
foreach ($v in "bn_BD","gu_IN","kn_IN","ml_IN","mr_IN","ta_IN","te_IN") {
    foreach ($ext in "onnx.json","onnx") {
        $file = "$v-google-medium.$ext"
        if (Test-Path "voices\$file") { continue }
        Write-Host "Downloading $file"
        curl.exe -fL --retry 5 -C - -o "voices\$file.part" "$base/$($v.Substring(0,2))/$v/google/medium/$file"
        Stop-OnError "Downloading $file"
        Move-Item "voices\$file.part" "voices\$file"
    }
}

if ($Hindi) {
    $py = "build\venv\Scripts\python.exe"
    foreach ($g in "Female","Male") {
        $name = $g.ToLower()
        if (Test-Path "voices\hi_IN-syspin_$name.onnx.json") { continue }
        if (-not (Test-Path $py)) { py -3.11 -m venv build\venv; Stop-OnError "Creating the build environment" }
        & $py -m pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu; Stop-OnError "Installing PyTorch"
        & $py -m pip install -q -r tools\requirements-convert.txt; Stop-OnError "Installing the converter"
        if (-not (Test-Path "build\syspin_hi_$name\generator.npz")) {
            .venv\Scripts\python.exe tools\fetch_generator.py "SYSPIN/vits_Hindi_$g" "build\syspin_hi_$name"; Stop-OnError "Downloading the $g voice"
        }
        & $py tools\convert_syspin.py "build\syspin_hi_$name" "voices\hi_IN-syspin_$name.onnx" hi; Stop-OnError "Converting the $g voice"
    }
}
Write-Host "`nReady. Installed voices:"
.venv\Scripts\python.exe -m shribi_tts --list
Write-Host "Start with: run.cmd"
