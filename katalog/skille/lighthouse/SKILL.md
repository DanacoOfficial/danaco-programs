---
name: lighthouse
description: "Audytuje jedną stronę w Chrome for Testing bez okna (Lighthouse 13.4.1): wydajność i Core Web Vitals (LCP, FCP, TBT, CLS, Speed Index), dostępność, dobre praktyki, SEO i agentic-browsing; raporty HTML, JSON i CSV, profile telefonu i komputera, raport po polsku, zbieranie artefaktów raz i ocena wiele razy (-G, -A), nagłówki sesji, blokowanie skryptów, podłączenie do działającego Chrome. Używaj zawsze, gdy pada: audyt strony, Core Web Vitals, wynik Lighthouse, dlaczego strona wolno się ładuje, SEO i dostępność strony przed oddaniem klientowi — także gdy użytkownik nie wymienia Lighthouse. Cały serwis zbada unlighthouse, progi i historię w CI lhci."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie lighthouse; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1034
  program: lighthouse
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "13.4.1"
---

# lighthouse — audyt jednej strony

Lighthouse otwiera stronę w Chrome bez okna i ocenia ją w pięciu kategoriach (wynik 0–1 z listą
audytów i zaleceń): wydajność, dostępność (podzbiór reguł axe), dobre praktyki, SEO i
agentic-browsing. Raport HTML jest dowodem dla klienta, JSON — danymi do porównań i bramek.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `lighthouse` → nakładka ustawiająca `CHROME_PATH` na Chrome for Testing 153 → `kod/node/bin/lighthouse` |
| wersja | 13.4.1 |
| flagi Chrome | **zawsze** `--chrome-flags="--headless --no-sandbox"` |
| zasoby | jeden audyt 12–18 s i 350–400 MB pamięci; audyty uruchamiaj po kolei |
| raporty | przy kilku formatach `NAZWA.report.html` i `NAZWA.report.json` (JSON ok. 400 KB) |
| kody wyjścia | 0 audyt się odbył (**niezależnie od wyniku**); 1 strona nie wczytała się (np. status 404, brak serwera) |

## Aliasy

`smokehouse` — narzędzie testów regresji wyników Lighthouse z pakietu (oczekiwania w plikach
`--tests-path`); nakładka `bin/smokehouse` daje mu zapisywalny katalog `.tmp` na koncie.

## Opcje (z `lighthouse --help`)

| Opcja | Znaczenie |
|---|---|
| `--output=json/html/csv` (kilka razy), `--output-path=PLIK/stdout` | format i miejsce raportu |
| `--only-categories=…`, `--only-audits=…`, `--skip-audits=…` | zakres (`performance, accessibility, best-practices, seo, agentic-browsing`) |
| `--preset=desktop/perf/experimental`, `--form-factor` | profil (domyślnie telefon) |
| `--throttling-method=simulate/devtools/provided` | model dławienia |
| `-G[=KAT]`, `-A[=KAT]` | zbierz artefakty / oceń z zapisanych (bez Chrome) |
| `--locale=pl` | raport po polsku (identyfikatory audytów bez zmian) |
| `--extra-headers=PLIK.json`, `--blocked-url-patterns=WZORZEC` | sesja, blokowanie żądań |
| `--port=N` | podłączenie do działającego Chrome |
| `--ignore-status-code`, `--max-wait-for-load=ms` | audyt strony błędu, limit ładowania |
| `--config-path`, `--plugins`, `--quiet` | konfiguracja, wtyczki, mniej logów |

## Przepisy

`scripts/strony-probne.py KATALOG` zakłada `zla.html` (skrypt blokujący, obraz 1 MB bez `alt`, brak
`lang`, `charset` i opisu, słaby kontrast) i poprawioną `dobra.html`; `scripts/serwer-stron.sh`
serwuje je na 127.0.0.1. Wydajność na wspólnym serwerze waha się o kilka punktów — przepisy
sprawdzają kategorie stabilne.

### Audyt i nieudane audyty z JSON

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-probne.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
nice -n 10 lighthouse "http://127.0.0.1:$P/zla.html" --output=json --output=html --output-path=./zla --chrome-flags="--headless --no-sandbox" --quiet; echo "kod=$?"
ls zla.report.*
python3 "$SKILL_DIR/scripts/nieudane-audyty.py" zla.report.json
# oczekiwane: kod=0
# oczekiwane: zla.report.html
# oczekiwane: accessibility 0.43 color-contrast html-has-lang image-alt landmark-one-main
# oczekiwane: seo 0.82 image-alt meta-description
# oczekiwane: best-practices 0.92 charset image-size-responsive
```

Każdy identyfikator to konkretna poprawka: kontrast, `lang`, `alt`, `<main>`, `charset`, opis meta,
obraz w rozmiarze ekranu.

### Strona poprawiona

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-probne.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
nice -n 10 lighthouse "http://127.0.0.1:$P/dobra.html" --output=json --output-path=./dobra.json --chrome-flags="--headless --no-sandbox" --quiet
python3 "$SKILL_DIR/scripts/nieudane-audyty.py" dobra.json
# oczekiwane: performance 1
# oczekiwane: accessibility 1
# oczekiwane: seo 1
```

