// Interfaz de la página: controles, gráficas en <canvas> y tabla.
// Toda la física está en sim.js (validada contra Python).

import {
  Lazo, Planta, ControladorProporcional, EvaluadorEstabilidad, crearSensor,
} from "./sim.js";

// --- Textos en dos idiomas ----------------------------------------------------
const TEXTOS = {
  en: {
    titulo: "When your own actions slow down what you see",
    bajada: "A feedback loop with delay. Move the gain, change the sensor, and watch the loop break: first with a fixed delay, then with a delay caused by the controller itself.",
    eqSensor: "sensor", eqControl: "controller", eqPlanta: "plant",
    presets: "Worksheet presets",
    p1: "1 · Perfect sensor, α = 0.5", p2: "2 · Perfect sensor, α = 1.5",
    p3: "3 · Fixed delay d = 1, α = 0.5", p4: "4 · Self-induced delay, α = 1.5",
    controles: "Controls", ganancia: "Gain α", sensor: "Sensor",
    sPerfecto: "Perfect (no delay)", sFijo: "Fixed delay", sEndogeno: "Self-induced delay",
    retardo: "Delay d (steps)", umbral: "Congestion threshold |u|", referencia: "Setpoint r", pasos: "Steps",
    trayectoria: "Trajectory", lY: "real output y(k)", lYm: "what the sensor sees y<sub>m</sub>(k)",
    lR: "setpoint r", lD: "step with delay",
    mapa: "Stability map",
    mapaExplica: "Green: the loop settles. Red: it diverges. The first row is what a classical analysis predicts when it assumes the calm-state delay. The last row is what actually happens when large corrections congest the channel.",
    tabla: "Step by step (compare with your hand calculation)",
    ideaTitulo: "The idea in one line",
    idea: "If the controller's actions change the delay with which it observes, then analysing stability with a fixed delay gives a margin that does not exist. Here the frozen analysis says α &lt; 2; the real loop only tolerates α &lt; 1.",
    pie: "Python reference implementation, worksheet and tests in the",
    hoja: "worksheet (PDF, Spanish)",
    estable: "Settles: the error keeps shrinking", inestable: "Diverges: the error keeps growing",
    filaCongelado: "frozen analysis (d = 0)", filaFijo: (d) => `fixed delay d = ${d}`,
    filaEndo: (u, d, r) => `self-induced (|u| > ${u} ⇒ d = ${d}, r = ${r})`,
    retardoCol: "delay",
  },
  es: {
    titulo: "Cuando tus propias acciones retrasan lo que ves",
    bajada: "Un lazo de control con retardo. Mueve la ganancia, cambia el sensor y mira cuándo se rompe el lazo: primero con un retardo fijo y luego con un retardo que provoca el propio controlador.",
    eqSensor: "sensor", eqControl: "controlador", eqPlanta: "planta",
    presets: "Partes de la hoja de ejercicios",
    p1: "1 · Sensor perfecto, α = 0,5", p2: "2 · Sensor perfecto, α = 1,5",
    p3: "3 · Retardo fijo d = 1, α = 0,5", p4: "4 · Retardo endógeno, α = 1,5",
    controles: "Controles", ganancia: "Ganancia α", sensor: "Sensor",
    sPerfecto: "Perfecto (sin retardo)", sFijo: "Retardo fijo", sEndogeno: "Retardo endógeno",
    retardo: "Retardo d (pasos)", umbral: "Umbral de congestión |u|", referencia: "Referencia r", pasos: "Pasos",
    trayectoria: "Trayectoria", lY: "salida real y(k)", lYm: "lo que ve el sensor y<sub>m</sub>(k)",
    lR: "referencia r", lD: "paso con retardo",
    mapa: "Mapa de estabilidad",
    mapaExplica: "Verde: el lazo se estabiliza. Rojo: diverge. La primera fila es lo que predice un análisis clásico que supone el retardo de la zona tranquila. La última es lo que pasa en realidad cuando las correcciones grandes congestionan el canal.",
    tabla: "Paso a paso (compáralo con tu cálculo a mano)",
    ideaTitulo: "La idea en una línea",
    idea: "Si las acciones del controlador cambian el retardo con el que observa, analizar la estabilidad con un retardo fijo da un margen que no existe. Aquí el análisis congelado dice α &lt; 2; el lazo real solo aguanta α &lt; 1.",
    pie: "Implementación de referencia en Python, hoja de ejercicios y pruebas en el",
    hoja: "hoja de ejercicios (PDF)",
    estable: "Converge: el error sigue bajando", inestable: "Diverge: el error sigue creciendo",
    filaCongelado: "análisis congelado (d = 0)", filaFijo: (d) => `retardo fijo d = ${d}`,
    filaEndo: (u, d, r) => `endógeno (|u| > ${u} ⇒ d = ${d}, r = ${r})`,
    retardoCol: "retardo",
  },
};
let idioma = "en";
const t = (clave) => TEXTOS[idioma][clave];

