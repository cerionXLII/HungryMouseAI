$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
uv sync --frozen
if ($LASTEXITCODE) {throw 'Python setup failed'}
Push-Location frontend
try {
    npm.cmd ci
    if ($LASTEXITCODE) {throw 'npm setup failed'}
    npm.cmd run build
    if ($LASTEXITCODE) {throw 'Frontend build failed'}
} finally {Pop-Location}
