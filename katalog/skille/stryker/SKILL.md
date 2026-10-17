---
name: stryker
description: "Testy mutacyjne JavaScript i TypeScript (StrykerJS 10.0.0 z runnerem Vitest): mutuje kod (operatory, warunki, literały, wyrażenia regularne), uruchamia testy pokrywające każdy mutant i liczy wynik mutacyjny; przeżyłe i niepokryte mutanty wskazują brakujące asercje, raport tekstowy, JSON i HTML, próg thresholds.break jako kontrola w CI (kod 1), tryb przyrostowy. Używaj zawsze, gdy pytanie brzmi: czy testy JS lub TS coś naprawdę sprawdzają, mutation score projektu Vitest, przeżyłe mutanty, ocena testów w PR front-endu lub Node, także gdy użytkownik nie wymienia Strykera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie stryker; projekt potrzebuje lokalnego vitest 4.1.x; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1055
  program: stryker
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "10.0.0"
---

# stryker

StrykerJS tworzy mutanty kodu i dla każdego uruchamia tylko te testy, które pokrywają zmieniony
wiersz. Statusy: **Killed** (testy wykryły), **Survived** (przeżył — brak asercji), **NoCoverage**
(żaden test nie wykonuje wiersza — najpierw dopisz test), **Timeout** (mutant zapętlił kod —
liczony jako wykryty), **CompileError/RuntimeError** (pomijane).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `stryker` → nakładka `/danaco-nexus/danaco-programs/bin/stryker` → `/danaco-nexus/danaco-programs/kod/node/bin/stryker` |
| wersja | StrykerJS 10.0.0; runner `@stryker-mutator/vitest-runner` 10 w instalacji globalnej |
| wymóg | **vitest 4.1.x w projekcie** (`npm i -D vitest@4.1.10`); z vitest 5 runner uruchamia 0 testów na mutanta i podaje fałszywe 0% |
| ostrzeżenie | nakładka sprawdza wersję vitest w projekcie i wypisuje `UWAGA stryker: vitest w projekcie = …` |
| kody | 0; 1 gdy wynik poniżej `thresholds.break` |
| zapis | `.stryker-tmp/` i `reports/mutation/` w projekcie |

Zainstalowany jest tylko runner Vitest. Projekt na Jest potrzebuje `@stryker-mutator/jest-runner`
w swoim `node_modules`.

## Konfiguracja

`stryker.config.json` w katalogu projektu (bez niego Stryker uruchamia interaktywny kreator):

| Pole | Znaczenie |
|---|---|
| `testRunner: "vitest"` | runner |
| `mutate: ["src/**/*.js", "!src/**/*.test.js"]` | pliki do mutowania; zawężaj do zmienionych |
| `reporters: ["clear-text", "json", "html"]` | wynik w konsoli, `reports/mutation/mutation.json` i `.html` |
| `thresholds: {"high": 90, "low": 70, "break": 60}` | `break` ustawia kod 1; `high` i `low` tylko kolory |
| `concurrency: 4` | równoległe procesy (serwer współdzielony) |
| `tempDirName: ".stryker-tmp"` | katalog roboczy |
| `ignoreStatic`, `mutator.excludedMutations` | wykluczenia globalne (np. komunikaty logów) |

Wyłączenie jednego mutanta w kodzie, zawsze z uzasadnieniem:
`// Stryker disable next-line Regex: kotwica $ równoważna – " zł" występuje tylko na końcu`.

## Przepisy

`scripts/projekt-probny.sh` zakłada projekt z `rabat(kwotaGr, staly)` (5% od 100 000 gr, stały
klient +2 pp.), słabymi testami (`toBeGreaterThan(0)`) i konfiguracją; instaluje vitest 4.1.10
(kilka sekund, pamięć podręczna npm konta). `scripts/podsumuj-mutacje.py` czyta `mutation.json`.

