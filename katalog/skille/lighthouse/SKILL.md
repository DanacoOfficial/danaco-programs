---
name: lighthouse
description: "Mierzy i poprawia jakość strony maszynowo (Lighthouse 13.4.1 w Chrome for Testing, bez okna): Core Web Vitals (LCP, CLS, TBT jako zastępnik INP, FCP, Speed Index), dostępność, SEO, dobre praktyki, agentic-browsing. Uczy pętli zmierz, popraw, zmierz: budżet z progami, mediana 3–5 przebiegów na obciążonym serwerze, ranking napraw wg punktów do zdobycia, różnica przed i po z kontrolą, zrzut oglądany oczami. Raporty HTML, JSON, CSV, profile telefonu i komputera, ocena z artefaktów (-G, -A). Używaj zawsze, gdy pada: audyt strony, Core Web Vitals, wynik Lighthouse, strona wolna, popraw wydajność, SEO i dostępność przed oddaniem — także bez nazwy Lighthouse. Cały serwis: unlighthouse; kontrola i progi w CI: lhci."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie lighthouse; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1034
  program: lighthouse
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "13.4.1"
---

# lighthouse — mierz stronę zamiast zgadywać

Lighthouse otwiera stronę w Chrome bez okna i ocenia ją w pięciu kategoriach (wynik 0–1 z listą
audytów i zaleceń): wydajność, dostępność (podzbiór reguł axe), dobre praktyki, SEO i
agentic-browsing. Raport HTML jest dowodem dla klienta, JSON — danymi do porównań i kontroli.

Ta paczka uczy to, czego agent sam nie robi: nie poprawiać wydajności „z głowy”, tylko mierzyć, brać
poprawki z rankingu punktów, mierzyć ponownie i pokazać różnicę. Agent bez metody minifikuje CSS i
dodaje `loading="lazy"` do wszystkich obrazów; z metodą najpierw widzi, że 27 punktów leży w jednym zadaniu
JavaScript, 25 w zdjęciu głównym, 17 w pasku wstawianym skryptem (przykład: `references/przyklad-petli-sklep.md`,
wynik 31 → 100 w trzech poprawkach).

## Jak myśleć o zadaniu

1. **Cel to liczby, nie „szybciej”.** Budżet: wydajność ≥ 90, LCP ≤ 2500 ms, CLS ≤ 0,1, TBT ≤ 200 ms
   (`assets/budzet.json`, uzasadnienie w `references/kryteria-jakosci.md`).
2. **Jedna liczba to nie pomiar.** Na obciążonym serwerze ta sama strona dała 31–48. Decyduje mediana
   z 3–5 przebiegów i widoczny rozrzut.
3. **Poprawka ma hipotezę z audytu.** Bez wskazanego audytu to zgadywanie, które psuje inne metryki.
4. **Wygląd to część wyniku.** Szybka strona, która straciła zdjęcie lub układ, jest regresją, której
   Lighthouse nie zobaczy: zrzut po zmianach oglądasz oczami (`playwright`, `backstop`).

## Przepływ pracy (pełny opis: `references/przeplyw-pracy.md`)

```bash
scripts/mediana.py URL przed.json --przebiegi 5      # pomiar bazowy: mediana, min, max
lighthouse URL --output=json --output-path=r.json --chrome-flags="--headless --no-sandbox" --quiet
scripts/przyczyny.py r.json                           # ranking: punkty do zdobycia i sprawcy
#   ...jedna poprawka (rodzina przyczyn), potem:
scripts/mediana.py URL po.json --przebiegi 5
scripts/roznica.py przed.json po.json --budzet assets/budzet.json   # kod 1: próg lub regresja
```

Powtarzaj od rankingu, aż budżet jest spełniony albo żadna pozycja nie ma więcej niż 2 punkty.
Oddajesz tabelę przed i po, raport HTML telefonu i komputera, zrzut oglądany oczami.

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
serwuje je na 127.0.0.1. Wydajność na wspólnym serwerze waha się nawet o kilkanaście punktów — przepisy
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

### Kontrola jakości ze skryptu

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/strony-probne.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
nice -n 10 lighthouse "http://127.0.0.1:$P/zla.html" --only-categories=accessibility,seo --output=json --output-path=./zla.json --chrome-flags="--headless --no-sandbox" --quiet
python3 "$SKILL_DIR/scripts/nieudane-audyty.py" zla.json --prog 0.9 > kontrola.txt || echo "kontrola=$?"
tail -1 kontrola.txt
# oczekiwane: kontrola=1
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