// --- Estado y controles -------------------------------------------------------
const $ = (id) => document.getElementById(id);
const ctl = {
  alpha: $("alpha"), sensor: $("sensor"), d: $("d"), umbral: $("umbral"), r: $("r"), pasos: $("pasos"),
};
const PRESETS = {
  1: { alpha: 0.5, sensor: "perfecto", d: 1, umbral: 4, r: 10, pasos: 12 },
  2: { alpha: 1.5, sensor: "perfecto", d: 1, umbral: 4, r: 10, pasos: 12 },
  3: { alpha: 0.5, sensor: "fijo", d: 1, umbral: 4, r: 10, pasos: 16 },
  4: { alpha: 1.5, sensor: "endogeno", d: 1, umbral: 4, r: 10, pasos: 14 },
};

function leer() {
  return {
    alpha: parseFloat(ctl.alpha.value), sensor: ctl.sensor.value, d: parseInt(ctl.d.value, 10),
    umbral: parseFloat(ctl.umbral.value), r: parseFloat(ctl.r.value), pasos: parseInt(ctl.pasos.value, 10),
  };
}
const especSensor = (p) => ({ tipo: p.sensor, d: p.d, umbral: p.umbral });
const fmt = (x) => (Math.abs(x) >= 1e5 ? x.toExponential(2) : (+x.toFixed(4)).toString());
const fmtNum = (x) => (idioma === "es" ? fmt(x).replace(".", ",") : fmt(x));

// --- Canvas con nitidez en pantallas de alta densidad ------------------------
function preparar(canvas) {
  const dpr = window.devicePixelRatio || 1;
  const ancho = canvas.clientWidth;
  const alto = parseInt(canvas.getAttribute("height"), 10);
  canvas.width = ancho * dpr; canvas.height = alto * dpr;
  canvas.style.height = alto + "px";
  const c = canvas.getContext("2d");
  c.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { c, ancho, alto };
}

function dibujarTrayectoria(h, p) {
  const { c, ancho, alto } = preparar($("grafica"));
  const m = { izq: 46, der: 12, sup: 12, inf: 28 };
  const w = ancho - m.izq - m.der, hh = alto - m.sup - m.inf;
  const yMin = -2.5 * p.r, yMax = 4 * p.r;
  const n = h.k.length;
  const X = (k) => m.izq + (k / n) * w;
  const Y = (v) => m.sup + (1 - (Math.max(yMin, Math.min(yMax, v)) - yMin) / (yMax - yMin)) * hh;

  c.clearRect(0, 0, ancho, alto);
  // pasos con retardo
  c.fillStyle = "rgba(198,40,40,0.10)";
  h.d.forEach((d, k) => { if (d > 0) c.fillRect(X(k - 0.5), m.sup, X(1) - X(0), hh); });
  // rejilla
  c.strokeStyle = "#ece9e0"; c.fillStyle = "#5f6368"; c.font = "12px system-ui"; c.lineWidth = 1;
  // marcas cada r unidades: -2r, -r, 0, r, ... 4r
  for (let v = Math.ceil(yMin / p.r) * p.r; v <= yMax + 1e-9; v += p.r) {
    c.beginPath(); c.moveTo(m.izq, Y(v)); c.lineTo(ancho - m.der, Y(v)); c.stroke();
    c.textAlign = "right"; c.fillText(fmtNum(v), m.izq - 6, Y(v) + 4);
  }
  c.textAlign = "center";
  const pasoX = Math.max(1, Math.ceil(n / 12));
  for (let k = 0; k <= n; k += pasoX) c.fillText(k, X(k), alto - 8);
  // referencia
  c.setLineDash([6, 4]); c.strokeStyle = "#888"; c.lineWidth = 1.2;
  c.beginPath(); c.moveTo(m.izq, Y(p.r)); c.lineTo(ancho - m.der, Y(p.r)); c.stroke();
  // serie y(k), incluyendo y(n)
  const ys = [...h.y, h.y_sig[n - 1]];
  const serie = (valores, color, guion) => {
    c.setLineDash(guion); c.strokeStyle = color; c.lineWidth = 2.2;
    c.beginPath(); valores.forEach((v, k) => (k ? c.lineTo(X(k), Y(v)) : c.moveTo(X(k), Y(v)))); c.stroke();
    c.setLineDash([]); c.fillStyle = color;
    valores.forEach((v, k) => { c.beginPath(); c.arc(X(k), Y(v), 2.6, 0, 7); c.fill(); });
  };
  serie(h.y_m, "#d98a1f", [5, 4]);
  serie(ys, "#1f6feb", []);
}

