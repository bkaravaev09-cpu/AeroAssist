# Builds dist\AeroAssist (PyInstaller, one folder) and, when Inno Setup is installed, the installer.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
& "$root\venv\Scripts\python.exe" "scripts\get_speech_model.py"
& "$root\venv\Scripts\python.exe" -m PyInstaller "installer\AeroAssist.spec" --noconfirm --clean
$iscc = Get-Command ISCC.exe -ErrorAction SilentlyContinue
if (-not $iscc) { $iscc = Get-Item "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" -ErrorAction SilentlyContinue }
if ($iscc) { & $iscc.Source "installer\AeroAssist.iss" } else { Write-Host "Inno Setup not found: installer skipped (dist\AeroAssist is ready)." }
