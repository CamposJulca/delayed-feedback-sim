"""
Planta del ejercicio: la ducha.

    y(k+1) = y(k) + u(k)

Es un integrador discreto: la temperatura acumula cada corrección.
"""


class Planta:
    """Integrador discreto con condición inicial y0."""

    def __init__(self, y0: float = 0.0):
        self.y0 = y0
        self.y = y0

    def reiniciar(self) -> None:
        self.y = self.y0

    def avanzar(self, u: float) -> float:
        """Aplica la acción u y devuelve la nueva salida y(k+1) = y(k) + u(k)."""
        self.y = self.y + u
        return self.y
