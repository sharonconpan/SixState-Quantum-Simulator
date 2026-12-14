# Six-State Quantum Simulator

Simulador en Python y Qiskit del protocolo de distribución cuántica de claves (QKD) **Six-State** bajo un ataque de **intercepción y reenvío parcial**, con consola, API web e interfaz web.

## Contenido

- [Descripción del proyecto](#descripción-del-proyecto)
- [Créditos y atribución](#créditos-y-atribución)
- [Funcionalidades originales](#funcionalidades-originales)
- [Nuestras contribuciones](#nuestras-contribuciones)
- [Tecnologías](#tecnologías)
- [Requisitos previos](#requisitos-previos)
- [Instalación y configuración](#instalación-y-configuración)
- [Ejecución](#ejecución)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Uso de la aplicación](#uso-de-la-aplicación)
- [Pruebas](#pruebas)
- [Limitaciones y consideraciones](#limitaciones-y-consideraciones)
- [Licencia y referencias](#licencia-y-referencias)

## Descripción del proyecto

En QKD, dos partes (Alice y Bob) generan una clave compartida enviando qubits; si un tercero (Eve) los mide, introduce errores que se pueden detectar. El protocolo Six-State extiende BB84 usando tres bases (X, Y, Z) en lugar de dos.

El simulador permite estudiar cómo varían la **tasa de error cuántico (QBER)** y la detección de Eve según la fracción de qubits que intercepta (la *densidad de intercepción*), usando backends simulados de IBM con ruido. Su propósito es académico y de investigación: no establece comunicaciones seguras reales.

## Créditos y atribución

Este trabajo parte del proyecto **[SixState-QuantumSimulator](https://github.com/francesco-fiorini/SixState-QuantumSimulator)** de **Francesco Fiorini**, publicado bajo [licencia MIT](LICENSE) (Copyright © 2025 Francesco Fiorini).

- El código original del simulador (carpeta `six_state/`) no es obra de nuestro equipo. Sus cabeceras acreditan a **Francesco Fiorini y Rostyslav Schiavini Yadzhak**, con inspiración en [quantum-solver](https://github.com/jdanielescanez/quantum-solver) de **Daniel Escanez-Exposito**.
- El último commit original del que partimos es `e5fd5cc`. Sobre él desarrollamos las mejoras y funcionalidades descritas en [Nuestras contribuciones](#nuestras-contribuciones).

Para ver exactamente lo añadido o modificado:

```powershell
git log e5fd5cc..HEAD
git diff e5fd5cc HEAD
```

## Funcionalidades originales

Heredadas del proyecto de partida:

- Protocolo Six-State: preparación de qubits por Alice, medición por Bob y filtrado de la clave según las bases coincidentes.
- Ataque de intercepción y reenvío parcial de Eve, con densidades de 0 a 1 en pasos de 0,1.
- Ejecución sobre los backends simulados (*fake backends*) de Qiskit IBM Runtime.
- Cálculo del QBER sobre la muestra publicada y sobre la clave filtrada completa.
- Estimación de la densidad de intercepción a partir del QBER.
- Cifrado XOR del mensaje con la clave resultante.
- Registro de resultados y tiempos de ejecución, con exportación a Excel.
- Programa de consola.

## Nuestras contribuciones

### Estabilización y manejo de errores

| Problema | Mejora |
|---|---|
| Con la salida redirigida en Windows, los emojis interrumpían la ejecución | La consola usa UTF-8 |
| Los archivos Excel solo se encontraban al ejecutar desde `six_state/` | Rutas resueltas en `execution/storage.py`, configurables con `SIXSTATE_DATA_DIR` |
| El guardado fallaba si no existía `final_data.xlsx` | El archivo se crea |
| `data.xlsx` generaba una columna `Unnamed: 0` | Se guarda sin índice |
| Una muestra vacía producía una división por cero | Mensaje explicativo (la ejecución no se registra) |
| Entradas no válidas en consola | Se vuelven a solicitar |

No modificamos las operaciones cuánticas, el protocolo, el cálculo del QBER ni el estimador.

### API web (FastAPI)

- Lista de backends disponibles con su número de qubits.
- Ejecución de simulaciones con longitud, repeticiones, backend y densidades configurables.
- Seguimiento **paso a paso** en tiempo real mediante *Server-Sent Events*: bits y bases de Alice, medición de cada qubit por Eve y Bob, filtrado, evaluación, clave y mensaje cifrado.
- Cancelación de la simulación en curso.
- Veredicto por ejecución (`delivered`, `aborted`, `corrupted` o `error`).
- Descarga del Excel acumulado.
- Validación de entradas y una sola simulación activa a la vez.
- Cada simulación corre en un proceso aparte que observa el simulador original sin modificar sus cálculos, y escribe en copias dentro de `backend/runtime/`.

### Interfaz web (React + Vite)

- Formulario de configuración: longitud del mensaje, repeticiones, backend y densidades.
- Visualización del protocolo **paso a paso** y tabla qubit a qubit (bits y bases de Alice, Eve y Bob).
- Claves filtrada y final, mensaje original, cifrado y descifrado.
- QBER de la muestra y de toda la clave, densidad estimada y tiempo.
- Gráfico del QBER según la densidad de intercepción y tabla de resultados.
- Cancelación de la ejecución y descarga del Excel acumulado.

La interfaz no calcula nada del protocolo: muestra los eventos que envía la API. El código está en JavaScript (JSX).

### Infraestructura

- Archivos de dependencias, `__init__.py` en los paquetes y `.gitignore`.
- Script `start.ps1` y tarea de VS Code para arrancar los servicios.
- Pruebas automatizadas con pytest.

El detalle está en [CAMBIOS.md](CAMBIOS.md) y [LEEME.md](LEEME.md).

## Tecnologías

| Área | Tecnología |
|---|---|
| Simulación | Python, Qiskit 2.6.3, Qiskit Aer 0.18.4, Qiskit IBM Runtime 0.52.1 |
| Datos | NumPy, pandas, openpyxl |
| Consola | halo, alive-progress |
| API | FastAPI 0.168.0, Uvicorn 0.56.0, Pydantic |
| Frontend | JavaScript (JSX), CSS, React 19, React DOM, Vite 8, `@vitejs/plugin-react` |
| Pruebas | pytest |

## Requisitos previos

- **Windows** con PowerShell (las instrucciones y `start.ps1` son para Windows).
- **Python 3.12 o superior** (probado con 3.12.0 y 3.14.5; en 3.13 solo se comprobó que las dependencias se resuelven). Con 3.11 o anterior la instalación falla. Verifique con `python --version`.
- **Git**.
- **Node.js** `^20.19.0` o `>=22.12.0` (requisito de Vite; probado con 24.15.0) y **npm**. Solo se necesitan para la interfaz web.
- Conexión a internet para instalar dependencias.

## Instalación y configuración

**1. Clonar el repositorio**

```powershell
git clone https://github.com/sharonconpan/SixState-Quantum-Simulator.git
cd SixState-Quantum-Simulator
```

**2. Instalar todo y arrancar**

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

Es el único comando necesario. La primera vez:

1. crea el entorno virtual en `six_state\.venv`;
2. instala las dependencias de Python desde `requirements.txt`;
3. instala las dependencias del frontend con `npm`;
4. inicia la API y la interfaz.

Tarda varios minutos. Cuando aparezca `Abre http://localhost:5173`, abra <http://localhost:5173>. En las siguientes ejecuciones solo se instala lo que falte.

`requirements.txt` es el único archivo de dependencias de Python (simulador, API y pruebas).

### Instalación manual (opcional)

```powershell
python -m venv six_state\.venv
six_state\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm install --prefix frontend
```

Si PowerShell bloquea la activación, ejecute antes:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

## Ejecución

`start.ps1` es la forma recomendada. Para ejecutar cada parte por separado, hágalo desde la **raíz del repositorio**, después de la primera instalación y con el entorno activado (`six_state\.venv\Scripts\Activate.ps1`).

### Consola

```powershell
python six_state\__main__.py
```

Solicita la longitud del mensaje, el número de simulaciones y el índice del backend. Recorre las 11 densidades, repitiendo cada una el número de veces indicado. Puede tardar varios segundos en mostrar la lista de backends.

### Backend (API)

```powershell
python -m uvicorn main:app --app-dir backend --port 8000
```

- Documentación interactiva: <http://localhost:8000/docs>
- Estado: <http://localhost:8000/api/health>

### Frontend

Con el backend ya iniciado, en otra terminal:

```powershell
npm run dev --prefix frontend
```

Abra <http://localhost:5173>. Vite reenvía las rutas `/api` al puerto 8000.

### Ambos servicios con `start.ps1` (recomendado)

```powershell
powershell -ExecutionPolicy Bypass -File .\start.ps1
```

Instala lo que falte, inicia la API en el puerto 8000 y, cuando responde, la interfaz en <http://localhost:5173>. Espere el mensaje `Abre http://localhost:5173`; la primera vez puede tardar un minuto. `Ctrl+C` detiene ambos.

En VS Code, `Ctrl+Shift+B` ejecuta la tarea **Iniciar aplicacion**.

### Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `No matching distribution found` al instalar | Python es anterior a 3.12. Instale una versión compatible y vuelva a ejecutar `start.ps1` |
| «la ejecución de scripts está deshabilitada» (al activar el entorno o usar `npm`) | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` |
| La página muestra «La API no responde» | Compruebe que el backend siga en ejecución y revise los errores de su terminal |
| «El puerto 8000 esta ocupado» | Cierre la otra copia de la aplicación |
| La instalación falla con rutas muy largas | Clone en una carpeta corta, por ejemplo `C:\proyectos` |

## Estructura del proyecto

```text
SixState-Quantum-Simulator/
├── six_state/                      # Simulador (original, con correcciones)
│   ├── __main__.py                 # Programa de consola
│   ├── execution/
│   │   ├── six_state.py            # Lanza una simulación y guarda resultados
│   │   ├── six_state_algorithm.py  # Protocolo, QBER y estimador
│   │   ├── storage.py              # Rutas de los Excel (añadido)
│   │   └── classes/                # Participante, emisor (Alice) y receptor (Eve, Bob)
│   ├── data.xlsx                   # Última ejecución
│   └── final_data.xlsx             # Historial acumulado
├── backend/                        # API web (añadida)
│   ├── main.py                     # Endpoints FastAPI
│   └── worker.py                   # Proceso que ejecuta cada simulación
├── frontend/                       # Interfaz React + Vite (añadida)
│   ├── index.html
│   ├── vite.config.js              # Puerto 5173 y proxy hacia la API
│   ├── package.json
│   ├── package-lock.json
│   └── src/
│       ├── App.jsx                 # Página principal y tabla de resultados
│       ├── main.jsx                # Punto de entrada
│       ├── useSimulation.js        # Comunicación con la API
│       ├── styles.css
│       └── components/
│           ├── ConfigForm.jsx      # Formulario
│           ├── RunDetail.jsx       # Paso a paso y métricas
│           └── QberChart.jsx       # Gráfico del QBER
├── tests/                          # Pruebas con pytest (añadidas)
├── .vscode/tasks.json              # Tareas de arranque
├── requirements.txt                # Todas las dependencias de Python
├── start.ps1                       # Instala lo que falte y arranca todo
├── CAMBIOS.md                      # Cambios sobre el original
├── LEEME.md                        # Notas de la aplicación web
├── LICENSE
└── README.md
```

`backend/runtime/` se crea al ejecutar la primera simulación desde la API.

## Uso de la aplicación

### Desde la interfaz web

1. Inicie la aplicación con `start.ps1` y abra <http://localhost:5173>. La lista de backends tarda en cargar; si la API aún no responde, la página reintenta sola.
2. Configure la longitud (por defecto 48), las repeticiones (1), el backend (Manila) y las densidades (0, 0,5 y 1).
3. Pulse **Ejecutar**. Puede detener la ejecución con **Cancelar**.
4. Siga el proceso del protocolo. En la tabla de qubits, el fondo azul marca bases coincidentes y el rojo un bit distinto; `·` indica que Eve no interceptó.
5. Compare las ejecuciones en el gráfico y la tabla (**Ver** muestra el detalle) y descargue el Excel.

En el gráfico, la línea discontinua es la referencia teórica sin ruido (p/3).

### Parámetros

| Parámetro | Significado | Límites en la API |
|---|---|---|
| `message_length` | Qubits enviados y caracteres del mensaje aleatorio | 2 a 512 |
| `simulations` | Repeticiones por densidad | 1 a 50 |
| `backend` | Identificador del backend, por ejemplo `fake_manila` | Ver `GET /api/backends` |
| `densities` | Fracciones interceptadas por Eve (opcional; por defecto 0 a 1 en pasos de 0,1) | 0 a 1 |

### Ejecutar mediante la API (alternativa)

Con el backend iniciado, en otra terminal:

```powershell
$body = '{"message_length":24,"simulations":1,"backend":"fake_manila","densities":[0,1]}'
$job = Invoke-RestMethod http://127.0.0.1:8000/api/simulations -Method Post -Body $body -ContentType 'application/json'

# Eventos paso a paso (la orden termina cuando acaba la simulación)
(Invoke-WebRequest "http://127.0.0.1:8000/api/simulations/$($job.id)/events" -UseBasicParsing).Content

# Excel acumulado
Invoke-WebRequest http://127.0.0.1:8000/api/excel -OutFile final_data.xlsx
```

| Método y ruta | Función |
|---|---|
| `GET /api/health` | Intérprete de Python en uso |
| `GET /api/backends` | Backends y densidades por defecto |
| `POST /api/simulations` | Inicia una simulación |
| `GET /api/simulations/{id}/events` | Eventos en vivo |
| `DELETE /api/simulations/{id}` | Cancela |
| `GET /api/excel` | Descarga el Excel acumulado |

### Interpretar los resultados

| Campo del evento | Significado |
|---|---|
| `sample_ber` | QBER en la muestra publicada (la mitad de la clave filtrada) |
| `full_ber` | QBER en toda la clave filtrada (dato de simulación) |
| `estimated_density` | Densidad de intercepción estimada a partir de `sample_ber` |
| `passed` | `true` si la muestra no tiene ninguna diferencia |
| `outcome` | `delivered`: mensaje recuperado; `aborted`: se detectaron diferencias; `corrupted`: el mensaje descifrado no coincide; `error`: la ejecución falló |

Sin Eve y sin ruido, el QBER es 0. Con intercepción total y sin ruido, ronda 1/3. En los backends con ruido puede haber errores aun sin Eve.

En el Excel, la columna `Result` indica `Secure`, `Message not sent` o `Different messages`.

**Dónde se guardan:** la consola escribe en `six_state/data.xlsx` y `six_state/final_data.xlsx` (archivos versionados, por lo que Git los marcará como modificados). La API escribe en `backend/runtime/`.

## Pruebas

Desde la raíz, después de la primera instalación:

```powershell
six_state\.venv\Scripts\python.exe -m pytest tests
```

Son 6 pruebas y tardan unos 5 minutos. Escriben en una carpeta temporal. Validan:

- el filtrado de la clave y que el XOR sea reversible;
- que sin Eve y sin ruido no haya errores;
- que con intercepción total el QBER quede cerca de 1/3;
- que un backend con ruido registre su fila en el historial;
- que la fórmula del estimador no haya cambiado;
- que una muestra vacía produzca un mensaje claro.

No hay pruebas automatizadas de la API ni del frontend.

## Limitaciones y consideraciones

**De la aplicación**

- Recargar la página borra los resultados mostrados; el Excel se conserva.
- La API no tiene autenticación; está pensada para uso local.
- Solo admite una simulación a la vez y conserva en memoria únicamente la actual.

**Del algoritmo original**

- La «Shared Key» del código es la muestra publicada para buscar errores; la clave secreta es el resto.
- Cualquier diferencia en la muestra aborta, aunque la cause solo el ruido.
- Superar la muestra no garantiza que Eve no haya interceptado.
- La clave se reutiliza cíclicamente sobre el mensaje, así que no es un *one-time pad* real.
- El ruido del canal en el estimador está fijado en `e_ch = 0`.
- El estimador usa 0,33 en lugar de 1/3, y con claves cortas puede dar valores mayores que 1.
- Con mensajes muy cortos la muestra puede quedar vacía; la ejecución no se registra.

Las diferencias entre el código y el artículo de referencia están descritas en [CAMBIOS.md](CAMBIOS.md) y no se han corregido.

## Licencia y referencias

El proyecto se distribuye bajo la **licencia MIT** del repositorio original, Copyright © 2025 Francesco Fiorini. El aviso de copyright y el texto de la licencia en [LICENSE](LICENSE) deben conservarse en las copias.

**Artículo de referencia** del proyecto original: <https://doi.org/10.3390/fi17110500>

```bibtex
@article{fiorini2025_sixstate_eve_detection,
  title   = {Eavesdropper Detection in Six-State Protocol Against Partial Intercept--Resend Attack},
  author  = {Fiorini, Francesco and Garroppo, Rosario Giuseppe and Pagano, Michele and Schiavini Yadzhak, Rostyslav},
  journal = {Future Internet},
  volume  = {17},
  number  = {11},
  pages   = {500},
  year    = {2025},
  doi     = {10.3390/fi17110500}
}
```
