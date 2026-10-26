---
skill: chrome-debug
danaco-id: danaco-id-1066
program: chrome-debug
plik: references/podlaczanie-narzedzi.md
temat: "Podłączanie lighthouse, puppeteer, browser-use i własnych skryptów do działającej przeglądarki z portem CDP"
---

# Podłączanie narzędzi

## Kiedy czytać ten plik

Gdy narzędzie ma użyć Chrome uruchomionego przez `chrome-debug`, gdy kilka narzędzi dzieli jedną przeglądarkę albo gdy połączenie kończy się `connection refused`, `ECONNREFUSED` lub pustą listą kart.

## Adresy, których używają narzędzia

| Adres | Znaczenie |
|---|---|
| `http://127.0.0.1:PORT/json/version` | wersja przeglądarki i `webSocketDebuggerUrl` całej przeglądarki |
| `http://127.0.0.1:PORT/json/list` | karty (`type: page`), każda z własnym `webSocketDebuggerUrl` |
| `PUT http://127.0.0.1:PORT/json/new?URL` | nowa karta z adresem; zwykłe `GET` w nowszych wersjach Chrome jest odrzucane |
| `ws://127.0.0.1:PORT/devtools/browser/ID` | kanał całej przeglądarki (tworzenie kart, kontekstów) |

Port jest nasłuchiwany tylko na `127.0.0.1`. Narzędzie z innego serwera wymaga tunelu SSH, nie otwierania portu na zewnątrz.

## Lighthouse

`lighthouse URL --port=PORT` używa istniejącej przeglądarki: sam otwiera i zamyka kartę, a Chrome zostaje. Wynik pomiaru zależy od stanu przeglądarki (pamięć podręczna, rozszerzenia), więc do porównań wydajności użyj świeżego Chrome na każdy audyt. Zakres i progi audytów opisuje program `lighthouse`.

## puppeteer-core

`puppeteer.connect({ browserURL: "http://127.0.0.1:PORT" })` zamiast `launch()`. Kończ `browser.disconnect()`, nie `browser.close()`: `close()` zamyka przeglądarkę wszystkim klientom. Wzór: `scripts/puppeteer-podlacz.cjs`, uruchamiany przez `puppeteer-node`.

## browser-use

`BU_CDP_URL=http://127.0.0.1:PORT browser-use` łączy demona z tą przeglądarką; ustaw też własne `BU_NAME`, żeby demon nie kolidował z cudzym. Zachowanie karty, pomocniki i zamykanie demona opisuje program `browser-use`.

## Własny klient CDP

`scripts/cdp.mjs` łączy się z kartą przez WebSocket wbudowany w Node. Przy własnym kodzie pamiętaj o trzech zasadach protokołu: każda wiadomość ma rosnący `id`, odpowiedź wraca z tym `id`, a zdarzenia (bez `id`) przychodzą po włączeniu domeny (`Page.enable`, `Network.enable`).

## Kilku klientów naraz

Chrome przyjmuje wiele połączeń do różnych kart i do tej samej karty. Dwa klienty piszące do jednej karty (nawigacja, kliknięcia) wchodzą sobie w drogę, dlatego każdemu daj własną kartę (`cdp.mjs karta`, `browser.newPage()`). Emulacja (`Emulation.*`) bywa związana z połączeniem, które ją ustawiło, a bywa trwała na karcie; szczegóły w `protokol-cdp.md`.

## Diagnoza połączenia

1. `curl -s http://127.0.0.1:PORT/json/version` — brak odpowiedzi oznacza zły port albo zamkniętą przeglądarkę.
2. `ss -ltnp | grep PORT` — nasłuch na `127.0.0.1`, nie `::1` ani innym adresie.
3. `cdp-chrome.sh start` zakończony `nie wystawił portu CDP` — długi `$TMPDIR` albo zajęty port; przeczytaj wskazany dziennik.
4. Narzędzie pisze o porcie 9222 — przekaż port jawnie albo ustaw zmienną narzędzia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chrome-debug` · danaco-id-1066 · plik `references/podlaczanie-narzedzi.md`
