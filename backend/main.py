"""API del simulador Six-State."""

import asyncio
import json
import os
import subprocess
import sys
import threading
import uuid
import warnings
from collections import deque
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

BACKEND_DIR = Path(__file__).resolve().parent
EXPECTED_VENV = BACKEND_DIR.parent / "six_state" / ".venv"
# Las mismas densidades que recorre __main__.py
DENSITIES = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]

app = FastAPI(title="Six-State QKD")
jobs: dict[str, "Job"] = {}
jobs_lock = threading.Lock()


@lru_cache(maxsize=1)
def backend_catalog():
    """Lista obtenida de Qiskit, igual que en __main__.py."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from qiskit_ibm_runtime.fake_provider import FakeProviderForBackendV2

        backends = FakeProviderForBackendV2().backends()
    catalog = []
    for backend in backends:
        name = str(backend.backend_name)
        catalog.append({
            "id": name,
            "label": name.removeprefix("fake_").replace("_", " ").title(),
            "qubits": backend.num_qubits,
        })
    return catalog


class SimulationRequest(BaseModel):
    message_length: int = Field(ge=2, le=512)
    simulations: int = Field(ge=1, le=50)
    backend: str
    densities: list[float] = Field(default_factory=lambda: list(DENSITIES), min_length=1)


class Job:
    def __init__(self, config):
        self.id = uuid.uuid4().hex
        self.events: list[str] = []
        self.done = False
        self.cancelled = False
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
        # sys.executable garantiza el mismo intérprete (.venv) que la API.
        self.process = subprocess.Popen(
            [sys.executable, str(BACKEND_DIR / "worker.py"), json.dumps(config)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            encoding="utf-8", errors="replace", env=env,
        )
        self.stderr = deque(maxlen=20)
        self.errors_thread = threading.Thread(target=self.stderr.extend, args=(self.process.stderr,), daemon=True)
        self.errors_thread.start()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        finished = False
        for line in self.process.stdout:
            if line.startswith("{"):
                self.events.append(line.strip())
                finished = finished or '"type": "job_end"' in line
        code = self.process.wait()
        if not finished:
            self.errors_thread.join(timeout=2)
            status = "cancelled" if self.cancelled else "failed"
            error = None if self.cancelled else (
                "".join(self.stderr)[-1500:] or f"El proceso terminó con código {code}")
            self.events.append(json.dumps({"type": "job_end", "status": status, "error": error}))
        self.done = True

    def cancel(self):
        if self.process.poll() is None:
            self.cancelled = True
            self.process.kill()


@app.get("/api/health")
def health():
    return {
        "python": sys.executable,
        "using_project_venv": Path(sys.prefix).resolve() == EXPECTED_VENV.resolve(),
    }


@app.get("/api/backends")
def backends():
    return {"backends": backend_catalog(), "densities": DENSITIES}


@app.post("/api/simulations")
def start(request: SimulationRequest):
    if request.backend not in {b["id"] for b in backend_catalog()}:
        raise HTTPException(422, "Backend desconocido")
    if any(not 0 <= d <= 1 for d in request.densities):
        raise HTTPException(422, "Las densidades deben estar entre 0 y 1")
    with jobs_lock:
        if any(not job.done for job in jobs.values()):
            raise HTTPException(409, "Ya hay una simulación en curso. Cancélala o espera a que termine.")
        jobs.clear()  # solo se conserva la ejecución actual en memoria
        config = request.model_dump()
        config["densities"] = sorted(set(config["densities"]))
        job = Job(config)
        jobs[job.id] = job
    return {"id": job.id, "config": config}


def find(job_id):
    if job_id not in jobs:
        raise HTTPException(404, "La simulación ya no existe (¿se reinició el servidor?)")
    return jobs[job_id]


@app.get("/api/simulations/{job_id}/events")
async def events(job_id: str, request: Request):
    """Server-Sent Events; admite reconexión mediante Last-Event-ID."""
    job = find(job_id)
    last = request.headers.get("last-event-id", "")
    index = int(last) + 1 if last.isdigit() else 0

    async def stream():
        nonlocal index
        idle = 0
        while not await request.is_disconnected():
            done = job.done  # leer antes de vaciar la cola
            while index < len(job.events):
                yield f"id: {index}\ndata: {job.events[index]}\n\n"
                index += 1
                idle = 0
            if done:
                break
            await asyncio.sleep(0.1)
            idle += 1
            if idle >= 100:
                yield ": ping\n\n"
                idle = 0

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})


@app.delete("/api/simulations/{job_id}")
def cancel(job_id: str):
    find(job_id).cancel()
    return {"cancelled": True}


@app.get("/api/excel")
def excel():
    """Excel acumulado por el simulador original (copia de trabajo)."""
    path = BACKEND_DIR / "runtime" / "final_data.xlsx"
    if not path.exists():
        raise HTTPException(404, "Todavía no hay resultados guardados")
    return FileResponse(path, filename="final_data.xlsx")


@app.on_event("shutdown")
def stop_jobs():
    for job in jobs.values():
        job.cancel()


# Precarga la lista (tarda varios segundos) sin bloquear el arranque.
threading.Thread(target=backend_catalog, daemon=True).start()
