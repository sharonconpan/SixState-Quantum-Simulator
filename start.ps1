# Arranca el backend (FastAPI, con .venv) y el frontend (Vite).
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$python = Join-Path $root 'six_state\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw "No existe $python. Sigue los pasos de instalacion en LEEME.md." }
if (-not (Test-Path (Join-Path $root 'frontend\node_modules'))) { npm install --prefix "$root\frontend" }

$api = Start-Process -FilePath $python -ArgumentList '-m','uvicorn','main:app','--app-dir',"`"$root\backend`"",'--host','127.0.0.1','--port','8000' -NoNewWindow -PassThru
try {
    Write-Host 'Abre http://localhost:5173  (Ctrl+C para detener)'
    npm run dev --prefix "$root\frontend"
} finally {
    if (-not $api.HasExited) { taskkill /PID $api.Id /T /F | Out-Null }
}
