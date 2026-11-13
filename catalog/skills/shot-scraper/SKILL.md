---
name: shot-scraper
description: "Robi zrzuty stron i ich fragmentów po selektorze CSS w Chromium (shot-scraper 1.12, Playwright): PNG i JPEG, retina, cała strona albo zadana wysokość, serie wielu zrzutów z pliku YAML, PDF strony, HTML po renderze JavaScript, wynik wyrażenia JS i drzewo dostępności. Używaj zawsze, gdy zadanie brzmi: zrób zrzut strony albo sekcji, zrzuty w kilku szerokościach, porównaj wygląd przed i po zmianie, zapisz stronę do PDF, wyciągnij wartość z wyrenderowanej strony, także gdy użytkownik nie wymienia shot-scraper."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1103
  program: shot-scraper
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "1.12"
---

# shot-scraper — zrzuty, PDF i dane ze stron

shot-scraper (Simon Willison) to jedno polecenie na typowe zadania przeglądarki bez pisania skryptu
Playwright. Nakładka `/danaco-nexus/danaco-programs/bin/shot-scraper` uruchamia środowisko
`web/shot-scraper` i ustawia `PLAYWRIGHT_BROWSERS_PATH` na przeglądarki z `web/playwright`.
Zrzut lokalnej strony z uruchomieniem Chromium trwa poniżej sekundy.

| Podpolecenie | Działanie |
|---|---|
| `shot URL` (domyślne) | zrzut całej strony albo elementu `-s` |
| `multi plik.yml` | seria zrzutów w jednej przeglądarce, z własnym serwerem |
| `pdf URL` | PDF ze stylami druku |
| `javascript URL WYRAŻENIE` | wynik wyrażenia jako JSON (czeka na Promise) |
| `html URL` | HTML po wykonaniu skryptów |
| `accessibility URL`, `har URL` | drzewo dostępności, zapis ruchu sieciowego |
| `video plik.yml` | nagranie WebM według scenariusza YAML |

## Kiedy shot-scraper, a kiedy inny program

- **shot-scraper** — zrzut, seria zrzutów, PDF, pojedyncza wartość z wyrenderowanej strony.
- **playwright-mcp**, **puppeteer-node** — scenariusz z warunkami (zaloguj, kliknij, sprawdź).
- **chrome** — szybki zrzut albo PDF bez Pythona, `--dump-dom`; mniej opcji kadrowania.
- **single-file** — zapis całej strony do jednego pliku HTML.
- **odiff**, **backstop** — porównanie zrzutów i raport regresji wizualnej.

## Zasady pracy

1. **Zrzut ma być powtarzalny.** Czas, animacje i treść dociągana skryptem sprawiają, że dwa zrzuty
   tej samej wersji strony się różnią. Do porównań wstrzyknij `--js-file assets/stabilizuj.js`
   i czekaj na stan (`--wait-for "wyrażenie"`), nie na liczbę milisekund (`--wait`).
2. **Elementy: `-s SELEKTOR`, opcjonalnie `--padding`.** Selektor, który nic nie znajduje, kończy
   się błędem `getBoundingClientRect` i kodem 1 — sprawdź go najpierw w `shot-scraper javascript`.
3. **Serie zawsze z `--fail` albo `--skip`.** Bez tego strona 404 trafia na obrazek jak każda inna.
4. **Więcej niż dwa, trzy zrzuty: `multi`.** Jedna przeglądarka zamiast startu przy każdym
   adresie; serwer w pliku YAML zawsze z `exec`, inaczej zostaje po serii i trzyma port.
5. **Szerokości:** telefon 390, tablet 768, komputer 1280–1440; `--retina` podwaja rozdzielczość.

## Przepisy

Wszystkie przepisy serwują stronę próbną `assets/strona-proba.html` lokalnym serwerem.

Zrzut sekcji w zwykłej i podwójnej gęstości, błąd HTTP z `--fail`:

```bash przepis
# opcja-spoza-pomocy: --silent — shot-scraper shot --help i shot-scraper multi --help
# opcja-spoza-pomocy: --retina — shot-scraper shot --help i shot-scraper multi --help
# opcja-spoza-pomocy: --fail — shot-scraper shot --help i shot-scraper multi --help
mkdir www && cp "$SKILL_DIR/assets/strona-proba.html" www/index.html
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
python3 -m http.server "$P" --bind 127.0.0.1 --directory www >/dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER' EXIT; sleep 1
shot-scraper "http://127.0.0.1:$P/" -s .hero -o hero.png --silent
shot-scraper "http://127.0.0.1:$P/" -s .hero --retina -o hero-2x.png --silent
python3 -c 'import struct; [print(p, *struct.unpack(">II", open(p, "rb").read(24)[16:24])) for p in ("hero.png", "hero-2x.png")]'
shot-scraper "http://127.0.0.1:$P/nie-ma.html" -o x.png --fail 2>&1 || echo "kod $?"
# oczekiwane: hero.png 1280 301
# oczekiwane: hero-2x.png 2560 602
# oczekiwane: 404 error for
# oczekiwane: kod 1
```

Zrzut powtarzalny: bez stabilizacji pliki się różnią, ze skryptem i czekaniem na stan są identyczne:

```bash przepis
# opcja-spoza-pomocy: --silent — shot-scraper shot --help i shot-scraper multi --help
mkdir www && cp "$SKILL_DIR/assets/strona-proba.html" www/index.html
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
python3 -m http.server "$P" --bind 127.0.0.1 --directory www >/dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER' EXIT; sleep 1
shot-scraper "http://127.0.0.1:$P/" -o a1.png --silent; shot-scraper "http://127.0.0.1:$P/" -o a2.png --silent
cmp -s a1.png a2.png && echo "surowe: identyczne" || echo "surowe: różne"
for n in 1 2; do shot-scraper "http://127.0.0.1:$P/" -o b$n.png --silent --js-file "$SKILL_DIR/assets/stabilizuj.js" --wait-for "document.querySelector('#pozno')"; done
cmp -s b1.png b2.png && echo "stabilne: identyczne"
# oczekiwane: surowe: różne
# oczekiwane: stabilne: identyczne
```

Seria z YAML (`assets/zestaw.yml`) z własnym serwerem `exec`, PDF A4 i wartość z JavaScriptu:

```bash przepis
# opcja-spoza-pomocy: --silent — shot-scraper shot --help i shot-scraper multi --help
# limit: 240
mkdir www && cp "$SKILL_DIR/assets/strona-proba.html" www/index.html
P=$(python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])')
sed "s/PORT/$P/g" "$SKILL_DIR/assets/zestaw.yml" > zestaw.yml
shot-scraper multi zestaw.yml --silent < /dev/null
ls telefon.png tablet.png karta.png
python3 -m http.server "$P" --bind 127.0.0.1 --directory www >/dev/null 2>&1 & SERWER=$!
trap 'kill $SERWER' EXIT; sleep 1
shot-scraper pdf "http://127.0.0.1:$P/" -o strona.pdf --format a4 --silent && head -c 5 strona.pdf; echo
shot-scraper javascript "http://127.0.0.1:$P/" "({tytul: document.title, karty: document.querySelectorAll('.karta').length})" > dane.json
python3 -c 'import json; d=json.load(open("dane.json")); print(d["tytul"], d["karty"])'
# oczekiwane: telefon.png
# oczekiwane: karta.png
# oczekiwane: %PDF-
# oczekiwane: Kawa i Spółka 2
```

## Opcje używane na co dzień

| Opcja | Działanie |
|---|---|
| `-o PLIK` | plik wyniku (`.png`, `.jpg` z `--quality`) |
| `-w/--width`, `-h/--height` | szerokość okna; wysokość zamiast całej strony |
| `-s SELEKTOR`, `--selector-all`, `--padding N` | kadr elementu, wszystkich pasujących, margines |
| `--retina` | podwójna gęstość pikseli |
| `-j KOD`, `--js-file PLIK` | JavaScript przed zrzutem |
| `--wait MS`, `--wait-for WYRAŻENIE`, `--timeout MS` | czekanie na czas albo stan |
| `--fail`, `--skip` | błąd HTTP: kod 1 albo pominięcie |
| `--silent`, `--log-console` | bez komunikatów; konsola strony na stderr |
| `-a stan.json`, `--auth-username`, `--auth-password` | sesja zapisana `shot-scraper auth`, Basic Auth |

Regresja wizualna z progami, PDF (tło, orientacja, style ekranowe), `html`, `accessibility`,
logowanie: `references/pdf-regression-data.md`.

## Pułapki

- Wynik `javascript` to JSON z ucieczką polskich znaków (`ó`); dekoduj go `json.load` albo `jq -r`.
- `return` na najwyższym poziomie wyrażenia to błąd składni — owiń kod w `(() => { …; return x; })()`.
- Niespełnione `--wait-for` kończy się po `--timeout` błędem `Timeout … exceeded` i kodem 1.
- `--reduced-motion` pomaga tylko stronom obsługującym `prefers-reduced-motion`; pewniejszy jest
  skrypt stabilizujący.
- `stan.json` z `shot-scraper auth` to sesja klienta: prawa 600 i usunięcie po pracy.

## Weryfikacja wyniku

Wymiary pliku zgodne z szerokością (×2 przy `--retina`), dwa zrzuty tej samej wersji identyczne
(`cmp` albo `odiff` z wynikiem `Images are identical`), seria bez błędów HTTP dzięki `--fail`.

## Pliki paczki

- `assets/stabilizuj.js` — skrypt wyłączający animacje, banery cookie i dane zmienne; podawaj go
  w `--js-file` przy każdym zrzucie do porównań.
- `assets/zestaw.yml` — wzór serii `multi` (telefon, tablet, element) z serwerem `exec`; skopiuj
  i zamień `PORT` oraz adresy.
- `assets/strona-proba.html` — strona próbna z animacją, czasem i treścią dopisywaną po 1,5 s;
  użyj do sprawdzania opcji przed pracą na stronie klienta.
- `references/pdf-regression-data.md` — czytaj, gdy porównujesz wersje strony (progi `odiff`),
  tworzysz PDF, wyciągasz dane albo drzewo dostępności, pracujesz za logowaniem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shot-scraper` · danaco-id-1103 · plik `SKILL.md`
