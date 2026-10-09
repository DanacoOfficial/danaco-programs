---
name: difft
description: "Porównuje dwa pliki po strukturze składni (AST, Tree-sitter, 66 języków), nie po wierszach tekstu — pokazuje realną zmianę w kodzie (np. dodany parametr funkcji) zamiast zaszumionego diffu wierszowego, gdy przeformatowanie przesunęło linie. Sięgaj po ten skill przy „porównaj te dwie wersje kodu\", „co się realnie zmieniło w tym pliku\", „diff, który rozumie składnię\", „git diff jest nieczytelny po refaktoryzacji/przeformatowaniu\", „porównaj konfigurację/JSON/YAML strukturalnie\", „bramka warunkowa: czy kod się realnie zmienił\". Uzupełnienie, nie zamiennik: do zwykłego tekstu wystarczy `diff`, do aplikowalnej łatki `diff -u`/`git diff`; difft ma przewagę tam, gdzie zmiana wcięć, formatowania albo kolejności zalewa zwykły diff szumem."
license: difft (Difftastic) — MIT — bez ograniczeń użycia komercyjnego.
---

# difft (Difftastic) — diff rozumiejący składnię

## 1. Do czego służy, kiedy sięgać, a kiedy nie

`difft` parsuje oba porównywane pliki do drzewa składniowego (Tree-sitter, 66 języków w wersji 0.70.0)
i liczy różnicę na poziomie węzłów AST, nie wierszy tekstu. Efekt: przeformatowanie pliku
(`black`/`prettier`/`ruff format`) albo przesunięcie linii przez dodanie importu na górze nie generuje
fałszywego „zmieniono wszystko" — widać wyłącznie węzły, które faktycznie zmieniły się semantycznie.

**Mocne strony na tym serwerze:**
- Czytelny przegląd po dużych refaktoryzacjach i przeformatowaniach, gdzie `git diff` daje ścianę
  czerwono-zielonych linii.
- Widok side-by-side z kolorowaniem składni — szybka ocena „co się realnie zmieniło".
- Wpina się jako zewnętrzny silnik diff gita (`GIT_EXTERNAL_DIFF=difft`) bez zmiany reszty przepływu.
- Bezpieczny fallback dla plików binarnych i nierozpoznanych — nie zasypuje ekranu śmieciem.
- Jedno narzędzie dla całego stosu Danaco: Python, TS/JS, Go, Rust, JSON, YAML, HTML, CSS, Bash, SQL.

**Kiedy NIE używać i czym zastąpić:**
- **Proza/Markdown bez struktury kodu** → `diff` jest szybszy i wystarczy.
- **Aplikowalna łatka** (`git apply`, `patch`) → difft **nie generuje** unified diff; do łatek `diff -u`
  albo `git diff`. difft służy do czytania różnicy przez człowieka, nie do produkowania `.patch`.
- **Bardzo duże/złożone pliki** (> `--byte-limit` 1 MB lub > `--graph-limit`) → difft po cichu spada
  do diffu liniowego, więc przewaga strukturalna znika. Wtedy albo `diff`, albo świadome podniesienie limitów.
- **Stabilny kontrakt maszynowy** → wyjście `--display json` jest oficjalnie niestabilne (wymaga
  `DFT_UNSTABLE=yes`) i może się zmienić między wersjami; do trwałej integracji parsuj `jq`/`yq` same dane.

**Zamienniki na serwerze:** `diff` (prosty, szybki, łatki), `git diff`/`git log -p` (historia,
standardowy format), `jq`/`yq` (semantyczne porównanie danych przez normalizację, inne podejście niż wizualny diff).

**Konkretny przykład przewagi.** `ruff format` albo `prettier` przeformatował plik: pozawijał długie
linie, zmienił cudzysłowy, przesunął nawiasy. `git diff` pokazuje wtedy dziesiątki zmienionych linii,
w których tonie jedna realna zmiana — np. dodany argument funkcji. `difft` porówna drzewa składni obu
wersji i pokaże wyłącznie ten jeden dodany węzeł-argument; reszta (formatowanie) nie jest różnicą w AST,
więc się nie pojawia. To jest właściwe zastosowanie: przegląd zmiany logiki oddzielonej od kosmetyki.

## 2. Ścieżki na serwerze

