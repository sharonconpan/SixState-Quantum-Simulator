import sys
from pathlib import Path

SIMULATOR_DIR = Path(__file__).resolve().parent.parent / "six_state"
sys.path.insert(0, str(SIMULATOR_DIR))
sys.dont_write_bytecode = True
