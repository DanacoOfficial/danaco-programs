---
name: jscpd
description: "jscpd 5.2.0 (silnik w Rust, gotowa binarka) — wykrywa powielony kod copy-paste w 224 językach: klony dokładne (Type-1), różniące się tylko nazwami identyfikatorów (Type-2, `--ignore-identifiers`) i zbliżone AST-owo funkcje JS/TS (Type-3, `--similarity`). Raporty: konsola, JSON, HTML, SARIF, Markdown, CSV, badge. Bramki CI: `--threshold` (max % duplikacji), `--exit-code`, `--baseline`/`--fail-on-new-clones`. Sięgaj po ten skill przy „ile jest zduplikowanego kodu\", „znajdź copy-paste\", „czy ta refaktoryzacja nie skopiowała bloku\", „bramka duplikacji w CI\", „raport duplikacji HTML\", „nie dopuść nowych klonów względem main\"."
license: jscpd — MIT — bez ograniczeń użycia komercyjnego.
---

# jscpd — wykrywanie powielonego kodu (copy-paste)

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`jscpd` skanuje kod i wskazuje **powielone bloki** (klony) — fragmenty skopiowane między plikami albo w
obrębie pliku. Wersja 5.2.0 to reimplementacja w Rust: szybka, 224 języki, z trzema klasami klonów:
**Type-1** (dokładne), **Type-2** (różnią się tylko nazwami zmiennych/funkcji — `--ignore-identifiers`)
i **Type-3** (zbliżone funkcje JS/TS po drzewie składni — `--similarity`). Wynik służy do decyzji „czy
to wyekstrahować do wspólnej funkcji" i jako bramka jakości: „nie dopuść, by duplikacja przekroczyła X%".

**Trzy klasy klonów (warto rozumieć przed strojeniem):** **Type-1** to kod skopiowany dosłownie (różni
się co najwyżej białymi znakami i komentarzami) — to domyślne wykrywanie. **Type-2** to ten sam kod z
pozmienianymi nazwami zmiennych, funkcji czy typów — najczęstszy realny copy-paste w projekcie, wykrywany
dopiero z `--ignore-identifiers`. **Type-3** to fragmenty zbliżone, ale nie identyczne (dodana/usunięta
linia, inna kolejność) — dla JS/TS łapie je porównanie drzewa składni `--similarity`. Domyślnie jscpd
widzi tylko Type-1, więc na pytanie „czy ktoś skopiował ten moduł i pozmieniał nazwy" trzeba świadomie
włączyć Type-2/Type-3, inaczej raport fałszywie pokaże „czysto".

**Mocne strony na tym serwerze:**
- Jedno narzędzie dla całego stosu (JS/TS, Go, Rust, Python, CSS, HTML i dalej — 224 formaty).
- Bramki CI: `--threshold` (procent), `--exit-code`, oraz baseline nowych klonów względem gałęzi.
- Bogate raporty: konsola, JSON (do `jq`), HTML (dla człowieka), SARIF/codeclimate (dla CI/GitLab).
- Wykrywanie klonów Type-2/Type-3, nie tylko dosłownych kopii — łapie „skopiowane i przemianowane".

**Kiedy NIE używać i czym zastąpić:**
- **Porównanie dwóch konkretnych wersji pliku** → `difft` (diff strukturalny); jscpd szuka powtórzeń w
  zbiorze, nie różnicy między dwoma plikami.
- **Testy i lint jakości** → `bramka` (pytest/ruff/oxlint/…); jscpd nie testuje ani nie lintuje, tylko
  mierzy duplikację — to komplementarne, nie zastępcze narzędzia.
- **Refaktoryzacja/przepisanie kodu** → to decyzja człowieka na podstawie raportu jscpd; samo narzędzie
  niczego nie zmienia.
- **Wyszukanie wzorca tekstu** → `rg`; jscpd operuje na tokenach kodu, nie na dowolnym tekście.

## 2. Ścieżki na serwerze

```
jscpd --version        # jscpd 5.2.0
command -v jscpd         # /danaco-nexus/danaco-programs/kod/node/bin/jscpd
```

