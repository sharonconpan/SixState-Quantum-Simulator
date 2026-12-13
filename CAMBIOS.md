# Cambios sobre el código original (Etapa 1)

El código original es el de Fiorini y Schiavini Yadzhak (último commit suyo: `e5fd5cc`).
Para ver todo lo que se añadió o cambió: `git log e5fd5cc..HEAD` y `git diff e5fd5cc HEAD`.

## Instalar y ejecutar (PowerShell, en la raíz)

```powershell
python -m venv six_state\.venv
```

```powershell
six_state\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

```powershell
six_state\.venv\Scripts\python.exe six_state\__main__.py
```

```powershell
six_state\.venv\Scripts\python.exe -m pytest tests
```

Probado con Python 3.14.5 en Windows. Las pruebas tardan unos 4 minutos.

## Qué se corrigió

| Problema | Corrección |
|---|---|
| Con la salida redirigida (cp1252), los emojis abortaban la simulación antes de guardar | La consola usa UTF-8 (`__main__.py`) |
| Los Excel solo se encontraban ejecutando desde `six_state/` | Ruta fija en `execution/storage.py`; se puede cambiar con `SIXSTATE_DATA_DIR` |
| `final_data.xlsx` inexistente hacía fallar el guardado | Se crea |
| `data.xlsx` añadía una columna `Unnamed: 0` | Se guarda sin índice (la columna antigua permanece en el historial) |
| Muestra vacía: `division by zero` | Mensaje explicativo; sigue sin registrarse la ejecución |
| Entradas no válidas en consola | Se vuelven a pedir |
| Sin lista de dependencias ni `__init__.py` | `requirements.txt`, `requirements-dev.txt`, `__init__.py` |

No se cambiaron las operaciones cuánticas, el protocolo, el QBER ni la estimación de `p`.
Los diccionarios globales `DATA` se revisaron y se dejaron igual: cada ejecución
sobrescribe sus valores antes de guardar, y la capa web depende de ellos.

## Diferencias con el artículo (NO corregidas, pendientes de decisión)

Artículo: Fiorini et al., Future Internet 17(11), 500, https://doi.org/10.3390/fi17110500
(consultado en la página HTML; las ecuaciones se ven con fallos y conviene cotejarlas en el PDF).

1. **Estimador.** El artículo (ec. 7) usa `p = 3(QBER - e)/(1 - e - 2e²)`. El código divide por
   `0.33 - 0.66e² - 0.33e`: redondea 1/3 a 0.33 y da valores un 1 % mayores.
2. **Ruido del canal.** El artículo usa un `e_ch` propio de cada backend. `__main__.py` fija `e_ch = 0`.
3. **Criterio de aborto.** El artículo compara el QBER con un umbral. El código aborta ante un solo error.
4. **Eve.** El circuito que ejecuta Bob conserva la medición de Eve, que se vuelve a sortear. El valor que
   Eve registra no siempre es el que reenvía. Por análisis del código, el QBER esperado no cambia.
5. **Mensaje y OTP.** El cifrado XOR no aparece en el artículo, y la clave se reutiliza cíclicamente.

Coinciden: la muestra es la mitad de la clave filtrada y la base Y (`(Y+Z)/√2`) equivale a H seguida de S.

## Limitaciones pendientes

- `p` estimado puede superar 1 con claves cortas.
- En el Excel las listas se guardan como texto (`np.int32(1)`), con un máximo de 32767 caracteres por celda.
- `final_data.xlsx` se reescribe entero en cada ejecución; si está abierto en Excel, el guardado falla.
- Se conservan los `_init_.py`, `.pyc` y `Zone.Identifier` versionados del repositorio original.
- `six_state/requirements.txt` está incompleto (faltan, por ejemplo, pandas y halo). Usar el de la raíz.
- La interfaz web (Etapa 2) no tiene pruebas automáticas; se comprobó a mano en el navegador (ver `LEEME.md`).
