#!/usr/bin/env node
// skill: chrome-debug
// danaco-id: danaco-id-1066
// program: chrome-debug
// plik: scripts/cdp.mjs
// Minimalny klient DevTools Protocol dla Chrome uruchomionego przez chrome-debug (bez bibliotek, WebSocket wbudowany w Node).
// Użycie:
//   cdp.mjs karta PORT URL              otwiera kartę, czeka na załadowanie i wypisuje jej tytuł
//   cdp.mjs ewaluuj PORT WYRAZENIE      wykonuje wyrażenie JavaScript w pierwszej karcie i wypisuje wynik jako JSON
//   cdp.mjs zrzut PORT PLIK.png         zapisuje zrzut pierwszej karty
//   cdp.mjs adresy PORT                 wypisuje adresy otwartych kart
//   cdp.mjs metoda PORT NAZWA [JSON]    wywołuje dowolną metodę protokołu (np. Emulation.setDeviceMetricsOverride) i wypisuje wynik
//   cdp.mjs seria PORT 'JSON'           wykonuje tablicę kroków [[metoda, parametry], ...] w jednym połączeniu i wypisuje wyniki
// Polecenia ewaluuj i zrzut działają na pierwszej karcie o adresie innym niż about:blank, a gdy takiej nie ma, na pierwszej karcie.
import { writeFileSync } from "node:fs";

const [polecenie, port, argument, parametrySurowe] = process.argv.slice(2);
if (!polecenie || !port) {
  console.error("użycie: cdp.mjs karta|ewaluuj|zrzut|adresy|metoda|seria PORT [argument]");
  process.exit(2);
}
const baza = `http://127.0.0.1:${port}`;

async function listaKart() {
  const odpowiedz = await fetch(`${baza}/json/list`);
  return (await odpowiedz.json()).filter((wpis) => wpis.type === "page");
}

function polacz(adres) {
  return new Promise((rozwiaz, odrzuc) => {
    const gniazdo = new WebSocket(adres);
    let licznik = 0;
    const oczekujace = new Map();
    const nasluch = [];
    gniazdo.onerror = () => odrzuc(new Error(`brak połączenia z ${adres}`));
    gniazdo.onmessage = (zdarzenie) => {
      const wiadomosc = JSON.parse(zdarzenie.data);
      if (wiadomosc.id && oczekujace.has(wiadomosc.id)) {
        const { ok, blad } = oczekujace.get(wiadomosc.id);
        oczekujace.delete(wiadomosc.id);
        if (wiadomosc.error) blad(new Error(wiadomosc.error.message));
        else ok(wiadomosc.result);
      } else {
        nasluch.forEach((funkcja) => funkcja(wiadomosc));
      }
    };
    gniazdo.onopen = () =>
      rozwiaz({
        wyslij: (metoda, parametry = {}) =>
          new Promise((ok, blad) => {
            licznik += 1;
            oczekujace.set(licznik, { ok, blad });
            gniazdo.send(JSON.stringify({ id: licznik, method: metoda, params: parametry }));
          }),
        nasluchuj: (funkcja) => nasluch.push(funkcja),
        zamknij: () => gniazdo.close(),
      });
  });
}

async function main() {
  if (polecenie === "adresy") {
    for (const karta of await listaKart()) console.log(karta.url);
    return;
  }
  if (polecenie === "karta") {
    const odpowiedz = await fetch(`${baza}/json/new?${encodeURIComponent(argument)}`, { method: "PUT" });
    const karta = await odpowiedz.json();
    const polaczenie = await polacz(karta.webSocketDebuggerUrl);
    await polaczenie.wyslij("Page.enable");
    for (let proba = 0; proba < 80; proba += 1) {
      const stan = await polaczenie.wyslij("Runtime.evaluate", { expression: "document.readyState" });
      if (stan.result.value === "complete") break;
      await new Promise((czekaj) => setTimeout(czekaj, 250));
    }
    const tytul = await polaczenie.wyslij("Runtime.evaluate", { expression: "document.title" });
    console.log(tytul.result.value);
    polaczenie.zamknij();
    return;
  }
  const karty = await listaKart();
  const cel = karty.find((karta) => karta.url !== "about:blank") ?? karty[0];
  if (!cel) {
    console.error("brak otwartej karty");
    process.exit(1);
  }
  const polaczenie = await polacz(cel.webSocketDebuggerUrl);
  if (polecenie === "ewaluuj") {
    const wynik = await polaczenie.wyslij("Runtime.evaluate", {
      expression: argument,
      returnByValue: true,
      awaitPromise: true,
    });
    console.log(JSON.stringify(wynik.result.value ?? null));
  } else if (polecenie === "metoda") {
    const wynik = await polaczenie.wyslij(argument, parametrySurowe ? JSON.parse(parametrySurowe) : {});
    console.log(JSON.stringify(wynik));
  } else if (polecenie === "seria") {
    const wyniki = [];
    for (const [nazwa, parametry] of JSON.parse(argument)) {
      wyniki.push(await polaczenie.wyslij(nazwa, parametry ?? {}));
    }
    console.log(JSON.stringify(wyniki));
  } else if (polecenie === "zrzut") {
    const wynik = await polaczenie.wyslij("Page.captureScreenshot", { format: "png" });
    writeFileSync(argument, Buffer.from(wynik.data, "base64"));
    console.log(`zapisano ${argument}`);
  } else {
    console.error(`nieznane polecenie: ${polecenie}`);
    process.exit(2);
  }
  polaczenie.zamknij();
}

main().catch((blad) => {
  console.error(blad.message);
  process.exit(1);
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `chrome-debug` · danaco-id-1066 · plik `scripts/cdp.mjs`
