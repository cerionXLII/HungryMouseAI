Set-Location $PSScriptRoot
if (!(Test-Path frontend/dist/index.html)) {throw 'Run .\setup.ps1 first'}
Write-Host 'Open http://127.0.0.1:8765'
uv run --no-sync uvicorn backend.server:app --host 127.0.0.1 --port 8765
