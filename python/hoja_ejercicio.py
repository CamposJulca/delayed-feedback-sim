"""
Reproduce las 4 partes de la hoja de ejercicios y dibuja cada una.
Las tablas que imprime deben coincidir con lo que calculaste a mano.

    python hoja_ejercicio.py
"""

from controlador import ControladorProporcional
from graficas import Graficador
from lazo import Lazo
from planta import Planta
from sensores import SensorPerfecto, SensorRetardoEndogeno, SensorRetardoFijo

R = 10.0


def correr(sensor, alpha, pasos):
    return Lazo(Planta(0.0), sensor, ControladorProporcional(alpha, R)).simular(pasos)


def titulo(texto):
    print("\n" + "=" * 78 + f"\n{texto}\n" + "=" * 78)


def main():
    g = Graficador()

    titulo("Parte 1. Sensor perfecto, alpha = 0,5")
    p1 = correr(SensorPerfecto(), 0.5, 5)
    print(p1.tabla())

    titulo("Parte 2. Sensor perfecto, alpha = 1,5 y alpha = 2,5")
    p2a = correr(SensorPerfecto(), 1.5, 5)
    p2b = correr(SensorPerfecto(), 2.5, 5)
    print("alpha = 1,5\n" + p2a.tabla())
    print("\nalpha = 2,5\n" + p2b.tabla())
    g.trayectorias(
        [("alpha = 0,5", correr(SensorPerfecto(), 0.5, 12)),
         ("alpha = 1,5", correr(SensorPerfecto(), 1.5, 12)),
         ("alpha = 2,5", correr(SensorPerfecto(), 2.5, 12))],
        "Partes 1 y 2: sin retardo (limite alpha < 2)", "parte1_2_sin_retardo.png",
        limite_y=(-40, 60))

    titulo("Parte 3. Retardo fijo d = 1, alpha = 0,5 y alpha = 1,5")
    p3a = correr(SensorRetardoFijo(1), 0.5, 8)
    p3b = correr(SensorRetardoFijo(1), 1.5, 5)
    print("alpha = 0,5\n" + p3a.tabla())
    print("\nalpha = 1,5\n" + p3b.tabla())
    g.trayectorias(
        [("d = 0, alpha = 0,5", correr(SensorPerfecto(), 0.5, 16)),
         ("d = 1, alpha = 0,5", correr(SensorRetardoFijo(1), 0.5, 16)),
         ("d = 1, alpha = 1,5", correr(SensorRetardoFijo(1), 1.5, 16))],
        "Parte 3: el retardo produce sobrepaso y baja el limite a alpha < 1",
        "parte3_retardo_fijo.png", limite_y=(-40, 60))

    titulo("Parte 4. Retardo endogeno (|u(k-1)| > 4 => d = 1), alpha = 1,5")
    p4 = correr(SensorRetardoEndogeno(umbral=4.0, d_congestion=1), 1.5, 5)
    print(p4.tabla())
    print("\nEl analisis 'congelado' (d = 0 cerca del equilibrio) predice estable: 1,5 < 2.")
    print("La simulacion diverge: sus propias acciones mantienen la red congestionada.")
    g.trayectorias(
        [("congelado: d = 0, alpha = 1,5", correr(SensorPerfecto(), 1.5, 14)),
         ("real: endogeno, alpha = 1,5", correr(SensorRetardoEndogeno(4.0, 1), 1.5, 14))],
        "Parte 4: el analisis con retardo congelado es optimista",
        "parte4_endogeno.png", limite_y=(-120, 120))
    g.endogeno(correr(SensorRetardoEndogeno(4.0, 1), 1.5, 10),
               "Parte 4 paso a paso: la accion grande enciende el retardo",
               "parte4_detalle.png")

    print(f"\nFiguras guardadas en {g.carpeta}/")


if __name__ == "__main__":
    main()
