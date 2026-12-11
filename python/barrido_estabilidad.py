"""
Barridos de estabilidad: lo que la hoja muestra con 5 filas, aquí en grande.

1. alpha crítico contra retardo fijo d: simulación (bisección) vs teoría.
2. Mapa de estabilidad en alpha para: sin retardo, d = 1 fijo y retardo endógeno.
   Muestra cuánto se equivoca el análisis congelado.

    python barrido_estabilidad.py
"""

import numpy as np

from estabilidad import EvaluadorEstabilidad, alpha_critico_teorico
from graficas import Graficador
from sensores import SensorPerfecto, SensorRetardoEndogeno, SensorRetardoFijo


def main():
    ev = EvaluadorEstabilidad(pasos=3000)
    g = Graficador()

    print("1. alpha critico contra retardo fijo")
    print(f"{'d':>3} | {'teoria':>10} | {'simulacion':>10} | {'diferencia':>10}")
    ds = list(range(0, 7))
    teoria, medido = [], []
    for d in ds:
        sensor = SensorPerfecto() if d == 0 else SensorRetardoFijo(d)
        t = alpha_critico_teorico(d)
        m = ev.alpha_critico(sensor)
        teoria.append(t); medido.append(m)
        print(f"{d:>3} | {t:>10.6f} | {m:>10.6f} | {m - t:>10.2e}")
    g.limite_vs_retardo(ds, teoria, medido, "limite_vs_retardo.png")

    print("\n2. Mapa de estabilidad en alpha")
    alphas = [float(a) for a in np.round(np.arange(0.05, 2.5, 0.05), 3)]
    sensores = [
        ("sin retardo (analisis congelado)", SensorPerfecto()),
        ("retardo fijo d = 1", SensorRetardoFijo(1)),
        ("endogeno: |u| > 4 => d = 1", SensorRetardoEndogeno(4.0, 1)),
        ("endogeno: |u| > 4 => d = 2", SensorRetardoEndogeno(4.0, 2)),
    ]
    filas = []
    for nombre, s in sensores:
        estable = ev.mapa(s, alphas)
        filas.append((nombre, estable))
        ultimo = max((a for a, ok in zip(alphas, estable) if ok), default=None)
        print(f"  {nombre:<34} mayor alpha estable en la rejilla: {ultimo}")
    # Mismo sensor endógeno, pero con una perturbación pequeña (r = 2):
    # las acciones nunca superan el umbral, la red no se congestiona y el
    # límite vuelve a ser el del análisis congelado. La estabilidad depende
    # del tamaño de la perturbación: eso es no lineal.
    ev_pequena = EvaluadorEstabilidad(pasos=3000, referencia=2.0)
    estable = ev_pequena.mapa(SensorRetardoEndogeno(4.0, 1), alphas)
    nombre = "endogeno d = 1, perturbacion pequena (r = 2)"
    filas.append((nombre, estable))
    ultimo = max((a for a, ok in zip(alphas, estable) if ok), default=None)
    print(f"  {nombre:<34} mayor alpha estable en la rejilla: {ultimo}")

    g.mapa_estabilidad(alphas, filas, "mapa_estabilidad.png")

    print(f"\nFiguras guardadas en {g.carpeta}/")


if __name__ == "__main__":
    main()
