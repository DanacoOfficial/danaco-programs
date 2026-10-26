---
skill: chrome-debug
danaco-id: danaco-id-1066
program: chrome-debug
plik: references/protokol-cdp.md
temat: "Domeny i metody DevTools Protocol przydatne w pracy: nawigacja, emulacja, sieć, wejście, DOM"
---

# Protokół DevTools

## Kiedy czytać ten plik

Gdy piszesz własne wywołania przez `scripts/cdp.mjs metoda PORT NAZWA [JSON]` albo `seria`, albo własny klient i potrzebujesz właściwej metody. Pełna specyfikacja jest w dokumentacji DevTools Protocol; tu są metody, których użycie sprawdzono lub które są stałym rdzeniem protokołu.

## Najczęstsze metody

| Cel | Metoda | Parametry |
|---|---|---|
| przejście na adres | `Page.navigate` | `url` |
| przeładowanie | `Page.reload` | `ignoreCache` |
| wykonanie JS | `Runtime.evaluate` | `expression`, `returnByValue`, `awaitPromise` |
| zrzut karty | `Page.captureScreenshot` | `format`, `clip`, `captureBeyondViewport` |
| druk do PDF | `Page.printToPDF` | `landscape`, `printBackground`, `paperWidth`, `paperHeight` |
| wysunięcie karty | `Page.bringToFront` | brak |
| rozmiar i telefon | `Emulation.setDeviceMetricsOverride` | `width`, `height`, `deviceScaleFactor`, `mobile` |
| tryb ciemny i media | `Emulation.setEmulatedMedia` | `features: [{name: "prefers-color-scheme", value: "dark"}]` |
| agent użytkownika | `Emulation.setUserAgentOverride` | `userAgent` |
| łącze | `Network.emulateNetworkConditions` | `offline`, `latency`, `downloadThroughput`, `uploadThroughput` |
| blokowanie żądań | `Network.setBlockedURLs` | `urls` |
| ciasteczka | `Network.setCookie`, `Network.getCookies` | `name`, `value`, `url` |
| kliknięcie | `Input.dispatchMouseEvent` | `type` (`mousePressed`, `mouseReleased`), `x`, `y`, `button`, `clickCount` |
| wpisanie tekstu | `Input.insertText` | `text` |
| drzewo dostępności | `Accessibility.getFullAXTree` | brak; wynik liczy tysiące węzłów, filtruj przed wypisaniem |
| geometria elementu | `DOM.getBoxModel` | `backendNodeId` |
| lista kart | `Target.getTargets` | brak |

## Zasady użycia

- `Runtime.evaluate` z `returnByValue: true` zwraca wartość, bez niej uchwyt do obiektu. `cdp.mjs ewaluuj` ustawia obie opcje potrzebne do odczytu.
- Domeny z zdarzeniami (`Network`, `Page`, `Log`) trzeba włączyć (`Network.enable`) w tym samym połączeniu, które nasłuchuje.
- Współrzędne `Input.dispatchMouseEvent` są w pikselach CSS widoku, więc najpierw przewiń element do widoku, potem oblicz środek z `getBoundingClientRect`.
- Emulacja zachowuje się różnie po rozłączeniu klienta (zmierzone w Chrome 153): `Emulation.setDeviceMetricsOverride` pozostaje na karcie, a `Emulation.clearDeviceMetricsOverride` z nowego połączenia jej nie cofa; `Emulation.setEmulatedMedia` z jednego połączenia nie jest widoczna w następnym. Dlatego emulację i pomiar wykonuj w jednym połączeniu poleceniem `cdp.mjs seria`, a do powrotu do stanu wyjściowego zamknij kartę i otwórz nową.
- Nieznana metoda zwraca błąd `'Domena.metoda' wasn't found`, a `cdp.mjs` kończy się kodem 1.

## Sprawdzone wywołania (10.10.2026, Chrome 153)

```bash
node scripts/cdp.mjs metoda PORT Emulation.setDeviceMetricsOverride '{"width":390,"height":844,"deviceScaleFactor":2,"mobile":true}'
node scripts/cdp.mjs ewaluuj PORT 'innerWidth'
# 390
node scripts/cdp.mjs metoda PORT Browser.getVersion
node scripts/cdp.mjs seria PORT '[["Emulation.setEmulatedMedia",{"features":[{"name":"prefers-color-scheme","value":"dark"}]}],["Runtime.evaluate",{"expression":"matchMedia(\"(prefers-color-scheme: dark)\").matches","returnByValue":true}]]'
# [{},{"result":{"type":"boolean","value":true}}]
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `chrome-debug` · danaco-id-1066 · plik `references/protokol-cdp.md`
