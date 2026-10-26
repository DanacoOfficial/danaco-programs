#!/usr/bin/env node
// skill: faust
// danaco-id: danaco-id-0495
// program: faust
// plik: scripts/wasm-rms.mjs
import fs from "fs";

const [plikWasm, plikJson, czest = "1000", ...ustawienia] = process.argv.slice(2);
if (!plikWasm || !plikJson) {
  console.error("Użycie: node wasm-rms.mjs efekt.wasm efekt.json [Hz sinusa] [parametr=wartość …]");
  process.exit(2);
}
const opis = JSON.parse(fs.readFileSync(plikJson, "utf8"));
const bin = fs.readFileSync(plikWasm);
const env = {};
for (const imp of WebAssembly.Module.imports(new WebAssembly.Module(bin))) {
  const nazwa = imp.name.replace(/^_/, "").replace(/f$/, "");
  if (imp.module === "env" && typeof Math[nazwa] === "function") env[imp.name] = Math[nazwa];
}
const { instance } = await WebAssembly.instantiate(bin, { env });
const e = instance.exports;
const N = 4096, SR = 48000, DSP = 0;
const kanaly = opis.inputs + opis.outputs;
const tablica = opis.size + 16;
const bufor = (i) => tablica + 64 + i * N * 4;
const wskazniki = new Uint32Array(e.memory.buffer, tablica, kanaly);
for (let i = 0; i < kanaly; i++) wskazniki[i] = bufor(i);
e.init(DSP, SR);
const indeks = Object.fromEntries(opis.ui.flatMap((g) => g.items).map((u) => [u.label, u.index]));
for (const u of ustawienia) {
  const [k, v] = u.split("=");
  e.setParamValue(DSP, indeks[k], Number(v));
}
const sinus = Array.from({ length: N }, (_, i) => Math.sin(2 * Math.PI * Number(czest) * i / SR));
for (let k = 0; k < opis.inputs; k++) new Float32Array(e.memory.buffer, bufor(k), N).set(sinus);
e.compute(DSP, N, tablica, tablica + opis.inputs * 4);
const rms = (a) => Math.sqrt(a.slice(512).reduce((s, x) => s + x * x, 0) / (a.length - 512));
const wy = new Float32Array(e.memory.buffer, bufor(opis.inputs), N);
const db = 20 * Math.log10(rms(wy) / rms(Float32Array.from(sinus)));
console.log(`tłumienie ${db.toFixed(1)} dB`);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `faust` · danaco-id-0495 · plik `scripts/wasm-rms.mjs`
