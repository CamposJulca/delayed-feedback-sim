"""
El lazo cerrado: une planta, sensor y controlador, y guarda cada paso.

En cada paso k:
    1. y_m(k), d(k) = sensor.medir(...)     (lo que ve el sensor)
    2. error(k), u(k) = controlador(y_m)     (lo que decide el controlador)
    3. y(k+1) = planta.avanzar(u)            (lo que hace la planta)
"""

from dataclasses import dataclass, field

from controlador import ControladorProporcional
from planta import Planta
from sensores import Sensor


@dataclass
class Historia:
    """Una fila por paso k, con las mismas columnas que la hoja."""
    k: list[int] = field(default_factory=list)
    y: list[float] = field(default_factory=list)       # y(k)
    y_m: list[float] = field(default_factory=list)     # y_m(k)
    d: list[int] = field(default_factory=list)         # retardo usado en k
    error: list[float] = field(default_factory=list)   # r - y_m(k)
    u: list[float] = field(default_factory=list)       # u(k)
    y_sig: list[float] = field(default_factory=list)   # y(k+1)

    def tabla(self, decimales: int = 4) -> str:
        """Tabla en texto para contrastar con lo que calculaste a mano."""
        enc = f"{'k':>3} | {'y(k)':>10} | {'d':>2} | {'y_m(k)':>10} | {'error':>10} | {'u(k)':>10} | {'y(k+1)':>10}"
        lineas = [enc, "-" * len(enc)]
        f = lambda x: f"{x:>10.{decimales}g}"
        for i in range(len(self.k)):
            lineas.append(
                f"{self.k[i]:>3} | {f(self.y[i])} | {self.d[i]:>2} | {f(self.y_m[i])} | "
                f"{f(self.error[i])} | {f(self.u[i])} | {f(self.y_sig[i])}"
            )
        return "\n".join(lineas)


class Lazo:
    def __init__(self, planta: Planta, sensor: Sensor, controlador: ControladorProporcional):
        self.planta = planta
        self.sensor = sensor
        self.controlador = controlador

    def simular(self, pasos: int) -> Historia:
        self.planta.reiniciar()
        h = Historia()
        historial_y = [self.planta.y]   # y(0), y(1), ...
        historial_u: list[float] = []   # u(0), u(1), ...

        for k in range(pasos):
            y_k = historial_y[-1]
            y_m, d = self.sensor.medir(historial_y, historial_u)
            e, u = self.controlador.accion(y_m)
            y_sig = self.planta.avanzar(u)

            h.k.append(k); h.y.append(y_k); h.y_m.append(y_m); h.d.append(d)
            h.error.append(e); h.u.append(u); h.y_sig.append(y_sig)

            historial_y.append(y_sig)
            historial_u.append(u)
        return h