### Bramka jakości ze skryptu

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-probne.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
nice -n 10 lighthouse "http://127.0.0.1:$P/zla.html" --only-categories=accessibility,seo --output=json --output-path=./zla.json --chrome-flags="--headless --no-sandbox" --quiet
python3 "$SKILL_DIR/scripts/nieudane-audyty.py" zla.json --prog 0.9 > bramka.txt || echo "bramka=$?"
tail -1 bramka.txt
# oczekiwane: bramka=1
# oczekiwane: PONIŻEJ PROGU 0.9: accessibility, seo
```

Lighthouse zwraca 0 przy każdym wyniku — o sukcesie decyduje skrypt albo `lhci assert`.

### Artefakty raz, ocena wiele razy

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-probne.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
nice -n 10 lighthouse "http://127.0.0.1:$P/zla.html" -G=./art --chrome-flags="--headless --no-sandbox" --quiet
ls art
lighthouse -A=./art --output=json --output-path=./z-art.json --quiet
python3 -c 'import json; print("seo", json.load(open("z-art.json"))["categories"]["seo"]["score"])'
# oczekiwane: artifacts.json
# oczekiwane: trace.json
# oczekiwane: seo 0.82
```

Ocena z artefaktów trwa ok. 3 s bez przeglądarki — do strojenia konfiguracji i archiwizacji pomiaru.
Ustawienia zbierania i oceny muszą być zgodne: `--only-categories` inne niż przy `-G` kończy się błędem
niezgodności ustawień — zawężaj zakres już przy zbieraniu.

### Strona błędu i raport po polsku

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-probne.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
nice -n 10 lighthouse "http://127.0.0.1:$P/nie-ma.html" --output=json --output-path=./404.json --chrome-flags="--headless --no-sandbox" --quiet > blad.txt 2>&1 || echo "kod=$?"
grep -o 'Status code: 404' blad.txt | head -1
nice -n 10 lighthouse "http://127.0.0.1:$P/zla.html" --locale=pl --only-categories=accessibility --output=json --output-path=./pl.json --chrome-flags="--headless --no-sandbox" --quiet
python3 -c 'import json; d=json.load(open("pl.json")); print(d["categories"]["accessibility"]["title"], "|", d["audits"]["image-alt"]["title"])'
# oczekiwane: kod=1
# oczekiwane: Status code: 404
# oczekiwane: Ułatwienia dostępu | Elementy graficzne nie mają atrybutów `[alt]`
```

Z `--ignore-status-code` Lighthouse oceni samą stronę błędu (kod 0). Skrypty opieraj na
identyfikatorach audytów, nie na przetłumaczonych tytułach.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| `Unable to connect to Chrome`, kod 1 | brak flag pracy bez ekranu | `--chrome-flags="--headless --no-sandbox"` |
| opcja „nie działa”, kod 0 | nieznane flagi (np. `--budget-path`, `--emulated-form-factor`) są po cichu ignorowane | `--form-factor`, `--preset=desktop`; progi w `lhci` |
| skrypt CI przechodzi przy słabym wyniku | kod wyjścia nie zależy od wyniku | próg w skrypcie (`scripts/nieudane-audyty.py --prog`) albo `lhci assert` |
| różne wyniki wydajności | obciążenie serwera, inny profil | ten sam profil, mediana 3–5 przebiegów |
| `errors-in-console` na prostej stronie | 404 na `/favicon.ico` | dodaj favikonę |
| kod 1, „interstitial” | serwer nie działa albo zły port | sprawdź adres przed audytem |
| audyt pokazuje stronę logowania | brak sesji | `--extra-headers` z plikiem 0600 |
| `--view` nic nie otwiera | brak ekranu | otwórz `.report.html` lokalnie |

Audytuj wersję produkcyjną (`vite build` i `vite preview`), nie serwer deweloperski.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/strony-probne.py](scripts/strony-probne.py) | gdy potrzebujesz strony z typowymi błędami i jej poprawionej wersji do prób |
| [scripts/serwer-stron.sh](scripts/serwer-stron.sh) | gdy serwujesz pliki lokalne do audytu na 127.0.0.1 |
| [scripts/nieudane-audyty.py](scripts/nieudane-audyty.py) | gdy z raportu JSON chcesz listę nieudanych audytów z wagą i bramkę progową |
| [references/pomiar-i-zaawansowane.md](references/pomiar-i-zaawansowane.md) | gdy chodzi o Core Web Vitals, profile, rozrzut, sesje, blokowanie skryptów, wspólny Chrome, Node API, agentic-browsing, SEO |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `SKILL.md`
