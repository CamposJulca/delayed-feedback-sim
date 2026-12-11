"""
Exporta casos de referencia a docs/casos.json.

La página web (docs/sim.js) reimplementa el simulador en JavaScript.
La prueba tests/paridad.test.mjs comprueba que el JS reproduce estos
números, así Python sigue siendo la referencia.

    python python/exportar_casos.py
"""

import json
from pathlib import Path

from controlador import ControladorProporcional
from estabilidad import EvaluadorEstabilidad, alpha_critico_teorico
from lazo import Lazo
from planta import Planta
from sensores import SensorPerfecto, SensorRetardoEndogeno, SensorRetardoFijo

SALIDA = Path(__file__).resolve().parent.parent / "docs" / "casos.json"


def sensor_desde(spec: dict):
    if spec["tipo"] == "perfecto":
        return SensorPerfecto()
    if spec["tipo"] == "fijo":
        return SensorRetardoFijo(spec["d"])
    return SensorRetardoEndogeno(spec["umbral"], spec["d"])


CASOS = [
    {"nombre": "parte1", "sensor": {"tipo": "perfecto"}, "alpha": 0.5, "r": 10, "pasos": 5},
    {"nombre": "parte2a", "sensor": {"tipo": "perfecto"}, "alpha": 1.5, "r": 10, "pasos": 5},
    {"nombre": "parte2b", "sensor": {"tipo": "perfecto"}, "alpha": 2.5, "r": 10, "pasos": 5},
    {"nombre": "parte3a", "sensor": {"tipo": "fijo", "d": 1}, "alpha": 0.5, "r": 10, "pasos": 8},
    {"nombre": "parte3b", "sensor": {"tipo": "fijo", "d": 1}, "alpha": 1.5, "r": 10, "pasos": 5},
    {"nombre": "parte4", "sensor": {"tipo": "endogeno", "umbral": 4, "d": 1}, "alpha": 1.5, "r": 10, "pasos": 5},
    {"nombre": "largo_fijo_d3", "sensor": {"tipo": "fijo", "d": 3}, "alpha": 0.4, "r": 10, "pasos": 60},
    {"nombre": "largo_endogeno_d2", "sensor": {"tipo": "endogeno", "umbral": 4, "d": 2}, "alpha": 0.55, "r": 10, "pasos": 60},
]


def main():
    salida = {"trayectorias": [], "alpha_critico": []}
    for c in CASOS:
        lazo = Lazo(Planta(0.0), sensor_desde(c["sensor"]), ControladorProporcional(c["alpha"], c["r"]))
        h = lazo.simular(c["pasos"])
        salida["trayectorias"].append({**c, "y": h.y, "y_m": h.y_m, "d": h.d, "u": h.u, "y_sig": h.y_sig})

    ev = EvaluadorEstabilidad(pasos=3000)
    for d in range(0, 5):
        sensor = SensorPerfecto() if d == 0 else SensorRetardoFijo(d)
        salida["alpha_critico"].append(
            {"d": d, "teoria": alpha_critico_teorico(d), "simulado": ev.alpha_critico(sensor)})

    SALIDA.write_text(json.dumps(salida, indent=1))
    print(f"Casos exportados a {SALIDA}")


if __name__ == "__main__":
    main()
