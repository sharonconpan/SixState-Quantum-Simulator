# Aplicación web del simulador Six-State QKD

Interfaz React + Vite sobre el simulador original de `six_state/`, con una API FastAPI.
La capa web no cambia la lógica del protocolo; las correcciones al código original están en `CAMBIOS.md`.
La interfaz solo muestra lo que envía la API: configurar, seguir el protocolo qubit a qubit y comparar QBER y densidad estimada.

## Requisitos

- Python 3.14 (probado con 3.14.5)
- Node.js 20.19 o superior (probado con 24.15) y npm

## Instalación desde cero (PowerShell, en la raíz del proyecto)

Si `six_state\.venv` ya existe, sáltate la primera orden.

```powershell
python -m venv six_state\.venv
```

```powershell
six_state\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

```powershell
npm install --prefix frontend
```

## Ejecutar

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

Abre <http://localhost:5173>. `Ctrl+C` detiene la aplicación.

En VS Code: `Ctrl+Shift+B` (tarea **Iniciar aplicacion**).

Por separado, en dos terminales:

```powershell
six_state\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --port 8000
```

```powershell
npm run dev --prefix frontend
```

La consola original sigue funcionando como antes:

```powershell
cd six_state; .venv\Scripts\python.exe __main__.py
```

## Cómo funciona

| Parte | Función |
|---|---|
| `backend/main.py` | API: lista de backends, iniciar, eventos en vivo (SSE), cancelar, descargar Excel |
| `backend/worker.py` | Proceso aparte por ejecución. Llama a `SixState.run_simulation` y envuelve los métodos originales solo para observarlos |
| `backend/runtime/` | Copias de `data.xlsx` y `final_data.xlsx` donde escribe la web; los originales no se tocan |
| `frontend/src/` | Componentes React: formulario, línea de tiempo, resultados, gráfico y tablas |

`GET /api/health` indica qué intérprete usa la API y si es el de `.venv`.

## Límites que conviene conocer (son del algoritmo original)

- La «Shared Key» del código es la muestra que se publica para buscar errores; la clave secreta es la otra mitad.
- Cualquier diferencia en la muestra aborta, aunque la cause solo el ruido del backend.
- Superar la muestra no garantiza seguridad: Eve puede haber interceptado sin ser detectada.
- La clave numérica se reutiliza cíclicamente sobre el mensaje, así que no es un *one-time pad* real.
- Con mensajes muy cortos la muestra puede quedar vacía; el código lo indica y no registra la ejecución.
- El tiempo por qubit crece con el tamaño del backend: unos 0,03 s en 5 qubits y más de 1 s en 120 o más.
