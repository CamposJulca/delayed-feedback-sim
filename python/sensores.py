"""
Sensores del ejercicio. Todos responden a la misma pregunta:
dado el historial de salidas y de acciones, ¿qué valor ve el sensor en el paso k?

    SensorPerfecto          y_m(k) = y(k)
    SensorRetardoFijo       y_m(k) = y(k - d)
    SensorRetardoEndogeno   y_m(k) = y(k)       si |u(k-1)| <= umbral
                            y_m(k) = y(k - d)   si |u(k-1)| >  umbral

El tercero es el de la tesis: el retardo lo provoca la acción del propio
controlador, porque una corrección grande congestiona el transporte.
Antes de k = 0 todo vale 0 (y(-1) = 0, u(-1) = 0).
"""

from abc import ABC, abstractmethod


class Sensor(ABC):
    """Interfaz común. 'historial_y' contiene y(0), ..., y(k)."""

    nombre = "sensor"

    @abstractmethod
    def retardo(self, historial_u: list[float]) -> int:
        """Retardo, en pasos, con el que llega la medida en el paso actual."""

    def medir(self, historial_y: list[float], historial_u: list[float]) -> tuple[float, int]:
        """Devuelve (y_m(k), d(k))."""
        k = len(historial_y) - 1
        d = self.retardo(historial_u)
        indice = k - d
        y_m = historial_y[indice] if indice >= 0 else 0.0
        return y_m, d


class SensorPerfecto(Sensor):
    nombre = "perfecto (d = 0)"

    def retardo(self, historial_u):
        return 0


class SensorRetardoFijo(Sensor):
    def __init__(self, d: int):
        if d < 0:
            raise ValueError("d debe ser >= 0")
        self.d = d
        self.nombre = f"retardo fijo (d = {d})"

    def retardo(self, historial_u):
        return self.d


class SensorRetardoEndogeno(Sensor):
    """El retardo depende de la última acción: |u(k-1)| > umbral => d pasos."""

    def __init__(self, umbral: float = 4.0, d_congestion: int = 1):
        self.umbral = umbral
        self.d_congestion = d_congestion
        self.nombre = f"endogeno (|u| > {umbral:g} => d = {d_congestion})"

    def retardo(self, historial_u):
        u_anterior = historial_u[-1] if historial_u else 0.0
        return self.d_congestion if abs(u_anterior) > self.umbral else 0