```
difft --version        # Difftastic 0.70.0 (rev 8033439, 2026-08-07)
command -v difft         # /danaco-nexus/danaco-programs/bin/difft
```

`/danaco-nexus/danaco-programs/bin/difft` to **dowiązanie** do `/danaco-nexus/danaco-programs/kod/narzedzia/difft` — pojedynczy
plik binarny Rust, bez modeli ani danych zewnętrznych. Jest na PATH przez `sciezki.sh`, więc wołaj po
prostu `difft`. Rejestr: `/danaco-nexus/danaco-programs/katalog/rejestr/kod.json`, dział `kod`, status „dziala",
próba `difft --version`. Praca bez okna, wyłącznie CPU.

## 3. Pliki tymczasowe i cache

- difft **nie ma pamięci podręcznej ani plików tymczasowych** — czyta dwie podane ścieżki (albo pliki,
  które podsuwa mu git przez `GIT_EXTERNAL_DIFF`) i pisze na standardowe wyjście. Nic sam nie zapisuje.
- Przy `GIT_EXTERNAL_DIFF=difft` to **git** tworzy tymczasowe kopie wersji porównywanych plików i
  podaje difftowi ich ścieżki jako argumenty; difft ich nie utrzymuje.
- Raporty i pliki próbne trzymaj w `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/$USER/tmp`), nie w projekcie ani `~`.
  Zapis raportu do pliku wymaga `--color never` (usuwa kody ANSI) i jawnego `--width` (sekcja 5).

## 4. Przegląd opcji

| Flaga (i zmienna) | Działanie |
|---|---|
| `--display MODE` | `side-by-side` (domyślny), `side-by-side-show-both`, `inline` (jedna kolumna), `json` |
| `--exit-code` (`DFT_EXIT_CODE`) | kod wyjścia `1`, gdy są zmiany składniowe; `0`, gdy brak — do bramek |
| `--check-only` (`DFT_CHECK_ONLY`) | tylko „czy są zmiany", bez liczenia diffu — znacznie szybsze |
| `--ignore-comments` | pomija komentarze przy porównaniu — reaguj tylko na zmianę logiki |
| `--skip-unchanged` | nic nie wypisuj dla niezmienionych plików — do porównań katalogów |
| `--context N` (`DFT_CONTEXT`, 3) | liczba wierszy kontekstu wokół zmiany |
| `--width N` (`DFT_WIDTH`) | szerokość kolumn; poza terminalem podawaj jawnie |
| `--color WHEN` (`DFT_COLOR`, auto) | `always`/`auto`/`never`; `never` do zapisu do pliku |
| `--syntax-highlight on/off` | kolorowanie składni |
| `--tab-width N` (4) | ile spacji to tabulator |
| `--override 'GLOB:JĘZYK'` | wymuś język dla nietypowego rozszerzenia (powtarzalne; `DFT_OVERRIDE_1..9`) |
| `--override-binary GLOB` | wymuś traktowanie jako plik binarny |
| `--strip-cr on/off` (on) | usuń `\r` przed porównaniem (pliki z CRLF) |
| `--byte-limit` / `--graph-limit` | progi, powyżej których difft spada na diff liniowy |
| `--parse-error-limit` | próg błędów parsowania, po którym plik jest traktowany jak tekst |
| `--sort-paths` | stabilna kolejność plików przy porównaniu katalogów |
| `--list-languages` | pełna lista 66 wspieranych języków z rozszerzeniami |

## 5. Przepisy krok po kroku (sprawdzone 29.09.2026)

Pliki próbne: `a.py`/`b.py` — realna zmiana sygnatury (`def f(a, b)` → `def f(a, b, c=0)` i użycie).

**Jak czytać wyjście side-by-side.** Nagłówek to `nazwa --- Język` (np. `b.py --- Python`) — potwierdza,
że difft rozpoznał język i porównuje strukturalnie (gdyby było `Text`, spadł na diff liniowy). Lewa
kolumna to stara wersja, prawa nowa, z niezależnymi numerami linii wyrównanymi po wspólnej treści.
Podświetlone fragmenty w linii to dokładnie te węzły składni, które się zmieniły; niezmienione otoczenie
jest przygaszone. Gdy zmiana to same dodania albo same usunięcia, difft zwija widok do jednej kolumny.

