// Paridad Python <-> JavaScript: el JS de la página debe reproducir
// los casos que exporta python/exportar_casos.py.
//
//   node --test tests/

import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

import {
  Lazo, Planta, ControladorProporcional, EvaluadorEstabilidad,
  SensorPerfecto, SensorRetardoFijo, alphaCriticoTeorico, crearSensor,
} from "../docs/sim.js";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..");
const casos = JSON.parse(readFileSync(join(raiz, "docs", "casos.json"), "utf8"));

const cerca = (a, b, tol = 1e-9) => Math.abs(a - b) <= tol * Math.max(1, Math.abs(b));

for (const c of casos.trayectorias) {
  test(`trayectoria ${c.nombre}`, () => {
    const h = new Lazo(new Planta(0), crearSensor(c.sensor), new ControladorProporcional(c.alpha, c.r))
      .simular(c.pasos);
    assert.deepEqual(h.d, c.d);
    for (const campo of ["y", "y_m", "u", "y_sig"]) {
      h[campo].forEach((v, i) => assert.ok(cerca(v, c[campo][i]), `${campo}[${i}]: ${v} vs ${c[campo][i]}`));
    }
  });
}

for (const a of casos.alpha_critico) {
  test(`alpha critico d=${a.d}`, () => {
    const sensor = a.d === 0 ? new SensorPerfecto() : new SensorRetardoFijo(a.d);
    const js = new EvaluadorEstabilidad(3000).alphaCritico(sensor);
    assert.ok(Math.abs(js - a.simulado) < 1e-6, `${js} vs ${a.simulado}`);
    assert.ok(Math.abs(alphaCriticoTeorico(a.d) - a.teoria) < 1e-12);
  });
}
