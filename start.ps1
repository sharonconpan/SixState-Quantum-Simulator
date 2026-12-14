# Arranca el backend (FastAPI, con .venv) y el frontend (Vite).
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$python = Join-Path $root 'six_state\.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { throw "No existe $python. Sigue los pasos de instalacion del README.md." }
& $python -c "from importlib.util import find_spec as f; import sys; sys.exit(any(f(m) is None for m in ['qiskit','qiskit_aer','qiskit_ibm_runtime','numpy','pandas','openpyxl','halo','alive_progress','fastapi','uvicorn']))"
if ($LASTEXITCODE -ne 0) { throw "Faltan dependencias de Python. Ejecuta: six_state\.venv\Scripts\python.exe -m pip install -r requirements.txt -r backend\requirements.txt" }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { throw "No se encuentra npm. Instala Node.js 20.19 o superior y abre una terminal nueva." }
if (-not (Test-Path (Join-Path $root 'frontend\node_modules\vite'))) {
    npm install --prefix "$root\frontend"
    if ($LASTEXITCODE -ne 0) { throw "Fallo 'npm install'. Revisa el error de arriba." }
}
# Con otro programa en el puerto 8000, la interfaz hablaria con ese programa y no con esta API.
if (Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue) {
    throw "El puerto 8000 esta ocupado (quizas otra copia de la aplicacion). Cierrala y vuelve a intentarlo."
}

$api = Start-Process -FilePath $python -ArgumentList '-m','uvicorn','main:app','--app-dir',"`"$root\backend`"",'--host','127.0.0.1','--port','8000' -NoNewWindow -PassThru
try {
    Write-Host 'Iniciando la API (la primera vez puede tardar un minuto)...'
    while ($true) {
        if ($api.HasExited) { throw "La API se cerro al arrancar. Revisa el error de arriba." }
        try { $null = Invoke-RestMethod 'http://127.0.0.1:8000/api/health' -TimeoutSec 5; break } catch { Start-Sleep -Seconds 1 }
    }
    Write-Host 'Abre http://localhost:5173  (Ctrl+C para detener)'
    npm run dev --prefix "$root\frontend"
} finally {
    if (-not $api.HasExited) { taskkill /PID $api.Id /T /F | Out-Null }
}