### Słabe testy: wynik 63,64% i lista niezabitych

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj > /dev/null && cd proj
nice -n 10 stryker run > stryker.log 2>&1
python3 -I "$SKILL_DIR/scripts/podsumuj-mutacje.py"
# oczekiwane: statusy: Killed=7, NoCoverage=1, Survived=3
# oczekiwane: wynik mutacyjny: 63.64%
# oczekiwane: EqualityOperator Survived -> kwotaGr > 100000
# limit: 600
```

`>=` → `>` przeżył, bo żaden test nie sprawdza kwoty dokładnie na progu; `NoCoverage` w wierszu 3,
bo nikt nie wywołuje `rabat(…, true)`.

### Próg break jako kontrola w CI

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj --prog 90 > /dev/null && cd proj
kod=0; nice -n 10 stryker run > stryker.log 2>&1 || kod=$?
grep -o 'Final mutation score 63.64 under breaking threshold 90' stryker.log; echo "kod=$kod"
# oczekiwane: Final mutation score 63.64 under breaking threshold 90
# oczekiwane: kod=1
# limit: 600
```

### Dokładne asercje: 100%

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj --mocne-testy > /dev/null && cd proj
nice -n 10 stryker run > stryker.log 2>&1
python3 -I "$SKILL_DIR/scripts/podsumuj-mutacje.py" | head -2
ls reports/mutation
# oczekiwane: statusy: Killed=11
# oczekiwane: wynik mutacyjny: 100.00%
# oczekiwane: mutation.html
# limit: 600
```

### Ostrzeżenie o brakującym vitest 4

```bash przepis
mkdir proj && cd proj
printf '{"testRunner":"vitest"}\n' > stryker.config.json
stryker --version 2>&1 | head -1
# oczekiwane: UWAGA stryker: vitest w projekcie = brak
```

Gdy nakładka to wypisze, zainstaluj `npm i -D vitest@4.1.10` w projekcie (albo w jego kopii w
`$TMPDIR`, jeśli projekt klienta ma vitest 5 i nie wolno go zmieniać).

### Tryb przyrostowy

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" proj --mocne-testy > /dev/null && cd proj
nice -n 10 stryker run --incremental > /dev/null 2>&1
nice -n 10 stryker run --incremental > drugi.log 2>&1
ls reports/stryker-incremental.json; grep -oE 'Incremental report: [0-9]+ mutant\(s\)|reused' drugi.log | head -1
# oczekiwane: reports/stryker-incremental.json
# limit: 600
```

Plik `stryker-incremental.json` trzymaj w repozytorium albo pamięci CI — kolejne przebiegi testują
tylko zmienione miejsca.

## Jak czytać wynik

1. NoCoverage → najpierw zwykły test dla tego wiersza.
2. Survived → dopisz asercję na dokładnej wartości albo granicy; operator `EqualityOperator`
   prawie zawsze oznacza brak testu na progu.
3. Mutant równoważny (np. kotwica `$` w wyrażeniu, gdy tekst i tak występuje tylko na końcu) →
   wyłącz komentarzem z uzasadnieniem. Sprawdzian: czy istnieje wejście, dla którego wynik się różni?
4. Progi orientacyjne: logika biznesowa 80–90%, kod pomocniczy 60%.

## Pułapki

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| wynik 0%, wszystkie Survived | vitest 5 w projekcie | `npm i -D vitest@4.1.10` |
| uruchamia się kreator | brak `stryker.config.json` | plik konfiguracji jak wyżej |
| błąd brakującego pluginu przy `"testRunner": "jest"` | zainstalowany jest tylko runner vitest | `npm i -D @stryker-mutator/jest-runner` w projekcie |
| kod 1 mimo „dobrego” wyniku | wynik poniżej `break` | podnieś wynik albo świadomie zmień próg |
| `.stryker-tmp`, `reports` w repozytorium | domyślne katalogi | `.gitignore` |
| przebieg trwa długo | dużo mutantów × czas testów | zawęź `mutate`, `--incremental`, `concurrency` 4 |

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/projekt-probny.sh](scripts/projekt-probny.sh) | gdy chcesz sprawdzić środowisko albo pokazać słabe i mocne testy na gotowym projekcie |
| [scripts/podsumuj-mutacje.py](scripts/podsumuj-mutacje.py) | gdy z `mutation.json` potrzebujesz liczb według statusu, wyniku i listy niezabitych mutantów do raportu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stryker` · danaco-id-1055 · plik `SKILL.md`
