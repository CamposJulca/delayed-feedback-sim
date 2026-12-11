"""Figuras del simulador. Todas se guardan como PNG en figuras/."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from lazo import Historia

CARPETA = Path(__file__).resolve().parent.parent / "figuras"


class Graficador:
    def __init__(self, carpeta: Path = CARPETA):
        self.carpeta = carpeta
        self.carpeta.mkdir(exist_ok=True)

    def _guardar(self, fig, nombre: str) -> Path:
        ruta = self.carpeta / nombre
        fig.tight_layout()
        fig.savefig(ruta, dpi=130)
        plt.close(fig)
        return ruta

    def trayectorias(self, casos: list[tuple[str, Historia]], titulo: str, nombre: str,
                     referencia: float = 10.0, limite_y: tuple[float, float] | None = None) -> Path:
        """Salida y(k) de varios casos sobre la misma gráfica."""
        fig, ax = plt.subplots(figsize=(8, 4.5))
        for etiqueta, h in casos:
            k = [0] + [x + 1 for x in h.k]
            y = [h.y[0]] + h.y_sig
            ax.plot(k, y, marker="o", markersize=3, label=etiqueta)
        ax.axhline(referencia, color="gray", linestyle="--", linewidth=1, label="referencia r")
        if limite_y:
            ax.set_ylim(*limite_y)
        ax.set_xlabel("paso k")
        ax.set_ylabel("temperatura y(k)")
        ax.set_title(titulo)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
        return self._guardar(fig, nombre)

    def endogeno(self, h: Historia, titulo: str, nombre: str, referencia: float = 10.0) -> Path:
        """Salida, acción y retardo usado en cada paso (Parte 4)."""
        fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(8, 7), sharex=True)
        k = h.k
        a1.plot(k, h.y, marker="o", markersize=3, label="y(k) real")
        a1.plot(k, h.y_m, marker="x", markersize=4, linestyle=":", label="y_m(k) medida")
        a1.axhline(referencia, color="gray", linestyle="--", linewidth=1)
        a1.set_ylabel("temperatura"); a1.legend(fontsize=8); a1.grid(alpha=0.3)
        a2.bar(k, h.u, color="tab:orange")
        a2.set_ylabel("accion u(k)"); a2.grid(alpha=0.3)
        a3.step(k, h.d, where="mid", color="tab:red")
        a3.set_ylabel("retardo d(k)"); a3.set_yticks([0, 1, 2]); a3.grid(alpha=0.3)
        a3.set_xlabel("paso k")
        a1.set_title(titulo)
        return self._guardar(fig, nombre)

    def limite_vs_retardo(self, d: list[int], teoria: list[float], medido: list[float],
                          nombre: str) -> Path:
        fig, ax = plt.subplots(figsize=(7, 4.2))
        ax.plot(d, teoria, marker="o", label="teoria: 2 cos(d pi / (2d+1))")
        ax.plot(d, medido, marker="x", linestyle="none", markersize=10, label="simulacion (biseccion)")
        ax.set_xlabel("retardo d (pasos)")
        ax.set_ylabel("alpha critico")
        ax.set_title("Mas retardo, menos ganancia admisible")
        ax.grid(alpha=0.3); ax.legend()
        return self._guardar(fig, nombre)

    def mapa_estabilidad(self, alphas: list[float], filas: list[tuple[str, list[bool]]],
                         nombre: str) -> Path:
        """Franja verde = estable, roja = inestable, una fila por sensor."""
        fig, ax = plt.subplots(figsize=(8, 0.8 + 0.7 * len(filas)))
        paso = alphas[1] - alphas[0]
        for i, (etiqueta, estable) in enumerate(filas):
            for a, ok in zip(alphas, estable):
                ax.barh(i, paso, left=a - paso / 2, color="#2e9e6b" if ok else "#c62828", height=0.6)
        ax.set_yticks(range(len(filas)))
        ax.set_yticklabels([f for f, _ in filas], fontsize=8)
        ax.set_xlabel("alpha")
        ax.set_title("Mapa de estabilidad (verde = estable, rojo = inestable)")
        return self._guardar(fig, nombre)
