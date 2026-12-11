# delayed-feedback-sim

[English version](README.md)

**¿Qué le pasa a un lazo de control cuando sus propias acciones retrasan lo que ve?**

Un simulador pequeño, que se puede verificar a mano, de un lazo proporcional con
retardo en la medida. El caso interesante es el último: las correcciones grandes
congestionan el canal, así que el retardo lo provoca el propio controlador. Un
análisis clásico que supone el retardo de la zona tranquila predice que el lazo es
estable hasta α < 2. En realidad se rompe en α ≈ 1.

**[Probar el simulador interactivo →](https://camposjulca.github.io/delayed-feedback-sim/)**

## El modelo

```
sensor:       y_m(k) = y(k - d(k))
controlador:  u(k)   = alpha * (r - y_m(k))
planta:       y(k+1) = y(k) + u(k)
```

| Sensor | Retardo d(k) |
|---|---|
| Perfecto | 0 |
| Fijo | d |
| Endógeno | d si \|u(k-1)\| > umbral, si no 0 |

Con un retardo fijo de d pasos, el lazo es estable si y solo si
`0 < alpha < 2 cos(d·π / (2d+1))`: 2; 1; 0,618; 0,445; 0,347…

## Resultado

![Mapa de estabilidad](figuras/mapa_estabilidad.png)

| Caso | Mayor α estable |
|---|---|
| Sin retardo (lo que supone el análisis congelado) | 2 |
| Retardo fijo d = 1 | 1 |
| **Retardo endógeno** (\|u\| > 4 ⇒ d = 1, r = 10) | **1** |
| Retardo endógeno, perturbación pequeña (r = 2) | 2 |

El análisis congelado es optimista por un factor de dos. Y el mismo lazo es estable o
inestable según el tamaño de la perturbación: el sistema no es lineal.

## Hoja de ejercicios

`hoja/ejercicio-lazo-retardo.pdf` trae las cuatro partes para resolver a mano, con
la primera fila de cada tabla resuelta y las soluciones al final. El simulador
reproduce esas tablas fila por fila (`python python/hoja_ejercicio.py`).

## Cómo correrlo

Ver la sección *Run it* del [README en inglés](README.md#run-it).

## Contexto

Es un material de estudio que acompaña mi investigación doctoral en la Universidad
Nacional de Colombia sobre control en red, donde el regulador actúa sobre el mismo
canal de transporte por el que observa el monitor. El modelo de juguete solo ilustra
la idea; no usa datos de la investigación.

## Licencia

MIT © Cristhiam Daniel Campos Julca