### Przepis 1. Domyślne porównanie side-by-side
```bash
difft a.py b.py
```
Czytelna tabela dwukolumnowa z numerami linii — widać dodany parametr `c=0` i zmienione wywołanie,
bez szumu z przesunięcia linii. Jeśli zmiana to same dodania albo same usunięcia, difft zwija to do
jednej kolumny.

### Przepis 2. Tryb inline (bliższy klasycznemu diffowi)
```bash
difft --display inline a.py b.py
```
Jedna kolumna, wygodniejsza przy wąskim terminalu albo w logu. `side-by-side-show-both` wymusza dwie
kolumny nawet dla czystych dodań/usunięć.

### Przepis 3. Bramka: czy plik się realnie zmienił (`--exit-code --check-only`)
```bash
difft --exit-code --check-only a.py b.py; echo $?
```
Sprawdzono: kod **1** dla realnej różnicy, **0** dla identycznej pary. `--check-only` pomija liczenie
diffu (szybsze), więc to idealny warunek przed cięższym krokiem („uruchom testy tylko, jeśli kod się zmienił").

### Przepis 4. Ignorowanie zmian tylko w komentarzach
```bash
difft --ignore-comments --exit-code --check-only c.py d.py; echo $?
```
Sprawdzono: kod **0** mimo zmienionej treści komentarza — bramka reaguje tylko na zmianę logiki, nie na
poprawki opisowe czy TODO.

### Przepis 5. Raport do pliku (bez terminala)
```bash
difft --color never --width 120 --tab-width 2 a.py b.py > "$TMPDIR/raport.txt"
```
Poza terminalem difft nie wykryje szerokości automatycznie — podawaj `--width` jawnie w automatyzacji,
inaczej zawijanie zależy od tego, skąd proces został wywołany. `--color never` usuwa kody ANSI z pliku.

### Przepis 6. Wynik JSON do przetwarzania maszynowego
```bash
DFT_UNSTABLE=yes difft --display json a.py b.py | jq '.[0].chunks | length'
```
Sprawdzono: bez `DFT_UNSTABLE=yes` difft odmawia i wypisuje ostrzeżenie o niestabilności formatu.
Struktura: `aligned_lines` (mapowanie linii stary↔nowy) i `chunks` ze zmianami po znakach
(`start`/`end`/`content`/`highlight`). Nadaje się do własnego podświetlenia, ale nie jako trwały kontrakt.

### Przepis 7. Jako silnik diff w gicie (jednorazowo)
```bash
GIT_EXTERNAL_DIFF=difft git diff --ext-diff
GIT_EXTERNAL_DIFF=difft git diff HEAD~1 -- src/
```
Sprawdzono: git wywołuje difft zamiast wbudowanego diffu i pokazuje strukturalny side-by-side dla plików
śledzonych. To najczęstsze produkcyjne użycie — przegląd zmian przed commitem.

### Przepis 8. Stałe ustawienie difft w repozytorium (tylko lokalnie)
```bash
git config --local diff.external difft      # tylko w repozytorium zadania, NIE globalnie
git diff --ext-diff
```
`--local` zapisuje do `.git/config` bieżącego repozytorium. **Nie ustawiaj globalnie** — zasady serwera
zabraniają zmian poza katalogiem zadania, a `~/.gitconfig` jest i tak zamknięty do zapisu (dział „Pułapki").

### Przepis 9. Wymuszenie języka dla nietypowego rozszerzenia
```bash
difft --override='*.config:Python' e.config f.config
```
Plik `.config` z kodem Pythona zostaje sparsowany jako Python. Bez override difft rozpoznaje język po
rozszerzeniu (`--list-languages`); nieznane rozszerzenie spada do diffu liniowego **po cichu**, bez ostrzeżenia.

### Przepis 10. Pliki binarne — bezpieczny fallback
```bash
difft bin1.dat bin2.dat
```
Wynik w stylu `Binary file modified (old: 200 B, new: 200 B).` — difft nie parsuje losowych bajtów jako
kodu. `--override-binary GLOB` wymusza takie traktowanie dla wybranych wzorców.

### Przepis 11. Porównanie katalogów z pominięciem niezmienionych
```bash
difft --skip-unchanged --sort-paths katalog_stary/ katalog_nowy/
```
Przy podaniu dwóch katalogów difft porównuje pliki parami; `--skip-unchanged` eliminuje puste sekcje
plików bez zmian, a `--sort-paths` daje stabilną kolejność (powtarzalny log). Skraca wynik przy wielu plikach.

### Przepis 12. Wydajność na dużym pliku
```bash
/usr/bin/time -v difft --color never ba.py bb.py 2>&1 | grep Elapsed
```
Sprawdzono: plik 3000 funkcji z jedną dodaną funkcją — **0,07 s**. Strukturalne porównanie lokalizuje
dokładnie zmieniony węzeł bez ręcznego przeszukiwania.

### Przepis 13. Lista wspieranych języków (sprawdź przed założeniem)
```bash
difft --list-languages | grep -iE '^(Python|TypeScript|JSON|YAML|Rust|Go|CSS|HTML|Bash|SQL)'
```
Sprawdzono: w wersji 0.70.0 lista ma **66 języków** — cały stos backendu i frontu Danaco jest wspierany
natywnie, bez `--override`. Przy nowym, mniej popularnym formacie sprawdź listę, zanim założysz, że diff będzie strukturalny.

### Przepis 14. Kontekst i pliki z CRLF
```bash
difft --context 6 a.py b.py           # więcej linii wokół zmiany
difft --strip-cr on plik_crlf.txt plik_lf.txt   # nie pokazuj różnicy samych końców linii
```
`--context` steruje ilością otoczenia zmiany; `--strip-cr on` (domyślne) ignoruje różnicę CRLF↔LF, więc
plik z Windowsa nie wygląda jak „zmieniony w całości".

### Przepis 15. Porównanie JSON po strukturze, nie po ułożeniu kluczy
```bash
difft j1.json j2.json
```
Sprawdzono na `{"b":2,"a":1,"c":[1,2]}` vs `{"a":1,"c":[1,2,3],"b":2}`: difft rozpoznaje format `JSON`
i pokazuje realną zmianę (dodane `3` w tablicy `c`), pomijając samo przetasowanie kluczy `a`/`b`. To
przewaga nad `diff` przy konfiguracjach generowanych przez różne narzędzia, które ustawiają klucze w
innej kolejności. Alternatywa czysto danymi: `jq -S` + `diff` (skill `jq`, przepis 21).

### Przepis 16. Porównanie YAML (konfiguracje, manifesty)
```bash
difft y1.yaml y2.yaml
```
Sprawdzono: difft (`--- YAML`) pokazuje zmianę `port: 8080 → 9090` i dodany element listy `- backend`,
z wyrównaniem numerów linii. Naturalne przy przeglądzie zmian w plikach konfiguracyjnych i manifestach
przed wdrożeniem, gdzie wcięcia i kolejność łatwo zaszumiają zwykły diff.

### Przepis 17. Strukturalny przegląd historii gita
```bash
GIT_EXTERNAL_DIFF=difft git log -p --ext-diff -3 -- src/
```
Sprawdzono: git pokazuje każdą rewizję ze strukturalnym diffem difft zamiast wbudowanego. Wygodne przy
audycie „co się realnie zmieniło w tych funkcjach na przestrzeni kilku commitów", zwłaszcza po commitach
mieszających zmianę logiki z przeformatowaniem.

### Przepis 18. Wiele reguł języka w automatyzacji (`DFT_OVERRIDE_*`)
```bash
export DFT_OVERRIDE='CustomFile:json'
export DFT_OVERRIDE_1='*.tpl:html'
export DFT_OVERRIDE_2='*.c:text'
difft a.tpl b.tpl
```
Sprawdzono: `DFT_OVERRIDE` i `DFT_OVERRIDE_1..9` ustawiają reguły rozpoznawania języka bez powtarzania
`--override` w każdym wywołaniu — do stałej konfiguracji w skrypcie albo w środowisku CI. Pierwsza pasująca reguła wygrywa.

### Przepis 19. Pliki z błędami składni — łagodna degradacja
```bash
difft e1.py e2.py            # oba pliki z niedokończoną składnią
```
Sprawdzono: difft nadal pokazuje side-by-side dla plików, których Tree-sitter nie sparsuje w pełni
(robi, co się da). Powyżej `--parse-error-limit` plik jest traktowany jak zwykły tekst — dzięki temu
niekompletny albo uszkodzony kod nie wywraca porównania, tylko traci strukturalność.

### Przepis 20. Porównanie gałęzi i konkretnych rewizji
```bash
GIT_EXTERNAL_DIFF=difft git diff main..HEAD -- src/        # zmiany gałęzi względem main
GIT_EXTERNAL_DIFF=difft git diff HEAD~3 HEAD -- plik.py     # ostatnie trzy commity na pliku
GIT_EXTERNAL_DIFF=difft git show HEAD -- plik.py            # jedna rewizja
```
Wszystkie standardowe selektory gita (`A..B`, `HEAD~N`, `git show`, `-- ścieżka`) działają z difftem
jako silnikiem — nie trzeba uczyć się osobnej składni. To codzienne narzędzie do przeglądu przed
`bramka --przed-scaleniem`: najpierw obejrzyj zmianę strukturalnie, potem puść maszynową bramkę.

### Przepis 21. Zwięzły diff bez kontekstu (`--context 0`)
```bash
difft --context 0 a.py b.py
```
`--context 0` pokazuje tylko zmienione węzły, bez otaczających linii — najkrótszy możliwy przegląd,
gdy interesuje wyłącznie „które linie ruszone". Odwrotnie, `--context 8` daje szersze otoczenie przy
przeglądzie trudnej zmiany. Domyślne `3` to zwykle dobry kompromis.

## 6. Integracja z innymi programami serwera

| Program | Połączenie |
|---|---|
| `git` | `GIT_EXTERNAL_DIFF=difft git diff` — strukturalny przegląd zmian (przepisy 7–8) |
| `bramka` | **komplementarne, nie wywołują się nawzajem**: `bramka` wyznacza pliki dotknięte zmianą przez `git diff <od>` i puszcza na nich testy/lint; `difft` służy człowiekowi do *obejrzenia* tego samego zestawu zmian przed `bramka --przed-scaleniem`. `--exit-code --check-only` może być tanią bramką „czy w ogóle coś się zmieniło" przed cięższym krokiem |
| `jq` | `DFT_UNSTABLE=yes difft --display json … | jq …` — maszynowa obróbka wyniku (przepis 6) |
| `diff`/`patch` | difft do czytania, `diff -u` do produkcji aplikowalnej łatki (podział ról) |
| `ruff format`, `prettier` | typowe źródło „szumu formatowania", który difft pomija — pokazuje realną zmianę logiki po przeformatowaniu |
| `lefthook`/haki | `difft --exit-code --check-only` jako warunek w haku, gdy ma reagować na realną zmianę kodu |

## 7. Wydajność

- Typowe pliki źródłowe (setki–tysiące linii): dziesiątki–setki milisekund. Zmierzone: 3000 funkcji =
  **0,07 s**, para `a.py`/`b.py` = poniżej 0,1 s.
- `--check-only` jest wyraźnie szybsze od pełnego diffu — używaj go w bramkach, gdzie liczy się tylko fakt zmiany.
- Powyżej `--byte-limit` (1 MB) i `--graph-limit` difft **po cichu** przechodzi na diff liniowy, chroniąc
  przed eksplozją czasu/pamięci na wielkich lub patologicznie zagnieżdżonych plikach. Świadome podniesienie
  limitów przywraca strukturalność kosztem czasu.
- Praca w pełni na CPU, jednowątkowo per para plików; przy porównaniu katalogu difft idzie plik po pliku.
- Koszt strukturalnego diffu rośnie z rozmiarem grafu składni, nie tylko z liczbą linii — plik o bardzo
  głębokim, gęstym zagnieżdżeniu (np. wygenerowany, jednolinijkowy JSON na megabajty) potrafi trafić w
  `--graph-limit` szybciej niż zwykły kod tej samej wielkości. Wtedy difft świadomie rezygnuje ze
  strukturalności, żeby nie liczyć w nieskończoność.
- Do bramek w pętli po wielu plikach `--check-only` + `--skip-unchanged` daje najkrótszy czas i najczystszy
  log: difft w ogóle nie liczy diffu tam, gdzie nie ma zmian, i nic nie wypisuje dla plików identycznych.
- `GIT_EXTERNAL_DIFF=difft` na dużym `git diff` jest wolniejsze niż wbudowany diff gita (difft parsuje
  każdą parę), więc do szybkiego skanu wielu plików zostaw domyślny diff, a difft włączaj do przeglądu
  konkretnych, ważnych zmian.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| diff wygląda jak zwykły liniowy, bez struktury | nierozpoznane rozszerzenie albo plik > `--byte-limit` | `--override='*.ext:Język'`; dla dużych podnieś `--byte-limit`/`--graph-limit` |
| `JSON output is an unstable feature…` zamiast danych | brak `DFT_UNSTABLE=yes` | `DFT_UNSTABLE=yes difft --display json …` |
| różne zawijanie w logu między uruchomieniami | brak terminala, difft nie zna szerokości | podaj `--width` jawnie (przepis 5) |
| kody ANSI w zapisanym pliku | domyślne `--color auto` przy przekierowaniu | `--color never` |
| cały plik z Windowsa jako „zmieniony" | różnica CRLF↔LF | `--strip-cr on` (domyślne) — sprawdź, czy nie wyłączone |
| difft nie generuje `.patch` | to nie jego rola | `diff -u`/`git diff` do łatek |
| `git diff` nie używa difft | brak `--ext-diff` albo `GIT_EXTERNAL_DIFF` | ustaw zmienną lub `git config --local diff.external difft` |
| próba `git config --global` | `~/.gitconfig` zamknięty do zapisu | tylko `--local` w repozytorium zadania |

## 9. Checklista

- [ ] Format pliku jest na liście `--list-languages`; nietypowe rozszerzenie → `--override`.
- [ ] Do bramki: `--exit-code` (i `--check-only`, gdy liczy się tylko fakt zmiany).
- [ ] Zapis do pliku: `--color never` + jawne `--width`.
- [ ] JSON tylko z `DFT_UNSTABLE=yes` i bez traktowania formatu jako trwałego kontraktu.
- [ ] Ustawienie w gicie tylko `--local`, nigdy globalnie (i `~/.gitconfig` jest zamknięty).
- [ ] Do łatki użyj `diff -u`/`git diff`, nie difft.
- [ ] Duży plik → świadomość fallbacku na diff liniowy powyżej limitów.
- [ ] Próby i raporty w `$TMPDIR`, nie w projekcie ani `~`.

## 10. Ścieżka nauki

1. **Podstawa (10 min).** Przepisy 1–2: side-by-side vs inline, jak czytać kolumny i numery linii.
2. **Bramki.** Przepisy 3–4: `--exit-code`, `--check-only`, `--ignore-comments`; wpięcie w warunek powłoki.
3. **Praca z gitem.** Przepisy 7–8: `GIT_EXTERNAL_DIFF`, `git diff --ext-diff`, `git config --local`.
4. **Automatyzacja.** Przepisy 5–6: raport do pliku (`--color never`, `--width`), JSON z `DFT_UNSTABLE`.
5. **Dane i konfiguracje.** Przepisy 15–16: strukturalny diff JSON i YAML (zmiana wartości vs
   przetasowanie kluczy), porównanie z `jq -S`.
6. **Historia i gałęzie.** Przepisy 17, 20: `git log -p --ext-diff`, `git diff main..HEAD`, `git show`.
7. **Przypadki brzegowe.** Przepisy 9–11, 14, 18–19, 21: `--override`/`DFT_OVERRIDE_*`, pliki binarne,
   katalogi, CRLF, błędy składni, kontekst 0/8.
8. **Miejsce w potoku.** Sekcja 6: difft do przeglądu zmian przez człowieka, `bramka` do maszynowej
   bramki tego samego zestawu zmian przed scaleniem; `diff -u`/`git diff` do aplikowalnych łatek.

## 11. Licencja

difft (Difftastic) — **MIT**: bez ograniczeń użycia komercyjnego, dowolna modyfikacja i redystrybucja
pod warunkiem zachowania noty. Silnik parsowania (Tree-sitter i gramatyki języków) rozprowadzany jest
również na licencjach permisywnych (głównie MIT/Apache-2.0) — brak dodatkowych zobowiązań przy korzystaniu
z gotowego binarium na tym serwerze.
