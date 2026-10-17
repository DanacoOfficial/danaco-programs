---
name: pa11y
description: "Audytuje dostępność jednej strony według WCAG 2.0–2.2 (A, AA, AAA) w Chrome bez okna (pa11y 10.0.0): dwa silniki naraz (HTML_CodeSniffer i axe-core), stany po interakcji przez akcje (otwarte menu, okno modalne, krok formularza), widok telefonu, próg błędów i kod 2 dla CI, raport CLI, JSON, CSV, zrzut ekranu; skrypty paczki robią audyt wielu stron z raportem po polsku (priorytety P1–P3, kryteria WCAG) i test obsługi klawiaturą. Używaj zawsze, gdy pada: sprawdź dostępność strony, audyt WCAG przed oddaniem, deklaracja dostępności, czy sklep spełnia Europejski Akt o Dostępności, formularz nie działa z czytnikiem ekranu, kontrast, alt, etykiety pól — także gdy użytkownik nie wymienia pa11y."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie pa11y; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1042
  program: pa11y
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "10.0.0"
---

# pa11y — audyt dostępności WCAG jednej strony

pa11y otwiera stronę w Chrome bez okna i sprawdza ją silnikami HTML_CodeSniffer (`htmlcs`, domyślny)
i axe-core (`axe`). Każde ustalenie ma kod reguły (kryterium WCAG), selektor CSS i fragment HTML,
więc od razu wiadomo, co i gdzie poprawić. Automat wykrywa 30–50% problemów dostępności: zielony
wynik to warunek konieczny, nie dowód zgodności (przegląd ręczny: `references/przeglad-reczny.md`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `pa11y` → nakładka `/danaco-nexus/danaco-programs/bin/pa11y` → `kod/node/bin/pa11y` |
| wersja | 10.0.0, axe-core 4.13 |
| przeglądarka | nakładka ustawia `PUPPETEER_EXECUTABLE_PATH` na serwerowy Chrome for Testing (`bin/chrome`) |
| adres | `http(s)://…` albo ścieżka pliku (`./strona.html` zamieniane na `file://`) — plik lokalny nie wymaga serwera |
| kody wyjścia | 0 brak błędów (albo w granicy `--threshold`), 2 są ustalenia od poziomu `--level`, 1 błąd uruchomienia |
| czas | jedna strona lokalna dwoma silnikami ok. 2–3 s |

## Wybór narzędzia

| Zadanie | Program |
|---|---|
| jedna strona, dwa silniki, akcje, raport CSV/JSON | **pa11y** |
| wiele adresów albo mapa strony w kontroli CI | `pa11y-ci` |
| sam silnik axe-core 4.13 z tagami WCAG 2.2 i wynikiem JSON z `passes` | `axe` |
| raport dla klienta w HTML/XLSX (silnik IBM) | `achecker` |
| dostępność razem z wydajnością i SEO | `lighthouse`, `lhci` |
| stan w środku testu E2E | `playwright` z `@axe-core/playwright` |

## Opcje (z `pa11y --help`)

| Opcja | Znaczenie |
|---|---|
| `-s, --standard` | `WCAG2A`, `WCAG2AA` (domyślny), `WCAG2AAA` (tylko htmlcs) |
| `-e, --runner` | `htmlcs` (domyślny), `axe`; powtórz dla obu: `--runner htmlcs --runner axe` |
| `-r, --reporter` | `cli` (domyślny), `csv`, `json` — wynik na stdout, przekieruj do pliku |
| `-l, --level` | od jakiego poziomu kod 2: `error` (domyślnie), `warning`, `notice` |
| `-T, --threshold N` | dopuszczalna liczba ustaleń bez kodu 2 |
| `-i, --ignore KOD` | pomija typ albo kod reguły (powtarzalne lub po średniku) |
| `--include-warnings`, `--include-notices` | dołącza ostrzeżenia i uwagi do raportu |
| `-R, --root-element SEL` | bada tylko fragment (np. `main`) |
| `-E, --hide-elements SEL` | ukrywa elementy przed testem (widżet zewnętrzny) |
| `-c, --config PLIK` | JSON albo JS z konfiguracją, w tym `actions`, `viewport`, `screenCapture` (domyślnie `./pa11y.json`) |
| `-w, --wait ms`, `-t, --timeout ms` | opóźnienie przed testem, limit czasu |
| `-S, --screen-capture PLIK` | zrzut strony w chwili testu |
| `-n, --environment` | wersje Node, Chrome i pa11y — diagnostyka |

## Przepisy

Strony do prób zakłada `scripts/strony-probne.sh` (pliki lokalne, bez serwera).

### Audyt strony z błędami

```bash przepis
sh "$SKILL_DIR/scripts/strony-probne.sh" s > /dev/null
pa11y ./s/strona.html > wynik.txt 2>&1 || echo "kod=$?"
grep -E 'H37|colour|Errors' wynik.txt
# oczekiwane: WCAG2AA.Principle1.Guideline1_1.1_1_1.H37
# oczekiwane: change text colour to #767676
# oczekiwane: 6 Errors
# oczekiwane: kod=2
```

htmlcs podaje kolor zastępczy spełniający kontrast 4,5:1 — gotowa poprawka dla projektanta.

### Dwa silniki i raport JSON

```bash przepis
sh "$SKILL_DIR/scripts/strony-probne.sh" s > /dev/null
pa11y --runner htmlcs --runner axe --reporter json ./s/strona.html > wynik.json 2> bledy.txt || echo "kod=$?"
python3 -c 'import json,collections; d=json.load(open("wynik.json")); print(dict(collections.Counter(x["runner"] for x in d))); print(sorted(x["code"] for x in d if x["runner"]=="axe"))'
# oczekiwane: {'htmlcs': 6, 'axe': 4}
# oczekiwane: ['color-contrast', 'html-has-lang', 'image-alt', 'label']
# oczekiwane: kod=2
```

Oba silniki zgłaszają te same elementy innymi kodami — licz problemy na element (selektor), nie wiersze.

### Próg, pominięcie reguły i CSV

```bash przepis
sh "$SKILL_DIR/scripts/strony-probne.sh" s > /dev/null
pa11y --threshold 6 ./s/strona.html > /dev/null 2>&1; echo "prog6=$?"
pa11y --ignore "WCAG2AA.Principle3.Guideline3_2.3_2_2.H32.2" --reporter csv ./s/strona.html > wynik.csv 2>/dev/null || true
head -1 wynik.csv; echo "wiersze=$(wc -l < wynik.csv)"
# oczekiwane: prog6=0
# oczekiwane: "type","code","message","context","selector"
# oczekiwane: wiersze=6
```

`--ignore` zostawiaj tylko z uzasadnieniem (element zewnętrzny poza kontrolą) zapisanym obok konfiguracji.

### Stan po interakcji (akcje)

```bash przepis
sh "$SKILL_DIR/scripts/strony-probne.sh" s > /dev/null
pa11y ./s/menu.html > przed.txt 2>&1; echo "przed=$?"
cd s && { pa11y --config ./stan.json ./menu.html > ../po.txt 2>&1 || echo "po=$?"; }
grep -c 'insufficient contrast' ../po.txt; ls menu.png
# oczekiwane: przed=0
# oczekiwane: po=2
# oczekiwane: menu.png
```

Menu, okna modalne i błędy formularza nie istnieją przy załadowaniu strony — bez akcji pa11y ich nie
zobaczy. Inne akcje: `set field #email to jan@przyklad.pl`, `check field #zgoda`, `press key Enter`,
`navigate to URL`, `wait for url to be URL`. Widok telefonu w konfiguracji:
`"viewport": {"width": 390, "height": 844, "isMobile": true}`.

### Fragment strony

```bash przepis
sh "$SKILL_DIR/scripts/strony-probne.sh" s > /dev/null
pa11y -R main --reporter json ./s/strona.html 2>/dev/null > main.json || true
python3 -c 'import json; d=json.load(open("main.json")); print("ustalenia", len(d), "lang" in str(d))'
# oczekiwane: ustalenia 5 False
```

`-R main` pomija wspólny nagłówek i stopkę badane już na innej stronie (tu: znika błąd `lang` na `html`).

### Audyt wielu stron z raportem po polsku

```bash przepis
sh "$SKILL_DIR/scripts/strony-probne.sh" s > /dev/null
bash "$SKILL_DIR/scripts/audyt-a11y.sh" ./s/strona.html ./s/menu.html --wyniki w > audyt.txt 2>&1 || echo "kod=$?"
head -1 audyt.txt; ls w
# oczekiwane: RAPORT A11Y: strony=2 problemy_unikalne=5 P1=2 P2=3
# oczekiwane: raport.md
# oczekiwane: zadania.csv
# oczekiwane: kod=1
```

Skrypt uruchamia oba silniki, łączy ustalenia na element, nadaje priorytet (P1 blokuje, P2 utrudnia,
P3 porządkowe) i oznacza problemy powtarzające się na wielu stronach („[na N stronach]” = szablon).

### Test obsługi klawiaturą

```bash przepis
sh "$SKILL_DIR/scripts/strony-probne.sh" s > /dev/null
node "$SKILL_DIR/scripts/test-klawiatury.mjs" "file://$PWD/s/menu.html" > klawiatura.txt; echo "kod=$?"
cat klawiatura.txt
# oczekiwane: elementów w kolejności Tab: 1, problemy: 0
# oczekiwane: kod=0
```

Skrypt (Playwright) sprawdza to, czego pa11y nie widzi: kolejność i widoczność fokusu, elementy
klikalne bez dostępu z klawiatury, pułapki fokusu, okna modalne (`--klik SEL --kontener SEL`).

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| kod 2 w CI mimo „działa” | są błędy dostępności — to oczekiwany wynik | napraw albo ustaw `--threshold` na zmierzony stan i obniżaj |
| brak ustaleń axe | domyślnie działa tylko htmlcs | `--runner htmlcs --runner axe` |
| JSON zepsuty przy przekierowaniu | komunikaty diagnostyczne trafiły do pliku | stdout do pliku, stderr osobno (`2> bledy.txt`) |
| pole tylko z `placeholder` zgłasza htmlcs, a axe nie | axe uznaje placeholder za nazwę | traktuj jako błąd — placeholder znika przy wpisywaniu |
| „No issues found!” na stronie z menu | badany stan po załadowaniu | akcje w `--config` |
| plik `./pa11y.json` zmienia wynik | domyślna konfiguracja czytana z katalogu bieżącego | uruchamiaj z katalogu projektu świadomie albo podaj `--config` |
| Chrome nie startuje poza nakładką | brak `PUPPETEER_EXECUTABLE_PATH` | uruchamiaj przez `pa11y` z `bin/` |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/strony-probne.sh](scripts/strony-probne.sh) | gdy potrzebujesz stron z błędami WCAG i konfiguracji akcji do prób |
| [scripts/audyt-a11y.sh](scripts/audyt-a11y.sh) | gdy audytujesz wiele stron (lista, mapa strony, widok telefonu) i potrzebujesz raportu dla klienta |
| [scripts/raport-a11y.py](scripts/raport-a11y.py) | gdy masz już wyniki JSON pa11y i chcesz raport Markdown i CSV po polsku z priorytetami |
| [scripts/test-klawiatury.mjs](scripts/test-klawiatury.mjs) | gdy sprawdzasz obsługę klawiaturą, fokus i okna modalne |
| [references/reguly-wcag-i-priorytetyzacja.md](references/reguly-wcag-i-priorytetyzacja.md) | gdy piszesz raport, ustalasz kolejność napraw albo pytanie dotyczy wymogów prawnych i WCAG 2.2 |
| [references/przeglad-reczny.md](references/przeglad-reczny.md) | gdy po automacie trzeba wykonać przegląd ręczny i zapisać wynik zgodności |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pa11y` · danaco-id-1042 · plik `SKILL.md`
