"""
Pruebas del simulador en Python:
  1. Las 4 partes reproducen la hoja resuelta a mano, fila por fila.
  2. El alpha crítico simulado coincide con 2 cos(d pi / (2d+1)).
  3. El análisis congelado es optimista frente al retardo endógeno.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))

from controlador import ControladorProporcional  # noqa: E402
from estabilidad import EvaluadorEstabilidad, alpha_critico_teorico  # noqa: E402
from lazo import Lazo  # noqa: E402
from planta import Planta  # noqa: E402
from sensores import SensorPerfecto, SensorRetardoEndogeno, SensorRetardoFijo  # noqa: E402


def y_siguientes(sensor, alpha, pasos, r=10.0):
    return Lazo(Planta(0.0), sensor, ControladorProporcional(alpha, r)).simular(pasos).y_sig


# --- 1. La hoja de ejercicios -------------------------------------------------

def test_parte1():
    assert y_siguientes(SensorPerfecto(), 0.5, 5) == pytest.approx([5, 7.5, 8.75, 9.375, 9.6875])


def test_parte2():
    assert y_siguientes(SensorPerfecto(), 1.5, 5) == pytest.approx([15, 7.5, 11.25, 9.375, 10.3125])
    assert y_siguientes(SensorPerfecto(), 2.5, 5) == pytest.approx([25, -12.5, 43.75, -40.625, 85.9375])


def test_parte3():
    assert y_siguientes(SensorRetardoFijo(1), 0.5, 8) == pytest.approx(
        [5, 10, 12.5, 12.5, 11.25, 10, 9.375, 9.375])
    assert y_siguientes(SensorRetardoFijo(1), 1.5, 5) == pytest.approx([15, 30, 22.5, -7.5, -26.25])


def test_parte4():
    h = Lazo(Planta(0.0), SensorRetardoEndogeno(4.0, 1), ControladorProporcional(1.5, 10.0)).simular(5)
    assert h.y_sig == pytest.approx([15, 30, 22.5, -7.5, -26.25])
    assert h.d == [0, 1, 1, 1, 1]   # la primera acción grande enciende el retardo


# --- 2. Teoría vs simulación --------------------------------------------------

@pytest.mark.parametrize("d", [0, 1, 2, 3, 4])
def test_alpha_critico(d):
    sensor = SensorPerfecto() if d == 0 else SensorRetardoFijo(d)
    medido = EvaluadorEstabilidad(pasos=3000).alpha_critico(sensor)
    assert medido == pytest.approx(alpha_critico_teorico(d), abs=1e-6)


def test_valor_e4():
    assert alpha_critico_teorico(4) == pytest.approx(0.347296, abs=1e-6)


# --- 3. El resultado central --------------------------------------------------

def test_analisis_congelado_es_optimista():
    ev = EvaluadorEstabilidad(pasos=3000)
    assert ev.es_estable(SensorPerfecto(), 1.5)                       # congelado: estable
    assert not ev.es_estable(SensorRetardoEndogeno(4.0, 1), 1.5)      # real: inestable


def test_perturbacion_pequena_no_congestiona():
    ev = EvaluadorEstabilidad(pasos=3000, referencia=2.0)
    assert ev.es_estable(SensorRetardoEndogeno(4.0, 1), 1.5)
