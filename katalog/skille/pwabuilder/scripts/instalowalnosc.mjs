#!/usr/bin/env node
// skill: pwabuilder
// danaco-id: danaco-id-1099
// program: pwabuilder
// plik: scripts/instalowalnosc.mjs
// Sprawdza w prawdziwej przeglądarce, czy zbudowana PWA spełnia wymagania instalowalności i rejestruje service worker.
// Użycie: instalowalnosc.mjs KATALOG_DIST
// Skrypt sam uruchamia serwer plików i Chrome bez okna na wolnych portach, pyta o błędy instalowalności (Page.getInstallabilityErrors)
// i o liczbę zarejestrowanych service workerów, a na końcu zamyka oba procesy. Kod wyjścia 1, gdy są błędy.
import { spawn } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import net from "node:net";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const katalog = resolve(process.argv[2] ?? "");
if (!process.argv[2]) {
  console.error("użycie: instalowalnosc.mjs KATALOG_DIST");
  process.exit(2);
}

function wolnyPort() {
  return new Promise((rozwiaz, odrzuc) => {
    const serwer = net.createServer();
    serwer.listen(0, "127.0.0.1", () => {
      const { port } = serwer.address();
      serwer.close(() => rozwiaz(port));
    });
    serwer.on("error", odrzuc);
  });
}

const czekaj = (ms) => new Promise((rozwiaz) => setTimeout(rozwiaz, ms));

async function poczekajNaAdres(adres) {
  for (let proba = 0; proba < 80; proba += 1) {
    try {
      const odpowiedz = await fetch(adres);
      if (odpowiedz.ok) return odpowiedz;
    } catch {
      // serwer jeszcze nie nasłuchuje
    }
    await czekaj(250);
  }
  throw new Error(`brak odpowiedzi z ${adres}`);
}

function polacz(adres) {
  return new Promise((rozwiaz, odrzuc) => {
    const gniazdo = new WebSocket(adres);
    let licznik = 0;
    const oczekujace = new Map();
    gniazdo.onerror = () => odrzuc(new Error("brak połączenia z przeglądarką"));
    gniazdo.onmessage = (zdarzenie) => {
      const wiadomosc = JSON.parse(zdarzenie.data);
      const wpis = oczekujace.get(wiadomosc.id);
      if (!wpis) return;
      oczekujace.delete(wiadomosc.id);
      if (wiadomosc.error) wpis.blad(new Error(wiadomosc.error.message));
      else wpis.ok(wiadomosc.result);
    };
    gniazdo.onopen = () =>
      rozwiaz({
        wyslij: (metoda, parametry = {}) =>
          new Promise((ok, blad) => {
            licznik += 1;
            oczekujace.set(licznik, { ok, blad });
            gniazdo.send(JSON.stringify({ id: licznik, method: metoda, params: parametry }));
          }),
        zamknij: () => gniazdo.close(),
      });
  });
}

const procesy = [];
const profil = mkdtempSync(join(tmpdir(), "pwa-profil-"));
let kod = 0;
try {
  const portWww = await wolnyPort();
  const portCdp = await wolnyPort();
  procesy.push(spawn("python3", ["-m", "http.server", String(portWww), "--bind", "127.0.0.1", "--directory", katalog], { stdio: "ignore" }));
  procesy.push(
    spawn(
      process.env.CHROME_PATH ?? "chrome",
      ["--headless=new", "--no-sandbox", `--remote-debugging-port=${portCdp}`, `--user-data-dir=${profil}`, "about:blank"],
      { stdio: "ignore", env: { ...process.env, DISPLAY: "" } },
    ),
  );
  await poczekajNaAdres(`http://127.0.0.1:${portWww}/index.html`);
  await poczekajNaAdres(`http://127.0.0.1:${portCdp}/json/version`);
  const karta = await (await fetch(`http://127.0.0.1:${portCdp}/json/new?${encodeURIComponent(`http://127.0.0.1:${portWww}/`)}`, { method: "PUT" })).json();
  const polaczenie = await polacz(karta.webSocketDebuggerUrl);
  await polaczenie.wyslij("Page.enable");
  await czekaj(3000);
  const blad = await polaczenie.wyslij("Page.getInstallabilityErrors");
  const worker = await polaczenie.wyslij("Runtime.evaluate", {
    expression: "navigator.serviceWorker.getRegistrations().then((lista) => lista.length)",
    awaitPromise: true,
    returnByValue: true,
  });
  const manifest = await polaczenie.wyslij("Page.getAppManifest");
  polaczenie.zamknij();
  const bledy = blad.installabilityErrors ?? [];
  console.log(`manifest: ${manifest.url ? manifest.url.replace(/^http:\/\/127\.0\.0\.1:\d+/, "") : "(brak)"}`);
  console.log(`zarejestrowane service workery: ${worker.result.value}`);
  console.log(`błędy instalowalności: ${bledy.length}`);
  for (const wpis of bledy) console.log(`  ${wpis.errorId} ${JSON.stringify(wpis.errorArguments)}`);
  if (bledy.length > 0 || worker.result.value < 1) kod = 1;
} catch (blad) {
  console.error(blad.message);
  kod = 1;
} finally {
  for (const proces of procesy) proces.kill();
  rmSync(profil, { recursive: true, force: true });
}
process.exit(kod);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `pwabuilder` · danaco-id-1099 · plik `scripts/instalowalnosc.mjs`
