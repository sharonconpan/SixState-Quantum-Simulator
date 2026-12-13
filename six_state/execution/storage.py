# Mejora (no forma parte del código original): ubicación de los archivos Excel.

import os
from pathlib import Path

## Carpeta six_state/, donde vienen los Excel del repositorio
DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent

## Ruta de un archivo de datos. Se puede redirigir con SIXSTATE_DATA_DIR
def data_path(filename):
  return Path(os.environ.get('SIXSTATE_DATA_DIR') or DEFAULT_DATA_DIR) / filename
