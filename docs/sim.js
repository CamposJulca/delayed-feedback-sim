// Port del simulador de Python (python/*.py) a JavaScript.
// La prueba tests/paridad.test.mjs verifica que da los mismos números.
//
//   medida:   y_m(k) = y(k - d(k))
//   error:    e(k)   = r - y_m(k)
//   accion:   u(k)   = alpha * e(k)
//   planta:   y(k+1) = y(k) + u(k)

export class Planta {
  constructor(y0 = 0) { this.y0 = y0; this.y = y0; }
  reiniciar() { this.y = this.y0; }
  avanzar(u) { this.y = this.y + u; return this.y; }
}

class Sensor {
  retardo(_historialU) { throw new Error("abstracto"); }
  medir(historialY, historialU) {
    const k = historialY.length - 1;
    const d = this.retardo(historialU);
    const i = k - d;
    return [i >= 0 ? historialY[i] : 0, d];
  }
}

export class SensorPerfecto extends Sensor {
  retardo() { return 0; }
}

export class SensorRetardoFijo extends Sensor {
  constructor(d) { super(); this.d = d; }
  retardo() { return this.d; }
}

export class SensorRetardoEndogeno extends Sensor {
  constructor(umbral = 4, dCongestion = 1) { super(); this.umbral = umbral; this.dCongestion = dCongestion; }
  retardo(historialU) {
    const uAnterior = historialU.length ? historialU[historialU.length - 1] : 0;
    return Math.abs(uAnterior) > this.umbral ? this.dCongestion : 0;
  }
}

export class ControladorProporcional {
  constructor(alpha, referencia = 10) { this.alpha = alpha; this.r = referencia; }
  accion(yM) { const e = this.r - yM; return [e, this.alpha * e]; }
}

export class Lazo {
  constructor(planta, sensor, controlador) {
    this.planta = planta; this.sensor = sensor; this.controlador = controlador;
  }
  simular(pasos) {
    this.planta.reiniciar();
    const h = { k: [], y: [], y_m: [], d: [], error: [], u: [], y_sig: [] };
    const historialY = [this.planta.y];
    const historialU = [];
    for (let k = 0; k < pasos; k++) {
      const yK = historialY[historialY.length - 1];
      const [yM, d] = this.sensor.medir(historialY, historialU);
      const [e, u] = this.controlador.accion(yM);
      const ySig = this.planta.avanzar(u);
      h.k.push(k); h.y.push(yK); h.y_m.push(yM); h.d.push(d);
      h.error.push(e); h.u.push(u); h.y_sig.push(ySig);
      historialY.push(ySig); historialU.push(u);
    }
    return h;
  }
}

export function alphaCriticoTeorico(d) {
  return 2 * Math.cos((d * Math.PI) / (2 * d + 1));
}

export class EvaluadorEstabilidad {
  constructor(pasos = 3000, referencia = 10) {
    this.pasos = pasos; this.ventana = Math.floor(pasos / 10); this.r = referencia;
  }
  esEstable(sensor, alpha) {
    const h = new Lazo(new Planta(0), sensor, new ControladorProporcional(alpha, this.r)).simular(this.pasos);
    const err = h.y_sig.map((y) => Math.abs(this.r - y));
    const ult = err.slice(-this.ventana);
    if (ult.some((e) => !Number.isFinite(e))) return false;
    const ultima = Math.max(...ult);
    const penultima = Math.max(...err.slice(-2 * this.ventana, -this.ventana));
    if (ultima < 1e-12) return true;
    return ultima < penultima;
  }
  alphaCritico(sensor, bajo = 0.01, alto = 3, iteraciones = 40) {
    if (!this.esEstable(sensor, bajo) || this.esEstable(sensor, alto)) {
      throw new Error("El intervalo no encierra el cambio de estable a inestable");
    }
    for (let i = 0; i < iteraciones; i++) {
      const m = 0.5 * (bajo + alto);
      if (this.esEstable(sensor, m)) bajo = m; else alto = m;
    }
    return 0.5 * (bajo + alto);
  }
}

export function crearSensor(spec) {
  if (spec.tipo === "perfecto") return new SensorPerfecto();
  if (spec.tipo === "fijo") return new SensorRetardoFijo(spec.d);
  return new SensorRetardoEndogeno(spec.umbral, spec.d);
}
