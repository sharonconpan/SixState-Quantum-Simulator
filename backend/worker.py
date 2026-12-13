"""Ejecuta el simulador original en un proceso aparte y emite eventos JSON.

No se modifica ningún archivo de ``six_state``: los métodos originales se
envuelven para *observar* sus entradas y salidas. No se consume aleatoriedad ni
se cambia ningún cálculo. Cada línea escrita en la salida real es un evento.

Uso: python worker.py '{"message_length": 24, "simulations": 1,
                       "backend": "fake_manila", "densities": [0, 0.5, 1]}'
"""

import io
import json
import os
import re
import shutil
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIMULATOR_DIR = ROOT / "six_state"
RUNTIME_DIR = Path(__file__).resolve().parent / "runtime"

# Canal de eventos: la salida real. Todo lo que imprime el simulador se captura.
_channel = os.fdopen(os.dup(sys.stdout.fileno()), "w", encoding="utf-8")
_console = io.StringIO()
sys.stdout = _console


def emit(kind, **data):
    data["type"] = kind
    _channel.write(json.dumps(data, ensure_ascii=False, default=int) + "\n")
    _channel.flush()


def ints(values):
    return [int(v) for v in (values or [])]


class Observed(list):
    """Lista de circuitos que avisa cada vez que el receptor termina un qubit."""

    def __init__(self, items, on_done):
        super().__init__(items)
        self._on_done = on_done

    def __iter__(self):
        for index, item in enumerate(list.__iter__(self)):
            yield item
            # Aquí el bucle original ya procesó el qubit `index`.
            self._on_done(index)


def instrument(algorithm_module, Sender, Receiver, state):
    """Envuelve los métodos originales para publicar cada etapa."""

    def wrap(cls, name, wrapper):
        original = getattr(cls, name)
        setattr(cls, name, lambda self, *a, **k: wrapper(original, self, *a, **k))

    def run(original, self, message, backend, bits, density, *rest):
        state["message"] = message
        emit("message", run=state["run"], message=message)
        return original(self, message, backend, bits, density, *rest)

    def set_values(original, self, *a):
        original(self, *a)
        state["alice_values"] = ints(self.values)

    def set_axes(original, self, *a):
        original(self, *a)
        if self.name == "Alice":
            emit("alice", run=state["run"], bits=state["alice_values"], bases=ints(self.axes))
        else:
            emit("bases", run=state["run"], who=self.name.lower(), bases=ints(self.axes))

    def receive(who):
        def wrapper(original, self, message, density, backend):
            def done(index):
                emit("qubit", run=state["run"], who=who, i=index, value=int(self.values[index]))

            emit("stage", run=state["run"], stage=who)
            _, times = original(self, Observed(message, done), density, backend)
            return message, times

        return wrapper

    def remove_garbage(original, self, other_axes):
        original(self, other_axes)
        state["keys"][self.name] = ints(self.key)
        if len(state["keys"]) == 2:
            alice, bob = state["keys"]["Alice"], state["keys"]["Bob"]
            state["alice_key"], state["bob_key"] = alice, bob
            emit("sifting", run=state["run"], alice_key=alice, bob_key=bob)

    def check_key(original, self, shared_key):
        passed = original(self, shared_key)
        data = algorithm_module.DATA  # BER ya calculado por el código original
        sample = re.findall(r"Sample p: (\S+)", _console.getvalue())
        state["evaluation"] = {
            "passed": bool(passed),
            "sample_key_bob": ints(shared_key),
            "sample_key_alice": ints(self.key[: len(shared_key)]),
            "sample_differences": int(data["Shared differences"]),
            "sample_length": int(data["Shared key length"]),
            "sample_ber": float(data["Shared BER"]),
            "full_differences": int(data["Full key differences"]),
            "full_length": int(data["Full key length"]),
            "full_ber": float(data["Full key BER"]),
            "estimated_density": float(sample[-1]) if sample else None,
        }
        emit("evaluation", run=state["run"], **state["evaluation"])
        return passed

    def confirm_key(original, self, size):
        original(self, size)
        state["final"][self.name] = ints(self.key)

    def generate_otp(original, self, n_bits):
        original(self, n_bits)
        state["otp"][self.name] = ints(self.otp)
        if len(state["otp"]) == 2:
            emit(
                "otp",
                run=state["run"],
                alice_key=state["final"].get("Alice", []),
                bob_key=state["final"].get("Bob", []),
                alice_otp=state["otp"]["Alice"],
                bob_otp=state["otp"]["Bob"],
            )

    def xor(original, self, message):
        result = original(self, message)
        state["encoded" if self.name == "Alice" else "decoded"] = result
        if self.name == "Bob":
            emit("communication", run=state["run"], message=state["message"],
                 encoded=state["encoded"], decoded=result)
        return result

    wrap(algorithm_module.SixStateAlgorithm, "run", run)
    wrap(Sender, "set_values", set_values)
    wrap(Sender, "set_axes", set_axes)
    wrap(Receiver, "set_axes", set_axes)
    wrap(Receiver, "decode_quantum_message_Eve", receive("eve"))
    wrap(Receiver, "decode_quantum_messageBob", receive("bob"))
    wrap(Sender, "remove_garbage", remove_garbage)
    wrap(Receiver, "remove_garbage", remove_garbage)
    wrap(Sender, "check_key", check_key)
    wrap(Sender, "confirm_key", confirm_key)
    wrap(Receiver, "confirm_key", confirm_key)
    wrap(Sender, "generate_otp", generate_otp)
    wrap(Receiver, "generate_otp", generate_otp)
    wrap(Sender, "xor_otp_message", xor)
    wrap(Receiver, "xor_otp_message", xor)


