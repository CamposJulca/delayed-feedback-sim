"""
Controlador proporcional del ejercicio.

    error(k) = r - y_m(k)
    u(k)     = alpha * error(k)

alpha es la ganancia del lazo (en lenguaje de control, alpha = Kp * K).
"""


class ControladorProporcional:
    def __init__(self, alpha: float, referencia: float = 10.0):
        self.alpha = alpha
        self.r = referencia

    def error(self, y_m: float) -> float:
        return self.r - y_m

    def accion(self, y_m: float) -> tuple[float, float]:
        """Devuelve (error(k), u(k))."""
        e = self.error(y_m)
        return e, self.alpha * e
