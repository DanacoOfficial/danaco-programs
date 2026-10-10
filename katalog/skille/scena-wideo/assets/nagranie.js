// skill: scena-wideo
// danaco-id: danaco-id-1168
// program: scena-wideo
// plik: assets/nagranie.js
// Wspólna część scen paczki: przygotowanie sceny z poświatą i winietą oraz zapis klatek do MP4 (H.264)
// albo WebM przez mediabunny i WebCodecs.
import * as THREE from "three";
import { EffectComposer, RenderPass, EffectPass, BloomEffect, VignetteEffect } from "postprocessing";
import { Output, Mp4OutputFormat, WebMOutputFormat, BufferTarget, CanvasSource, QUALITY_HIGH, getFirstEncodableVideoCodec } from "mediabunny";

// Parametry wspólne (-p): sekundy, fps, szerokosc, wysokosc, tlo, poswiata. Zwraca scenę, kamerę i kompozytor.
export function przygotuj(par = {}) {
  const sekundy = par.sekundy ?? 6, fps = par.fps ?? 30;
  const W = par.szerokosc ?? 1280, H = par.wysokosc ?? 720;
  const canvas = document.getElementById("c");
  canvas.width = W; canvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setSize(W, H, false);
  const scena = new THREE.Scene();
  scena.background = new THREE.Color(par.tlo ?? "#0b0a1f");
  const kamera = new THREE.PerspectiveCamera(45, W / H, 0.1, 100);
  const kompozytor = new EffectComposer(renderer);
  kompozytor.addPass(new RenderPass(scena, kamera));
  kompozytor.addPass(new EffectPass(kamera,
    new BloomEffect({ intensity: par.poswiata ?? 1.6, luminanceThreshold: 0.2, mipmapBlur: true }),
    new VignetteEffect({ darkness: 0.6 })));
  return { THREE, canvas, scena, kamera, kompozytor, sekundy, fps, W, H };
}

function naBase64(bajty) {
  let tekst = "";
  for (let i = 0; i < bajty.length; i += 0x8000) tekst += String.fromCharCode(...bajty.subarray(i, i + 0x8000));
  return btoa(tekst);
}

// klatka(t, i, n) rysuje klatkę i z n w chwili t sekund; zwraca obiekt dla scena-wideo: pliki, kodek, klatki, ms.
export async function nagraj({ canvas, klatka, sekundy, fps }) {
  const start = performance.now();
  const liczba = Math.round(sekundy * fps);
  klatka(0, 0, liczba);
  const kadr = canvas.toDataURL("image/png");
  const kodek = await getFirstEncodableVideoCodec(["avc", "vp9", "av1", "vp8"], { width: canvas.width, height: canvas.height });
  if (!kodek) return { blad: "brak kodera WebCodecs dla tego rozmiaru", pliki: { "kadr.png": kadr } };
  const mp4 = kodek === "avc" || kodek === "av1";
  const wyjscie = new Output({
    format: mp4 ? new Mp4OutputFormat({ fastStart: "in-memory" }) : new WebMOutputFormat(),
    target: new BufferTarget(),
  });
  const zrodlo = new CanvasSource(canvas, { codec: kodek, bitrate: QUALITY_HIGH });
  wyjscie.addVideoTrack(zrodlo, { frameRate: fps });
  await wyjscie.start();
  for (let i = 0; i < liczba; i++) {
    klatka(i / fps, i, liczba);
    await zrodlo.add(i / fps, 1 / fps);
  }
  await wyjscie.finalize();
  const nazwa = "scena." + (mp4 ? "mp4" : "webm");
  return {
    pliki: { [nazwa]: naBase64(new Uint8Array(wyjscie.target.buffer)), "kadr.png": kadr },
    kodek, klatki: liczba, szerokosc: canvas.width, wysokosc: canvas.height, ms: Math.round(performance.now() - start),
  };
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `scena-wideo` · danaco-id-1168 · plik `assets/nagranie.js`
