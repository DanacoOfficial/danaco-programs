// skill: caddy
// danaco-id: danaco-id-0254
// program: caddy
// plik: assets/klient-ws.mjs
//
// Klient WebSocket do prób: wysyła jeden komunikat binarny i wypisuje odpowiedź (zaplecze websockify z echem).
// Użycie: node klient-ws.mjs ws://127.0.0.1:21393/ws
const adres = process.argv[2];
if (!adres) {
  console.error("użycie: node klient-ws.mjs ADRES_WS");
  process.exit(2);
}

const start = Date.now();
const gniazdo = new WebSocket(adres, "binary");
gniazdo.onopen = () => gniazdo.send(Buffer.from("ping-ws\n"));
gniazdo.onmessage = async (zdarzenie) => {
  const tresc = Buffer.from(await zdarzenie.data.arrayBuffer()).toString().trim();
  console.log(`echo: ${tresc} po ${Date.now() - start} ms`);
  process.exit(0);
};
gniazdo.onerror = () => {
  console.error("błąd połączenia WebSocket");
  process.exit(1);
};
setTimeout(() => {
  console.error("brak odpowiedzi w 4 s");
  process.exit(1);
}, 4000);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `caddy` · danaco-id-0254 · plik `assets/klient-ws.mjs`
