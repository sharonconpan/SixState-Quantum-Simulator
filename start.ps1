# Prepara lo que falte (entorno virtual y dependencias) y arranca la API y la interfaz.
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$venv = Join-Path $root 'six_state\.venv'
$python = Join-Path $venv 'Scripts\python.exe'
$versionOk = 'import sys; sys.exit(sys.version_info < (3, 12))'

# Ejecuta un programa en silencio y dice si termino bien.
function Test-Program($program, [string[]]$arguments) {
    try { & $program @arguments *> $null; return $LASTEXITCODE -eq 0 } catch { return $false }
}

# 1. Entorno virtual: se crea si no existe o si no funciona (por ejemplo, copiado de otro equipo).
if (-not ((Test-Path $python) -and (Test-Program $python '-c', $versionOk))) {
    $base = $null
    foreach ($candidate in @(@('python'), @('py', '-3.14'), @('py', '-3.13'), @('py', '-3.12'))) {
        $options = @($candidate | Select-Object -Skip 1)
        if (Test-Program $candidate[0] ($options + '-c' + $versionOk)) { $base = $candidate; break }
    }
    if (-not $base) { throw "Se necesita Python 3.12 o superior. Instalalo desde python.org (marca 'Add python.exe to PATH') y abre una terminal nueva." }
    Write-Host 'Creando el entorno virtual...'
    $options = @($base | Select-Object -Skip 1)
    & $base[0] @options -m venv --clear $venv
    if ($LASTEXITCODE -ne 0) { throw "No se pudo crear el entorno virtual en $venv." }
}

# 2. Dependencias de Python: solo se instalan si falta alguna.
$check = "from importlib.util import find_spec as f; import sys; sys.exit(any(f(m) is None for m in ['qiskit','qiskit_aer','qiskit_ibm_runtime','numpy','pandas','openpyxl','halo','alive_progress','fastapi','uvicorn']))"
if (-not (Test-Program $python '-c', $check)) {
    Write-Host 'Instalando las dependencias de Python (la primera vez tarda varios minutos)...'
    & $python -m pip install -r (Join-Path $root 'requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw "Fallo la instalacion de las dependencias de Python. Revisa el error de arriba." }
}

# 3. Frontend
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
