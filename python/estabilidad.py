"""
Estabilidad del lazo: teoría y medición por simulación.

Teoría (retardo fijo de d pasos). El error e(k) = r - y(k) cumple
    e(k+1) = e(k) - alpha * e(k - d)
y el lazo es estable si y solo si
    0 < alpha < alpha*(d) = 2 cos( d*pi / (2d + 1) )
    d = 0 -> 2,  d = 1 -> 1,  d = 4 -> 0,347...

Medición. Se simula muchos pasos y se comparan las dos últimas ventanas:
el lazo es estable si el error máximo sigue bajando de una ventana a la
siguiente. Cerca del límite el error decae muy despacio, así que pedir
"error final pequeño" sesgaría el alpha crítico hacia abajo; pedir
"error decreciente" no. La bisección busca el alpha crítico.
"""

import math

from controlador import ControladorProporcional
from lazo import Lazo
from planta import Planta
from sensores import Sensor


def alpha_critico_teorico(d: int) -> float:
    return 2.0 * math.cos(d * math.pi / (2 * d + 1))


class EvaluadorEstabilidad:
    def __init__(self, pasos: int = 3000, referencia: float = 10.0):
        self.pasos = pasos
        self.ventana = pasos // 10
        self.r = referencia

    def es_estable(self, sensor: Sensor, alpha: float) -> bool:
        lazo = Lazo(Planta(0.0), sensor, ControladorProporcional(float(alpha), self.r))
        h = lazo.simular(self.pasos)
        errores = [abs(self.r - y) for y in h.y_sig]
        if any(math.isnan(e) or math.isinf(e) for e in errores[-self.ventana:]):
            return False
        ultima = max(errores[-self.ventana:])
        penultima = max(errores[-2 * self.ventana:-self.ventana])
        if ultima < 1e-12:          # ya convergió del todo
            return True
        return ultima < penultima   # el error sigue bajando

    def alpha_critico(self, sensor: Sensor, bajo: float = 0.01, alto: float = 3.0,
                      iteraciones: int = 40) -> float:
        """Bisección: supone estable en 'bajo' e inestable en 'alto'."""
        if not self.es_estable(sensor, bajo) or self.es_estable(sensor, alto):
            raise ValueError("El intervalo inicial no encierra el cambio de estable a inestable")
        for _ in range(iteraciones):
            medio = 0.5 * (bajo + alto)
            if self.es_estable(sensor, medio):
                bajo = medio
            else:
                alto = medio
        return 0.5 * (bajo + alto)

    def mapa(self, sensor: Sensor, alphas: list[float]) -> list[bool]:
        """Estable / inestable para cada alpha (sirve cuando no hay un único corte)."""
        return [self.es_estable(sensor, a) for a in alphas]
