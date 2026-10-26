---
skill: pwabuilder
danaco-id: danaco-id-1099
program: pwabuilder
plik: references/szablony-i-wersje.md
temat: "Szablony PWA Starter: default jest aktualny, basic przestarzały; wersje zależności i wynik budowy zmierzone"
---

# Szablony i wersje

## Kiedy czytać ten plik

Przed `pwabuilder create`: wybór szablonu, ocena wieku zależności projektu zakładanego wcześniej i decyzja, czy podnosić wersje.

## Co to jest za program

`pwabuilder` (polecenie `pwa`, CLI 0.0.17) ma trzy polecenia: `create` pobiera szablon z GitHuba i instaluje zależności, `build` wykonuje `tsc && vite build` w katalogu projektu, `start` uruchamia serwer deweloperski Vite. Szablonów nie ma lokalnie: każde `create` pobiera aktualną zawartość repozytorium szablonów (sieć: GitHub i rejestr npm). Pakiet MSIX do Microsoft Store tworzy tylko serwis pwabuilder.com, a pakiet Android (Google Play) program `bubblewrap`.

## Zmierzone zawartości szablonów (10.10.2026)

| Cecha | `default` | `basic` |
|---|---|---|
| Vite | 8.1.3 | 2.9.0 |
| TypeScript | 7.0.2 | 4.6 |
| Lit | 3.3.3 | 2.3 |
| Router | własny, strony w `src/pages` | `@vaadin/router` 1.7 |
| Interfejs | Web Awesome 3.10 | komponenty własne |
| Service worker | `public/sw.js` z Workbox 7.4 przez `vite-plugin-pwa` 1.3 (`injectManifest`) | prosty `public/sw.js` |
| `npm audit` po `create` | ustalenia w zależnościach pośrednich, usuwane przez `npm audit fix` do 0 | ustalenia wynikające ze starego Vite i TypeScript |
| rozmiar `node_modules` | 215 MB | 88 MB |
| budowa | ok. 2,5 s, 32 pliki w precache (3,1 MB) | ok. 2,6 s |

Wniosek: `default` zawiera aktualne wersje i buduje się bez zmian, `basic` stoi na wydaniach sprzed kilku wersji głównych. Używaj `default`. `basic` zamieniony na nowe zależności wymaga zmian w `tsconfig.json` (`moduleResolution` `bundler`, `noEmit`, typy `vite/client`), dlatego nie warto go podnosić, gdy `default` jest dostępny.

Szablon `whisper` (transformers.js i Whisper w przeglądarce) wymaga pobierania modeli w przeglądarce i nie był uruchamiany w tej paczce.

## Zachowanie CLI, które trzeba znać

- `create` kończy się kodem 0 także wtedy, gdy nic nie zrobił: przy nazwie z odstępem lub polskim znakiem, przy istniejącym katalogu i przy nieznanym szablonie (ten ostatni drukuje listę szablonów, dwa pierwsze nie wypisują niczego). Zawsze sprawdzaj, czy powstał `NAZWA/package.json`. `scripts/nowy-projekt.sh` robi to za Ciebie. Od 12.10.2026 nakładka `bin/pwabuilder` zwraca w tych przypadkach kod 1 z komunikatem (sprawdza `package.json` projektu); samo CLI `pwa` nadal milczy.
- Nazwa projektu to litery, cyfry, `-` i `_`.
- `build` poza katalogiem projektu drukuje `Cannot execute build because the current working directory is not a valid PWA Starter template`, także z kodem 0.
- `create` zapisuje plik konfiguracji w katalogu domowym; nakładka serwera przestawia go na katalog konta, więc zamknięty `~` nie przeszkadza.
- Projekt zajmuje 215 MB po instalacji: przed przekazaniem wyniku usuń `node_modules`, zostaw `dist/` i źródła.

## Co zmienić po `create` (szablon jest przykładem, nie produktem)

1. `public/manifest.json`: nazwa, krótka nazwa, opis, kolory, język, ikony (`scripts/ustaw-manifest.py`).
2. Ikony i zrzuty ekranu w `public/assets/icons` i `screenshots`: szablon dostarcza przykładowe ikony; generuj własne programem `pwa-asset-generator`.
3. `public/sw.js`: szablon ładuje bibliotekę Workbox z adresu CDN (`importScripts` z `storage.googleapis.com`) i zawiera przykładowy kod widżetów. Dla aplikacji, która ma działać bez dostępu do tego adresu, zastąp import lokalnym pakietem `workbox-precaching` z zależności projektu.
4. Przykładowe skróty, widżety i kategorie w manifeście: `ustaw-manifest.py --bez-przykladow`.
5. Strony `src/pages` i komponenty: przykładowa treść „Welcome” zastąp właściwą.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwabuilder` · danaco-id-1099 · plik `references/szablony-i-wersje.md`