### Pętla: różnica przed i po z budżetem

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/sklep-wydajnosc.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
python3 "$SKILL_DIR/scripts/mediana.py" "http://127.0.0.1:$P/przed/index.html" przed.json --przebiegi 3 > /dev/null
python3 "$SKILL_DIR/scripts/mediana.py" "http://127.0.0.1:$P/po/index.html" po.json --przebiegi 3 > /dev/null
python3 "$SKILL_DIR/scripts/roznica.py" przed.json po.json --budzet "$SKILL_DIR/assets/budzet.json" > r.txt && echo "kod=0" || { echo "kod=$?"; cat r.txt; }
python3 "$SKILL_DIR/scripts/roznica.py" po.json przed.json --budzet "$SKILL_DIR/assets/budzet.json" > odwrotna.txt || echo "odwrotna=$?"
grep -q 'BŁĄD' odwrotna.txt && echo "odwrotna z bledami"
python3 -c '
import json
a=json.load(open("przed.json"))["metryki"]; b=json.load(open("po.json"))["metryki"]
print("lcp przed ponad 5 s:", a["lcp_ms"]["mediana"] > 5000)
print("lcp po w budzecie:", b["lcp_ms"]["mediana"] <= 2500, "cls po w budzecie:", b["cls"]["mediana"] <= 0.1, "tbt po w budzecie:", b["tbt_ms"]["mediana"] <= 200)'
# oczekiwane: kod=0
# oczekiwane: odwrotna=1
# oczekiwane: odwrotna z bledami
# oczekiwane: lcp przed ponad 5 s: True
# oczekiwane: lcp po w budzecie: True cls po w budzecie: True tbt po w budzecie: True
```

Odwrócona kolejność (po jako baza, przed jako wynik) musi dać kod 1 i błędy: kontrola reaguje na
regresję i przekroczony budżet, nie tylko przepuszcza. Pierwszy plik to mediana, nie pojedynczy pomiar.

### Ranking napraw z jednego raportu

```bash przepis
# limit: 300
python3 "$SKILL_DIR/scripts/sklep-wydajnosc.py" s > /dev/null
P=$(sh "$SKILL_DIR/scripts/serwer-stron.sh" s); trap 'kill "$(cat s/serwer.pid)"' EXIT
nice -n 10 lighthouse "http://127.0.0.1:$P/przed/index.html" --only-categories=performance --output=json --output-path=./r.json --chrome-flags="--headless --no-sandbox" --quiet
python3 "$SKILL_DIR/scripts/przyczyny.py" r.json
# oczekiwane: DO ZDOBYCIA
# oczekiwane: total-blocking-time
# oczekiwane: ELEMENT LCP: body > main > img.glowne
# oczekiwane: PRZESUNIĘCIE
# oczekiwane: DŁUGIE ZADANIE
```

Sprawcy z selektorami, nie ogólniki: element LCP, obraz do odchudzenia, element przesuwający układ,
długie zadanie z czasem startu.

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
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | od zlecenia do tabeli przed i po: kroki, pomiar na obciążonym serwerze |
| [references/kryteria-jakosci.md](references/kryteria-jakosci.md) | progi metryk i wagi, budżet, lista kontrolna oddania, wynik dobry mimo słabej treści |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | przed pierwszym audytem i gdy wynik „nie ma sensu”: 17 błędów z poprawkami |
| [references/diagnoza.md](references/diagnoza.md) | metryka wskazana w rankingu, a nie wiadomo co zrobić: objaw, przyczyna, naprawa |
| [references/przyklad-petli-sklep.md](references/przyklad-petli-sklep.md) | zobaczyć pętlę na liczbach: sklep, wynik 31 → 100 |
| [references/integracje.md](references/integracje.md) | CI z lhci, odesłania do playwright, backstop, tailwindcss, danaco-quality-check, python-ocena, unlighthouse, sitespeed.io |
| [references/pomiar-i-zaawansowane.md](references/pomiar-i-zaawansowane.md) | Core Web Vitals, profile, sesje, blokowanie skryptów, wspólny Chrome, Node API, agentic-browsing, SEO |
| [scripts/mediana.py](scripts/mediana.py) | pomiar: N przebiegów po kolei, mediana, min, max do JSON |
| [scripts/roznica.py](scripts/roznica.py) | porównanie przed i po z budżetem; kod 1 przy regresji lub przekroczeniu |
| [scripts/przyczyny.py](scripts/przyczyny.py) | ranking napraw z raportu JSON: punkty do zdobycia i konkretni sprawcy |
| [scripts/sklep-wydajnosc.py](scripts/sklep-wydajnosc.py) | strona sklepu w wersji przed i po do ćwiczenia pętli |
| [scripts/strony-probne.py](scripts/strony-probne.py) | strona z błędami dostępności i SEO oraz poprawiona |
| [scripts/serwer-stron.sh](scripts/serwer-stron.sh) | serwowanie plików lokalnych do audytu na 127.0.0.1 |
| [scripts/nieudane-audyty.py](scripts/nieudane-audyty.py) | lista nieudanych audytów z raportu JSON i kontrola progowa kategorii |
| [assets/budzet.json](assets/budzet.json) | wzorcowy budżet wydajności dla `roznica.py` |

Zazębienia: `playwright` (zrzut i interakcje), `backstop` (regresja wizualna po poprawkach),
`tailwindcss` (poprawki kontrastu i odstępów), `danaco-quality-check` (gotowość kodu), `lhci` (CI), `unlighthouse`
(cały serwis), `sitespeed.io` (wodospad i wideo) — opis w `references/integracje.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lighthouse` · danaco-id-1034 · plik `SKILL.md`
