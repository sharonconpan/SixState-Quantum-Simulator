"""Pruebas básicas. Escriben solo en una carpeta temporal."""

import shutil

import numpy as np
import pandas as pd
import pytest
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime.fake_provider import FakeManilaV2

from conftest import SIMULATOR_DIR
from execution.classes.sender import Sender
from execution.six_state import SixState
from execution.six_state_algorithm import SixStateAlgorithm


class IdealBackend(AerSimulator):
    """Simulador sin ruido con el atributo backend_name que usa SixState."""

    backend_name = "ideal_aer"


@pytest.fixture(autouse=True)
def isolated_data(tmp_path, monkeypatch):
    for name in ("data.xlsx", "final_data.xlsx"):
        shutil.copy(SIMULATOR_DIR / name, tmp_path / name)
    monkeypatch.setenv("SIXSTATE_DATA_DIR", str(tmp_path))
    np.random.seed(1234)  # bits, bases e intercepción; la medición cuántica sigue siendo aleatoria
    return tmp_path


def history(folder):
    return pd.read_excel(folder / "final_data.xlsx")


def test_sifting_and_otp():
    alice = Sender("Alice", 4)
    alice.set_values([1, 0, 1, 1])
    alice.set_axes([0, 1, 2, 1])
    alice.remove_garbage([0, 2, 2, 1])
    assert alice.key == [1, 1, 1]
    alice.generate_otp(6)
    assert alice.xor_otp_message(alice.xor_otp_message("hola")) == "hola"


def test_without_eve_on_ideal_backend_is_error_free(isolated_data):
    before = len(history(isolated_data))
    SixState("", 120, 0, IdealBackend()).run_simulation(density=0)
    rows = history(isolated_data)
    assert len(rows) == before + 1
    last = rows.iloc[-1]
    assert last["Result"] == "Secure"
    assert last["Shared BER"] == 0
    assert last["Full key BER"] == 0


def test_full_interception_gives_qber_near_one_third(isolated_data):
    SixState("", 600, 0, IdealBackend()).run_simulation(density=1)
    last = history(isolated_data).iloc[-1]
    assert last["Result"] == "Message not sent"
    assert 0.2 < last["Full key BER"] < 0.47


def test_noisy_fake_backend_records_a_row(isolated_data):
    before = len(history(isolated_data))
    SixState("", 48, 0, FakeManilaV2()).run_simulation(density=0.5)
    rows = history(isolated_data)
    assert len(rows) == before + 1
    assert rows.iloc[-1]["Backend"] == "fake_manila"


def test_estimator_formula_is_unchanged(capsys):
    SixStateAlgorithm().run("x" * 300, AerSimulator(), 300, 1, 6, True, 0)
    out = capsys.readouterr().out
    sample_p = float(out.split("Sample p: ")[1].split()[0])
    from execution.six_state_algorithm import DATA
    assert sample_p == pytest.approx(float(DATA["Shared BER"]) / 0.33)


def test_empty_sample_is_reported_clearly():
    with pytest.raises(ValueError, match="Muestra vacia"):
        SixStateAlgorithm().run("", AerSimulator(), 0, 0, 6, True, 0)