def summarize(state, error):
    """Veredicto verificado con las claves y el mensaje, no con la etiqueta del código."""
    evaluation = state.get("evaluation")
    if error:
        outcome = "error"
    elif not evaluation["passed"]:
        outcome = "aborted"
    elif state.get("decoded") == state["message"]:
        outcome = "delivered"
    else:
        outcome = "corrupted"
    final = state["final"]
    return {
        "outcome": outcome,
        "error": error,
        "final_keys_match": (
            final["Alice"] == final["Bob"] if "Alice" in final and "Bob" in final else None
        ),
    }


def main():
    config = json.loads(sys.argv[1])

    # El simulador escribe data.xlsx y final_data.xlsx en la carpeta actual.
    # Se trabaja sobre copias para no tocar los archivos del repositorio.
    RUNTIME_DIR.mkdir(exist_ok=True)
    for name in ("data.xlsx", "final_data.xlsx"):
        if not (RUNTIME_DIR / name).exists():
            shutil.copy(SIMULATOR_DIR / name, RUNTIME_DIR / name)
    os.chdir(RUNTIME_DIR)
    os.environ["SIXSTATE_DATA_DIR"] = str(RUNTIME_DIR)  # que no escriba en six_state/
    sys.path.insert(0, str(SIMULATOR_DIR))
    warnings.filterwarnings("ignore")

    emit("loading")
    from qiskit_ibm_runtime.fake_provider import FakeProviderForBackendV2

    import execution.six_state_algorithm as algorithm_module
    from execution.classes.receiver import Receiver
    from execution.classes.sender import Sender
    from execution.six_state import SixState

    backends = {str(b.backend_name): b for b in FakeProviderForBackendV2().backends()}
    backend = backends[config["backend"]]

    state = {}
    instrument(algorithm_module, Sender, Receiver, state)

    # Igual que __main__.py: e_ch = 0 y N simulaciones por cada densidad.
    simulator = SixState("", config["message_length"], 0, backend)
    run_id = 0
    for density in config["densities"]:
        for simulation in range(config["simulations"]):
            state.clear()
            state.update(run=run_id, keys={}, final={}, otp={})
            _console.seek(0)
            _console.truncate()
            emit("run_start", run=run_id, density=density, simulation=simulation + 1)
            started = time.time()
            # run_simulation captura sus propias excepciones y solo las imprime.
            simulator.run_simulation(density=density)
            failure = re.search(r"Exception: (.*)", _console.getvalue())
            error = failure.group(1).strip() if failure else None
            if not error and "evaluation" not in state:
                error = "La simulación terminó sin llegar a la evaluación."
            emit("run_end", run=run_id, seconds=round(time.time() - started, 2),
                 **summarize(state, error))
            run_id += 1
    emit("job_end", status="completed")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # error fuera de run_simulation
        emit("job_end", status="failed", error=f"{type(exc).__name__}: {exc}")
        sys.exit(1)