Mimo nazwy katalogu (`node/bin`) to **gotowa binarka Rust**, nie pakiet npm — nie wymaga Node do
działania. Jest na PATH przez `sciezki.sh` (katalog `node/bin` jest w `DANACO_PROGRAMY_PATH`), więc wołaj
po prostu `jscpd`. Brak osobnej nakładki w `/danaco-nexus/danaco-programs/bin`. Rejestr:
`/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, dział `kod`, próba `jscpd --version`.

## 3. Pliki tymczasowe, cache i .gitignore

- jscpd **nie ma pamięci podręcznej**. Raporty plikowe (`json`, `html`, `sarif`…) zapisuje do katalogu
  z `-o/--output`; bez niego pisze tylko na konsolę. Kieruj `--output` do `$TMPDIR` albo katalogu roboczego projektu.
- **Domyślnie respektuje `.gitignore`** — pliki ignorowane przez git nie są skanowane (`--no-gitignore`
  wyłącza). To częsta przyczyna „za mało plików w raporcie".
- **Baseline** (`--baseline plik.json`) to trwały plik odcisków klonów, który sam wskazujesz — trzymaj
  go w repozytorium projektu (jest wersjonowany), nie w `$TMPDIR`.
- Domyślnie **pomija pliki > 1 MB** (`--max-size`) i używa wielu wątków (`--workers`).
- Próby i raporty testowe trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
- **Baseline to trwały stan, nie plik tymczasowy.** `.jscpd-baseline.json` zawiera odciski (fingerprinty)
  obecnych klonów; commituj go do repozytorium, żeby cały zespół i CI porównywali się do tego samego
  punktu odniesienia. `--update-baseline` przepisuje go z bieżącego przebiegu i drukuje liczbę dodanych/
  usuniętych odcisków — rób to świadomie, gdy zaakceptowany dług się zmienił, a nie przy każdym uruchomieniu.
- Reporter `console`/`console-full` nie tworzy plików; dopiero `json`/`html`/`sarif`/`markdown`/`badge`/
  `openmetrics` zapisują do `--output`. Bez `--output` reportery plikowe nie mają gdzie pisać — pamiętaj o nim.

## 4. Przegląd opcji

| Opcja | Działanie |
|---|---|
| `-k, --min-tokens N` | minimalna liczba tokenów uznawana za klon (klucz czułości; za wysokie = 0 klonów) |
| `-l/-x, --min-lines/--max-lines` | progi w liniach |
| `--mode mild/weak/strict` | tryb; `--skip-comments` = alias `weak` (pomija komentarze) |
| `--similarity R` | Type-3: pary funkcji JS/TS o podobieństwie AST ≥ R (0<R≤1; 1 = tylko dokładne) |
| `--ignore-identifiers` | Type-2: klony różniące się tylko nazwami zmiennych/funkcji/typów |
| `--ignore-literals` | klony różniące się tylko wartościami literałów |
| `--ignore-annotations` | pomija adnotacje/dekoratory (`@Name`) |
| `-f, --format LISTA` | ogranicz do formatów (np. `javascript,typescript`) |
| `-i, --ignore GLOB` | pomiń pliki (np. `**/node_modules/**`) |
| `--ignore-pattern REGEX` | pomiń tokeny (np. `//\s*cpd-disable`) |
| `-r, --reporters LISTA` | `console,json,xml,csv,html,markdown,badge,sarif,codeclimate,openmetrics,ai,silent` |
| `-o, --output DIR` | katalog raportów plikowych |
| `-t, --threshold P` | maks. % duplikacji przed exit 1 |
| `--exit-code [N]` | exit N (domyślnie 1), gdy są klony |
| `--baseline FILE` / `--update-baseline` | plik odcisków; klony spoza niego = nowe / przepisz plik |
| `--fail-on-new-clones [N]` | exit 1, gdy > N nowych klonów (wymaga baseline) |
| `--baseline-from-ref REF` | efemeryczny baseline z drzewa gałęzi git (np. `origin/main`) |
| `-b, --blame` | wzbogać klony o `git blame` |
| `-z, --max-size` / `--workers` | limit rozmiaru pliku / liczba wątków |

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Pliki próbne: `src/a.js`, `src/b.js` (ten sam blok funkcji `przetworz` + linia różnicy), `src/c.js`
(ten sam algorytm, inne nazwy zmiennych).

### Przepis 1. Podstawowy skan katalogu (konsola)
```bash
jscpd src/ --min-tokens 20 --reporters console
```
Sprawdzono: **2 pliki, 1 klon, 8 zduplikowanych linii (44,44%), 42 tokeny (50%)**, czas ~45 ms.
Konsola pokazuje tabelę zbiorczą i lokalizacje klonów. To pierwszy krok oceny — ile w ogóle jest duplikacji.

### Przepis 2. Dobór czułości `--min-tokens`
```bash
jscpd src/ --min-tokens 50 --reporters console     # tylko duże, znaczące klony
jscpd src/ --min-tokens 15 --reporters console     # także drobne powtórzenia
```
**Kluczowa pułapka:** za wysoki `--min-tokens` daje „0 klonów" na kodzie, który jednak się powtarza —
mały blok (kilka krótkich linii) może nie osiągnąć progu. Sprawdzono: dwuwierszowa funkcja nie została
wykryta przy 15 tokenach. Zacznij od 50 (znaczące klony), zejdź do 20–30 przy audycie drobnej duplikacji.

### Przepis 3. Raport JSON do dalszej obróbki (`jq`)
```bash
jscpd src/ --min-tokens 20 --reporters json --output rap
jq '.statistics.total | {clones, duplicatedLines, percentage}' rap/jscpd-report.json
```
Sprawdzono: `jscpd-report.json` zawiera `statistics.total` z `clones`, `duplicatedLines`, `percentage`
oraz listę `duplicates` z lokalizacjami. To pomost do skryptów i własnych bramek (skill `jq`).

### Przepis 4. Raport HTML dla człowieka
```bash
jscpd src/ --min-tokens 20 --reporters html --output raport-jscpd
```
Generuje przeglądarkowy raport z podświetlonymi, powiązanymi blokami klonów — najczytelniejszy do
przeglądu z zespołem, kiedy trzeba wspólnie zdecydować, co wyekstrahować.

### Przepis 5. Bramka procentowa (`--threshold`)
```bash
jscpd src/ --min-tokens 20 --threshold 10 --reporters silent; echo $?    # 1: 50% > 10%
jscpd src/ --min-tokens 20 --threshold 60 --reporters silent; echo $?    # 0: 50% < 60%
```
Sprawdzono: `--threshold P` daje **exit 1**, gdy duplikacja przekracza P%, inaczej **0**. To najprostsza
bramka CI: „nie wpuszczaj kodu z duplikacją powyżej progu". `--reporters silent` wycisza wyjście, zostaje sam kod.

### Przepis 6. Klony Type-2 — skopiowane i przemianowane (`--ignore-identifiers`)
```bash
jscpd src/a.js src/c.js --min-tokens 20 --reporters console                       # 0 klonów
jscpd src/a.js src/c.js --min-tokens 20 --ignore-identifiers --reporters console  # 1 klon "renamed"
```
Sprawdzono: `a.js` i `c.js` mają ten sam algorytm, ale inne nazwy zmiennych — bez flagi jscpd nie widzi
klonu, z `--ignore-identifiers` wykrywa go jako `javascript, renamed` (44,44% linii). To łapie
najczęstszy realny copy-paste: skopiowany blok z pozmienianymi nazwami.

### Przepis 7. Klony różniące się tylko literałami (`--ignore-literals`)
```bash
jscpd src/ --min-tokens 20 --ignore-literals --reporters console
```
Traktuje wszystkie stałe tekstowe i liczbowe jak równe, więc wykrywa bloki różniące się tylko wartościami
(np. dwie prawie identyczne konfiguracje różniące się liczbami). Łączy się z `--ignore-identifiers`.

### Przepis 8. Zbliżone funkcje JS/TS po AST (Type-3, `--similarity`)
```bash
jscpd src/ -f javascript,typescript --similarity 0.85 --min-tokens 20 --reporters console
```
`--similarity 0.85` zgłasza pary funkcji JS/TS, których drzewa składni są w ≥85% podobne — near-miss
klony, które nie są dosłowną kopią, ale to samo z drobnymi zmianami. Domyślne `1` = tylko dokładne.
Działa dla JS/TS (wymaga parsera AST tych języków).

### Przepis 9. Pomijanie komentarzy i tryby (`--mode`)
```bash
jscpd src/ --min-tokens 20 --skip-comments --reporters console   # = --mode weak
jscpd src/ --min-tokens 20 --mode strict --reporters console
```
`--skip-comments` (alias `--mode weak`) nie liczy tokenów komentarzy — dwa bloki różniące się tylko
komentarzem są klonem. `strict` jest najostrzejszy. Wybór trybu zmienia, co jest „takim samym" kodem.

### Przepis 10. Baseline — utrwalenie stanu i wykrywanie NOWYCH klonów
```bash
jscpd src/ --min-tokens 20 --baseline .jscpd-baseline.json --update-baseline    # zapisz stan
# ...później, po zmianach:
jscpd src/ --min-tokens 20 --baseline .jscpd-baseline.json --fail-on-new-clones 0
```
`--update-baseline` zapisuje odciski obecnych klonów do pliku (wersjonowanego w repo). Kolejny przebieg z
`--fail-on-new-clones 0` daje exit 1 tylko dla klonów **nieobecnych w baseline** — pozwala żyć z istniejącym
długiem, ale blokować nowy. Standardowe podejście do wprowadzania jscpd w starym projekcie.

### Przepis 11. Baseline z gałęzi git (`--baseline-from-ref`)
```bash
jscpd src/ --min-tokens 20 --baseline-from-ref origin/main --fail-on-new-clones 0
```
Buduje efemeryczny baseline, skanując drzewo `origin/main` tą samą konfiguracją, i zgłasza klony nieobecne
w gałęzi bazowej. Nie wymaga trzymania pliku baseline — idealne do bramki pull requesta („czy ta gałąź
dodała duplikację względem main").

### Przepis 12. Wzbogacenie o `git blame`
```bash
jscpd src/ --min-tokens 20 --blame --reporters json --output rap
```
`--blame` dokłada do klonów informację, kto i kiedy wprowadził dany fragment (z `git blame`) — przydatne
przy ustalaniu, która kopia jest oryginałem, a która wklejeniem.

### Przepis 13. Ograniczenie formatów i pomijanie ścieżek
```bash
jscpd . -f javascript,typescript -i "**/node_modules/**,**/dist/**" --min-tokens 30 --reporters console
```
`-f` skanuje tylko wskazane języki, `-i` pomija katalogi (glob, po przecinku). Bez tego jscpd może liczyć
duplikację w wygenerowanym/zewnętrznym kodzie i zawyżać wynik.

### Przepis 14. Wyłączanie fragmentu z detekcji (`--ignore-pattern`)
```bash
jscpd src/ --min-tokens 20 --ignore-pattern "//\\s*cpd-disable" --reporters console
```
Tokeny pasujące do wzorca (tu znacznik `// cpd-disable` w kodzie) są pomijane — sposób, by świadomie
wyłączyć z raportu blok, którego duplikacja jest zamierzona (np. wygenerowany boilerplate).

### Przepis 15. Raport SARIF dla CI i codeclimate/GitLab
```bash
jscpd src/ --min-tokens 20 --reporters sarif --output rap
jscpd src/ --min-tokens 20 --reporters codeclimate --output rap    # alias: gitlab
jscpd src/ --min-tokens 20 --sarif-error-tokens 100 --reporters sarif --output rap
```
SARIF wczytują systemy przeglądu kodu (GitHub Code Scanning); `codeclimate` (alias `gitlab`) pasuje do
raportów jakości GitLaba. `--sarif-error-tokens 100` podnosi duże klony do poziomu „error" zamiast „warning".

### Przepis 16. Badge i Markdown do dokumentacji
```bash
jscpd src/ --min-tokens 20 --reporters badge,markdown --output rap
```
`badge` generuje odznakę z procentem duplikacji (do README), `markdown` tabelę do wklejenia w dokumentację
albo komentarz PR. Kilka reporterów naraz podaje się po przecinku.

### Przepis 17. Skan całego projektu z realistycznym progiem
```bash
jscpd . -f javascript,typescript,python -i "**/node_modules/**,**/.venv/**,**/dist/**" \
  --min-tokens 50 --reporters console,html,json --output raport-jscpd --threshold 5
```
Typowe użycie produkcyjne: skanuj cały projekt, pomiń zależności, próg 5% jako granica akceptacji, trzy
raporty naraz (konsola dla logu, HTML dla człowieka, JSON dla automatu). Exit 1 przy przekroczeniu progu.

### Przepis 18. Duży plik i wątki
```bash
jscpd src/ --min-tokens 30 --max-size 2mb --workers 8 --reporters console
```
`--max-size` podnosi domyślny limit 1 MB (pliki większe są pomijane), `--workers` ustawia liczbę wątków.
Na tym 16-rdzeniowym CPU domyślne auto zwykle wystarcza; ustawiaj ręcznie, gdy dzielisz maszynę z innym procesem.

### Przepis 19. Plik konfiguracyjny `.jscpd.json` (jeden zestaw ustawień dla projektu)
```bash
cat > .jscpd.json <<'JSON'
{ "minTokens": 20, "ignore": ["**/node_modules/**","**/dist/**"], "reporters": ["console","html"], "threshold": 5 }
JSON
jscpd src/ -c .jscpd.json
```
Sprawdzono: `-c .jscpd.json` wczytuje `minTokens`, `ignore`, `reporters`, `threshold` z pliku — jscpd
wypisuje `Using config from .jscpd.json`. To sposób na jeden, wersjonowany zestaw ustawień dla projektu,
zamiast powtarzać długą listę flag w każdym wywołaniu i w CI. Flagi z wiersza poleceń nadpisują config.

### Przepis 20. Metryki OpenMetrics/Prometheus i Markdown do PR
```bash
jscpd src/ --min-tokens 20 -r openmetrics --output rap    # rap/jscpd-metrics.txt (Prometheus)
jscpd src/ --min-tokens 20 -r markdown --output rap        # rap/*.md do komentarza PR
```
Sprawdzono: `openmetrics` generuje `jscpd-metrics.txt` w formacie Prometheusa (do zbierania trendu
duplikacji w czasie), a `markdown` czytelny raport z nagłówkiem `Found N exact clones with …%`. Reporterów
podaje się kilka po przecinku i wszystkie trafiają do `--output`.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `bramka` | **komplementarne**: bramka uruchamia testy i lint (ruff/oxlint/go vet/cargo) na zmianie; jscpd mierzy duplikację, której bramka nie sprawdza. W CI puszczaj oba: bramka na poprawność, jscpd `--threshold`/`--baseline-from-ref` na dług copy-paste |
| `git` | `--baseline-from-ref origin/main` i `--blame` (przepisy 11–12) — bramka duplikacji dla pull requesta |
| `jq` | obróbka `--reporters json` (przepis 3) do własnych progów i zestawień |
| `difft` | porównanie dwóch konkretnych wersji; jscpd szuka powtórzeń w zbiorze (rozłączne zadania) |
| `rg` | szybkie wyszukanie wzorca tekstu; jscpd operuje na tokenach kodu |
| CI (SARIF/codeclimate) | raporty do GitHub Code Scanning i GitLab (przepis 15) |

## 7. Wydajność

- Silnik Rust: skan przykładowego katalogu **~45 ms**, JSON **~18 ms**. Na realnych projektach jscpd jest
  szybki i wielowątkowy (`--workers`, domyślnie auto na wszystkich rdzeniach).
- **`--min-tokens` to główny regulator** czasu i liczby wyników: niższy próg = więcej par do porównania =
  wolniej i więcej (często błahych) klonów. 50 to rozsądny start dla znaczącej duplikacji.
- `--similarity` (Type-3, AST) jest droższe niż detekcja tokenowa — włączaj świadomie dla JS/TS, nie na cały skan.
- Domyślne pomijanie plików > 1 MB (`--max-size`) i respektowanie `.gitignore` chronią przed skanowaniem
  wygenerowanego/zewnętrznego kodu, który zawyżałby duplikację i czas.
- **Interpretacja wyniku ważniejsza niż sama liczba.** Wysoki procent duplikacji nie zawsze znaczy zły
  kod: powtarzalne testy, wygenerowane modele, boilerplate frameworka bywają „duplikacją" z natury. Dlatego
  zaczynaj od `--min-tokens 50` (znaczące bloki), pomijaj wygenerowane ścieżki `-i`, a zamierzoną
  duplikację wyłączaj `--ignore-pattern`/`cpd-disable`. Cel to wychwycić realny copy-paste do ekstrakcji,
  nie ścigać każdy powtórzony wiersz.
- W trybie bramki na starym projekcie **nie zaczynaj od zerowego progu** — ustal baseline (przepis 10)
  albo próg wyższy niż obecny stan i dokręcaj z czasem, inaczej pierwszy przebieg zablokuje wszystko.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „0 klonów", choć kod się powtarza | za wysoki `--min-tokens` (mały blok poniżej progu) | zejdź do 20–30 (przepis 2) |
| za mało plików w raporcie | domyślne respektowanie `.gitignore` | `--no-gitignore` albo popraw `.gitignore` |
| duplikacja zawyżona | skanowane `node_modules`/`dist`/wygenerowane | `-i "**/node_modules/**,…"`, `-f` na właściwe języki |
| „skopiowane i przemianowane" nie wykryte | domyślnie tylko Type-1 (dokładne) | `--ignore-identifiers` (Type-2, przepis 6) |
| near-miss JS/TS nie wykryte | `--similarity` domyślnie 1 (tylko dokładne) | `--similarity 0.85` (przepis 8) |
| bramka nie przerywa mimo klonów | brak `--threshold`/`--exit-code` | dodaj `--threshold P` lub `--exit-code` |
| baseline nie działa | brak pliku albo `--fail-on-new-clones` bez baseline | najpierw `--update-baseline`, potem porównuj |
| duży plik pominięty | domyślny limit `--max-size 1mb` | `--max-size 2mb` (przepis 18) |

## 9. Checklista

- [ ] `--min-tokens` dobrany (start 50; niżej przy audycie drobnej duplikacji).
- [ ] Zakres skanu ograniczony: `-f` właściwe języki, `-i` bez `node_modules`/`dist`/`.venv`.
- [ ] Klony przemianowane/near-miss: rozważ `--ignore-identifiers` i `--similarity` (JS/TS).
- [ ] Bramka CI: `--threshold P` lub `--baseline-from-ref origin/main --fail-on-new-clones 0`.
- [ ] Raport dla ludzi (HTML) i dla automatu (JSON/SARIF) — `--output` do `$TMPDIR`/projektu.
- [ ] Baseline (jeśli używany) wersjonowany w repo, nie w `$TMPDIR`.
- [ ] jscpd obok `bramka` (poprawność), nie zamiast; wynik → decyzja o ekstrakcji przez człowieka.
- [ ] Próby i raporty w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Skan i czułość (10 min).** Przepisy 1–2: konsola, `--min-tokens`, pułapka „0 klonów".
2. **Raporty.** Przepisy 3–4, 16: JSON+`jq`, HTML, badge/markdown.
3. **Bramki CI.** Przepisy 5, 17: `--threshold`, `--exit-code`, skan całego projektu z progiem.
4. **Klasy klonów.** Przepisy 6–9: Type-2 (`--ignore-identifiers`), literały, Type-3 (`--similarity`), tryby.
5. **Baseline i git.** Przepisy 10–12: baseline, `--fail-on-new-clones`, `--baseline-from-ref`, `--blame`.
6. **Zakres, config i CI.** Przepisy 13–15, 18–20, sekcja 6: `-f`/`-i`, `--ignore-pattern`,
   `.jscpd.json`, SARIF/codeclimate/openmetrics, `--max-size`/`--workers`; jscpd obok `bramka` w potoku.

Dobra kolejność wdrożenia w projekcie: (1) jednorazowy skan `--reporters console,html` dla oceny stanu;
(2) ustalenie `.jscpd.json` z rozsądnym `minTokens` i `ignore`; (3) baseline istniejącego długu; (4) w
CI `--baseline-from-ref origin/main --fail-on-new-clones 0`, żeby blokować nowy copy-paste bez walki ze
starym; (5) okresowy przegląd raportu HTML z zespołem i ekstrakcja największych klonów do wspólnego kodu.

## 11. Licencja

jscpd — **MIT**: bez ograniczeń użycia komercyjnego, dowolna modyfikacja i redystrybucja pod warunkiem
zachowania noty. Wersja 5.2.0 (silnik Rust) na tym serwerze obsługuje pełny zakres reporterów i klas
klonów użytych w przepisach powyżej.
