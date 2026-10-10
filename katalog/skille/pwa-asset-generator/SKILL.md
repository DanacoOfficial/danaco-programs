---
name: pwa-asset-generator
description: "Generuje z jednego znaku SVG lub PNG komplet zasobów aplikacji PWA (pwa-asset-generator 8.1.7, Chrome bez okna): ikony manifestu 192 i 512 deklarowane jako any i maskable, apple-touch-icon 180, favicon 196, kafelki Windows i ekrany startowe iOS dla wszystkich modeli iPhone i iPad, jasne albo ciemne, i od razu dopisuje je do manifest.json oraz index.html. Używaj zawsze, gdy aplikacja webowa lub PWA potrzebuje ikon instalacyjnych, ekranów startowych iOS, wpisów icons w manifeście albo ikony maskowalnej ze strefą bezpieczną dla Androida, także gdy użytkownik nie wymienia programu. Favicon.ico z manifestem bez przeglądarki robi favicons, pojedynczy PNG ze znaku resvg, ikony aplikacji Android i iOS projektu Capacitor capacitor-assets."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, Chrome headless, plik źródłowy lokalny bez sieci; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0596
  program: pwa-asset-generator
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "8.1.7"
---

# pwa-asset-generator — ikony i ekrany startowe PWA

Program wstawia znak na stronę w Chrome bez okna z zadanym tłem i marginesem, robi zrzuty w każdym
wymaganym rozmiarze i dopisuje wpisy do `manifest.json` (`icons`) i `index.html` (`<link>`, `<meta>`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pwa-asset-generator` → nakładka `/danaco-nexus/danaco-programs/bin/pwa-asset-generator` (Node, Chrome z katalogu programów) |
| wersja | 8.1.7 |
| czas | ikony około 2 s, 23 ekrany startowe około 9 s, pełny komplet 49 plików kilka sekund |
| kody wyjścia | 0 sukces; 1 gdy `-m` lub `-i` wskazuje nieistniejący plik (obrazy mimo to powstają) |

Uruchamiaj z `env -u DISPLAY` i `timeout`: z odziedziczonym współdzielonym `DISPLAY` Chrome potrafi
zawiesić się na `Page.captureScreenshot timed out`.

Kiedy co innego: `favicon.ico` wielorozmiarowy i manifest bez przeglądarki — `favicons`; jeden PNG
ze znaku — `resvg`; ikony i ekrany startowe projektu Capacitor (Android, iOS) — `capacitor-assets`;
optymalizacja wygenerowanych PNG — `oxipng`.

## Opcje

| Opcja | Działanie |
|---|---|
| `-c`, `--icon-only` | tylko ikony (bez kilkudziesięciu ekranów startowych) |
| `-h`, `--splash-only`; `-r` / `-l` | tylko ekrany startowe; tylko pion / poziom |
| `-d`, `--dark-mode` | ekrany startowe w wariancie ciemnym (**zamiast** jasnych — dla obu uruchom dwa razy) |
| `-f`, `-w` | favicon 196 i kafelki Windows |
| `-t png\|jpg`, `-q` | format; domyślnie JPG (bez przezroczystości) poza ikonami manifestu |
| `-b kolor`, `-p margines` | tło CSS i margines wokół znaku (domyślnie `10%`) |
| `-o false` | przezroczyste tło (tylko z `-t png`) |
| `-e false` | ikony bez deklaracji `maskable` |
| `-m manifest.json`, `-i index.html` | pliki do uzupełnienia — muszą istnieć |
| `-v ścieżka`, `-a prefiks` | ścieżka publiczna obrazów we wpisach (`--path-override`) albo prefiks (`--path`) |
| `--log false` | bez dziennika kroków |

## Przepisy

### 1. Ikony z faviconem, wpisane do manifestu i HTML

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="20" fill="#6d5ce8"/><circle cx="50" cy="50" r="25" fill="#fff"/></svg>' > znak.svg
echo '{"name":"Aplikacja","short_name":"Apl","icons":[]}' > manifest.json
printf '<!doctype html><html><head><title>Aplikacja</title></head><body></body></html>' > index.html
env -u DISPLAY timeout 120 pwa-asset-generator znak.svg ikony --icon-only --favicon --type png --background "#12112a" --padding "20%" -m manifest.json -i index.html --path-override /ikony --log false
ls ikony
grep -c '"purpose": "maskable"' manifest.json
grep -o 'href="/ikony/apple-icon-180.png"' index.html
# oczekiwane: manifest-icon-512.maskable.png
# oczekiwane: favicon-196.png
# oczekiwane: 2
# oczekiwane: href="/ikony/apple-icon-180.png"
```

Ten sam plik `manifest-icon-*.maskable.png` trafia do manifestu dwa razy: jako `any` i jako `maskable`.

### 2. Strefa bezpieczna ikony maskowalnej i kolor tła

Android przycina ikonę maskowalną do koła o promieniu 40% boku. Przy domyślnym marginesie 10%
około jednej czwartej kwadratowego logo wypada poza koło; przy `--padding "20%"` — poniżej 1%.
Narożnik ikony ma kolor z `--background`.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="#6d5ce8"/></svg>' > znak.svg
env -u DISPLAY timeout 120 pwa-asset-generator znak.svg ikony --icon-only --type png --background "#12112a" --padding "20%" --log false
magick identify -format '%[pixel:p{2,2}] %wx%h\n' ikony/manifest-icon-192.maskable.png
# oczekiwane: srgb(18,17,42) 192x192
```

### 3. Ekrany startowe iOS w trybie ciemnym

`--dark-mode` daje wyłącznie warianty ciemne z `media="(prefers-color-scheme: dark)"`; jasne
wygeneruj drugim wywołaniem do tego samego katalogu.

```bash przepis
# limit: 300
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="#6d5ce8"/></svg>' > znak.svg
env -u DISPLAY timeout 240 pwa-asset-generator znak.svg splash --splash-only --portrait-only --dark-mode --background "#0B0D14" --type png --log false > /dev/null
echo "ciemnych: $(ls splash | grep -c dark), jasnych: $(ls splash | grep -vc dark || true)"
ls splash | grep -c '^apple-splash-dark-1170-2532.png$'
# oczekiwane: ciemnych: 23, jasnych: 0
# oczekiwane: 1
```

### 4. Brak pliku manifestu: obrazy są, kod 1

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40"/></svg>' > znak.svg
kod=0; env -u DISPLAY timeout 120 pwa-asset-generator znak.svg x --icon-only -m brak.json --log false > log.txt 2>&1 || kod=$?
grep -o 'Cannot write to manifest json file brak.json' log.txt | sed -n 1p
echo "kod: $kod, obrazów: $(ls x | wc -l)"
# oczekiwane: Cannot write to manifest json file brak.json
# oczekiwane: kod: 1, obrazów: 3
```

Utwórz wcześniej minimalny manifest (`{"name":"…","icons":[]}`) — program dopisuje pole `icons`.

## Kontrola wyniku

- Rozmiary: `magick identify ikony/*.png` — 192×192 i 512×512 w manifeście, 180×180 apple-touch.
- Strefa bezpieczna: obejrzyj 512 z nałożonym kołem o promieniu 0,4 boku albo policz piksele znaku
  poza nim (powinno być poniżej 1%).
- Audyt instalowalności: `lighthouse` (kategoria PWA) po wdrożeniu manifestu.
- Pełny komplet (49 plików) przekracza limit 40 plików wyniku narzędzia `uruchom` — pakuj katalog
  do archiwum albo generuj osobno ikony i ekrany startowe.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Page.captureScreenshot timed out` albo zawieszenie | Chrome i współdzielony `DISPLAY` | `env -u DISPLAY`, `timeout`, ponów |
| kilkadziesiąt ekranów zamiast 4 ikon | brak `--icon-only` | `--icon-only` |
| ikony bez przezroczystości | domyślny JPG i nieprzezroczyste płótno | `--type png --opaque false` |
| obcięte narożniki logo na Androidzie | margines 10% przy ikonie maskowalnej | `--padding "20%"` albo `--maskable false` dla wariantu bez marginesu |
| ścieżki `ikony/…` zamiast `/assets/…` we wpisach | ścieżka z wywołania | `--path-override /assets` |
| kod 1 `Cannot write to …` | `-m` lub `-i` wskazuje brakujący plik | utwórz plik przed wywołaniem |
| brak jasnych ekranów | `--dark-mode` zastępuje warianty | dwa wywołania |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pwa-asset-generator` · danaco-id-0596 · plik `SKILL.md`
