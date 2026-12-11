# delayed-feedback-sim

[![tests](https://github.com/CamposJulca/delayed-feedback-sim/actions/workflows/tests.yml/badge.svg)](https://github.com/CamposJulca/delayed-feedback-sim/actions/workflows/tests.yml)
[Versión en español](README.es.md)

**What happens to a feedback loop when its own actions slow down what it sees?**

A small, hand-checkable simulator of a proportional loop with measurement delay.
The last case is the interesting one: large corrections congest the channel, so the
delay is caused by the controller itself. A classical analysis that assumes the
calm-state delay predicts the loop is stable up to α < 2. It actually breaks at α ≈ 1.

**[Try the interactive simulator →](https://camposjulca.github.io/delayed-feedback-sim/)**

![Interactive simulator](figuras/pagina.png)

## The model

```
sensor:      y_m(k) = y(k - d(k))
controller:  u(k)   = alpha * (r - y_m(k))
plant:       y(k+1) = y(k) + u(k)
```

| Sensor | Delay d(k) |
|---|---|
| Perfect | 0 |
| Fixed | d |
| Self-induced | d if \|u(k-1)\| > threshold, else 0 |

With a fixed delay of d steps the loop is stable if and only if
`0 < alpha < 2 cos(d·π / (2d+1))`: 2, 1, 0.618, 0.445, 0.347, …

## Result

![Stability map](figuras/mapa_estabilidad.png)

| Case | Largest stable α |
|---|---|
| No delay (what the frozen analysis assumes) | 2 |
| Fixed delay d = 1 | 1 |
| **Self-induced delay** (\|u\| > 4 ⇒ d = 1, r = 10) | **1** |
| Self-induced delay, small disturbance (r = 2) | 2 |

The frozen analysis is optimistic by a factor of two. And the same loop is stable or
unstable depending on the size of the disturbance: the system is nonlinear.

## Repository

| Path | Contents |
|---|---|
| `python/` | Reference implementation (object-oriented): `Planta`, `Sensor` and its three variants, `ControladorProporcional`, `Lazo`, `EvaluadorEstabilidad`, `Graficador` |
| `docs/` | Interactive page (plain HTML + JavaScript, no dependencies), served by GitHub Pages |
| `tests/` | `pytest` checks against the hand-solved worksheet and the theory; `node:test` checks that the JavaScript reproduces Python exactly |
| `hoja/` | The pen-and-paper worksheet (LaTeX + PDF, in Spanish) |
| `figuras/` | Generated figures |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python python/hoja_ejercicio.py        # worksheet tables + figures
python python/barrido_estabilidad.py   # critical gain vs delay, stability map
python python/exportar_casos.py        # reference cases for the JS parity test

pytest tests/                          # Python tests
node --test tests/paridad.test.mjs     # JavaScript vs Python parity
```

Open the page locally with `python -m http.server -d docs 8000`.

## Context

This is a teaching companion to my doctoral research at Universidad Nacional de
Colombia on networked control, where the regulator acts on the same transport
channel through which the monitor observes. The toy model here only illustrates
the idea; it uses no research data.

## License

MIT © Cristhiam Daniel Campos Julca
