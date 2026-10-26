---
skill: pwabuilder
danaco-id: danaco-id-1099
program: pwabuilder
plik: references/manifest-i-instalowalnosc.md
temat: "Manifest PWA, ikony, service worker i wymagania instalowalności sprawdzane w przeglądarce"
---

# Manifest i instalowalność

## Kiedy czytać ten plik

Gdy dostosowujesz manifest, aplikacja nie proponuje instalacji albo `scripts/instalowalnosc.mjs` zgłasza błędy.

## Pola manifestu

| Pole | Zasada |
|---|---|
| `name` | pełna nazwa pod ikoną i na ekranie startowym |
| `short_name` | do ok. 12 znaków; dłuższa bywa przycinana pod ikoną |
| `start_url` | adres otwierany po uruchomieniu; zwykle `/`, z parametrem źródła (`/?zrodlo=pwa`) do analityki |
| `scope` | obszar aplikacji; nawigacja poza nim otwiera zwykłą przeglądarkę |
| `display` | `standalone` (bez paska adresu), `minimal-ui`, `fullscreen`; z `browser` aplikacja nie jest instalowalna jako samodzielna |
| `theme_color`, `background_color` | pasek systemowy i ekran startowy; kolory z identyfikacji, nie domyślne `#E1477E` szablonu |
| `lang`, `description` | język i opis do sklepów oraz okna instalacji |
| `icons` | co najmniej 192×192 i 512×512 jako istniejące pliki; osobna ikona `purpose: maskable` z marginesem bezpiecznym |
| `screenshots` | do okna instalacji (Chrome na Androidzie); zgodne z rozmiarami z manifestu |
| `shortcuts` | skróty na ikonie; usuń przykładowy „Open About” z szablonu |

Wzór polskiego manifestu: `assets/manifest-wzor.json.szablon` (wiersze zaczynające się od `#` to nagłówek paczki, usuń je przy kopiowaniu).

## Wymagania instalowalności (Chrome)

- Adres w `https://` albo `http://localhost` i `http://127.0.0.1`.
- Manifest z `name` lub `short_name`, `start_url`, `display` innym niż `browser`, ikonami co najmniej 144 px i (praktycznie) 192 oraz 512 px.
- Zarejestrowany service worker.

## Kontrola w przeglądarce

`node scripts/instalowalnosc.mjs dist` uruchamia serwer plików i Chrome bez okna, czeka 3 s na rejestrację i wypisuje manifest, liczbę service workerów oraz wynik `Page.getInstallabilityErrors`. Zmierzone na projekcie z szablonu `default`: 0 błędów, 1 service worker. Po usunięciu `manifest.json` skrypt zgłasza sześć błędów:

```
manifest-parsing-or-network-error
start-url-not-valid
manifest-missing-name-or-short-name
manifest-display-not-supported
manifest-missing-suitable-icon [{"name":"minimum-icon-size-in-pixels","value":"144"}]
no-acceptable-icon
```

Identyfikatory błędów wskazują brakujące pole. `scripts/sprawdz-pwa.py dist` robi kontrolę plików bez przeglądarki: manifest, ikony jako pliki, `sw.js`, `link rel="manifest"` i rejestrację w `index.html`.

## Service worker

Szablon `default` używa strategii `injectManifest`: `public/sw.js` jest szablonem, a `vite-plugin-pwa` wstawia do `dist/sw.js` listę plików do pamięci podręcznej (w teście 32 pozycje, 3,1 MB). Po każdej zmianie plików statycznych zbuduj ponownie, bo lista jest generowana przy budowie. Zmiana `sw.js` dociera do użytkowników dopiero po zamknięciu wszystkich kart aplikacji albo po wywołaniu `skipWaiting`; w testach ręcznych usuń rejestrację w DevTools.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak propozycji instalacji | adres `http://` poza localhost, brak ikon 192/512, brak service workera | `instalowalnosc.mjs` wskaże pole |
| stara wersja po wdrożeniu | service worker serwuje z pamięci podręcznej | nowa budowa, zamknięcie kart, `skipWaiting` |
| ikona przycięta na Androidzie | brak ikony `maskable` z marginesem | osobna ikona maskable, motyw wypełnia tło |
| `manifest-display-not-supported` | `display: browser` albo brak pola | `standalone` |
| service worker nie rejestruje się lokalnie | `index.html` nie wywołuje `register` albo `sw.js` pod złym adresem | `sprawdz-pwa.py`, adres w `index.html` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwabuilder` · danaco-id-1099 · plik `references/manifest-i-instalowalnosc.md`