function dibujarMapa(p, ev) {
  const { c, ancho, alto } = preparar($("mapa"));
  const filas = [
    { nombre: t("filaCongelado"), sensor: { tipo: "perfecto" }, r: p.r },
    { nombre: t("filaFijo")(p.d), sensor: { tipo: "fijo", d: p.d }, r: p.r },
    { nombre: t("filaEndo")(p.umbral, p.d, p.r), sensor: { tipo: "endogeno", d: p.d, umbral: p.umbral }, r: p.r },
  ];
  const izq = Math.min(250, ancho * 0.42), der = 12, sup = 6, inf = 28;
  const w = ancho - izq - der, altoFila = (alto - sup - inf) / filas.length;
  const aMin = 0.05, aMax = 2.5, paso = 0.025;
  const X = (a) => izq + ((a - aMin) / (aMax - aMin)) * w;
  c.clearRect(0, 0, ancho, alto);
  c.font = "12px system-ui";
  filas.forEach((f, i) => {
    const evF = new EvaluadorEstabilidad(1500, f.r);
    const s = crearSensor(f.sensor);
    for (let a = aMin; a <= aMax + 1e-9; a += paso) {
      c.fillStyle = evF.esEstable(s, a) ? "#2e9e6b" : "#c62828";
      c.fillRect(X(a - paso / 2), sup + i * altoFila + 5, X(paso) - X(0) + 0.6, altoFila - 10);
    }
    c.fillStyle = "#1f2328"; c.textAlign = "right";
    c.fillText(f.nombre, izq - 8, sup + (i + 0.5) * altoFila + 4);
  });
  c.fillStyle = "#5f6368"; c.textAlign = "center";
  [0.5, 1, 1.5, 2, 2.5].forEach((a) => c.fillText(fmtNum(a), X(a), alto - 8));
  // alpha actual
  c.strokeStyle = "#1f2328"; c.lineWidth = 2;
  c.beginPath(); c.moveTo(X(p.alpha), sup); c.lineTo(X(p.alpha), alto - inf + 2); c.stroke();
  c.fillStyle = "#1f2328"; c.textAlign = "left"; c.font = "bold 13px system-ui";
  c.fillText(`α = ${fmtNum(p.alpha)}`, X(p.alpha) + 5, sup + 14);
}

function llenarTabla(h) {
  const filas = Math.min(h.k.length, 16);
  let html = `<tr><th>k</th><th>y(k)</th><th>${t("retardoCol")} d</th><th>y<sub>m</sub>(k)</th><th>r − y<sub>m</sub></th><th>u(k)</th><th>y(k+1)</th></tr>`;
  for (let i = 0; i < filas; i++) {
    html += `<tr class="${h.d[i] > 0 ? "retardo" : ""}"><td>${i}</td><td>${fmtNum(h.y[i])}</td><td>${h.d[i]}</td>` +
      `<td>${fmtNum(h.y_m[i])}</td><td>${fmtNum(h.error[i])}</td><td>${fmtNum(h.u[i])}</td><td>${fmtNum(h.y_sig[i])}</td></tr>`;
  }
  $("tabla").innerHTML = html;
}

// --- Ciclo principal ----------------------------------------------------------
function actualizar() {
  const p = leer();
  $("vAlpha").textContent = fmtNum(p.alpha);
  $("vD").textContent = p.d; $("vUmbral").textContent = p.umbral;
  $("vR").textContent = p.r; $("vPasos").textContent = p.pasos;
  $("filaD").style.display = p.sensor === "perfecto" ? "none" : "";
  $("filaUmbral").style.display = p.sensor === "endogeno" ? "" : "none";

  const sensor = crearSensor(especSensor(p));
  const h = new Lazo(new Planta(0), sensor, new ControladorProporcional(p.alpha, p.r)).simular(p.pasos);
  const ev = new EvaluadorEstabilidad(1500, p.r);
  const ok = ev.esEstable(crearSensor(especSensor(p)), p.alpha);
  const estado = $("estado");
  estado.className = "estado " + (ok ? "ok" : "mal");
  estado.textContent = ok ? t("estable") : t("inestable");

  dibujarTrayectoria(h, p);
  dibujarMapa(p, ev);
  llenarTabla(h);
}

function aplicarPreset(n) {
  const p = PRESETS[n];
  for (const [k, v] of Object.entries(p)) ctl[k].value = v;
  document.querySelectorAll("[data-preset]").forEach((b) => b.classList.toggle("activo", b.dataset.preset == n));
  actualizar();
}

function cambiarIdioma(nuevo) {
  idioma = nuevo;
  document.documentElement.lang = nuevo;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const v = TEXTOS[nuevo][el.dataset.i18n];
    if (typeof v === "string") el.innerHTML = v;  // textos propios, con <sub> y &lt;
  });
  document.querySelectorAll("[data-lang]").forEach((b) => b.classList.toggle("activo", b.dataset.lang === nuevo));
  actualizar();
}

Object.values(ctl).forEach((el) => el.addEventListener("input", () => {
  document.querySelectorAll("[data-preset]").forEach((b) => b.classList.remove("activo"));
  actualizar();
}));
document.querySelectorAll("[data-preset]").forEach((b) => b.addEventListener("click", () => aplicarPreset(b.dataset.preset)));
document.querySelectorAll("[data-lang]").forEach((b) => b.addEventListener("click", () => cambiarIdioma(b.dataset.lang)));
window.addEventListener("resize", actualizar);

const preferido = (navigator.language || "en").toLowerCase().startsWith("es") ? "es" : "en";
aplicarPreset(4);
cambiarIdioma(preferido);
