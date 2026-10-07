# Materiały uzupełniające — porównanie narzędzi i przykłady konfiguracji

Ten plik uzupełnia `SKILL.md` paczki `jakosc-i-bezpieczenstwo-repozytorium`. Zawiera: tabelę wyboru
narzędzia wg problemu klienta (z sąsiednimi narzędziami serwera dla kontrastu międzyjęzykowego),
przykład `.editorconfig` łagodzący rygorystyczny domyślny styl `ktlint`, prawdziwą (nie zgadywaną)
gramatykę pliku grupującego dla `code-maat -g`, potwierdzony testem sposób wyciszania pojedynczego
ustalenia `zizmor` komentarzem w pliku workflow, oraz pełną, zweryfikowaną tabelę wszystkich metryk
`git-sizer --json`.

## 1. Który problem repozytorium → które narzędzie serwera

| Pytanie klienta | Narzędzie z tej paczki | Narzędzia sąsiednie serwera (inny język/oś) |
|---|---|---|
| Czy nasze CI (GitHub Actions) da się zhakować przez PR? | `zizmor` | — (unikatowe na serwerze dla tej warstwy) |
| Czy styl kodu Java jest spójny przed scaleniem? | `checkstyle` | `eslint` (JS/TS), `ruff` (Python), `golangci-lint`/`gofmt` (Go), `cargo-clippy`/`rustfmt` (Rust), `ktlint` (Kotlin) |
| Czy styl kodu Kotlin jest spójny, czy da się auto-poprawić? | `ktlint` | jw. |
| Które pliki repozytorium są najbardziej ryzykowne (często zmieniane)? | `code-maat -a revisions` | `scc` (rozmiar/złożoność, nie historia) |
| Które pliki zmieniają się razem mimo braku widocznej zależności? | `code-maat -a coupling` | `depcruise`/`madge` (zależności z importów, oś strukturalna, nie czasowa) |
| Kto faktycznie zna dany moduł (do przydziału code review)? | `code-maat -a authors`/`-a author-churn` | `git log --follow`/`git blame` ręcznie, znacznie wolniej |
| Czy repozytorium nie jest rozdęte przed migracją/klonowaniem? | `git-sizer` | `du -sh .git`, `git count-objects -v` (surowe liczby bez oceny progu) |
| Repozytorium jest rozdęte — jak to naprawić? | (git-sizer tylko diagnozuje) | `git-filter-repo` (czyszczenie historii), `git-lfs` (duże pliki na przyszłość) |
| Nagłówki C++ — co zbędne, czego brakuje? | `include-what-you-use`/`iwyu_tool` | brak bezpośredniego odpowiednika na serwerze dla tej konkretnej funkcji |
| Migracja PostgreSQL — czy zablokuje produkcję? | `squawk` | próba na kopii bazy przez `psql`/`pg_dump` (dynamiczna, nie statyczna) |
| Sekrety zapisane wprost w repozytorium/historii? | — (żadne z siódemki) | `gitleaks`, `trufflehog` |
| Podatności w zależnościach (npm/pip/go/cargo)? | — | `osv-scanner`, `trivy`, `grype` |
| Ogólne wzorce błędów/bezpieczeństwa w dowolnym języku? | — | `semgrep`/`pysemgrep` |
| Dockerfile poprawny? | — | `hadolint` |
| Duplikacja kodu między plikami? | — | `jscpd`, `dupl` (Go) |
| Martwy kod / nieużywane eksporty? | — | `knip` (TS/JS), `deadcode` (Go) |

## 2. `.editorconfig` łagodzący domyślny styl `ktlint`

Domyślny styl `standard` (sekcja 6.4 `SKILL.md`) rozbija każdą sygnaturę wieloparametrową na wiele
linii i wymusza zapis wyrażeniowy. Jeśli klient ma istniejący duży projekt i chce włączyć `ktlint`
stopniowo, bez przepisywania tysięcy sygnatur na starcie, złagodź konkretne reguły w
`.editorconfig` w katalogu głównym projektu (ktlint czyta `.editorconfig` automatycznie, nie trzeba
podawać flagi):

```ini
[*.{kt,kts}]
# Nie wymuszaj rozbicia sygnatury na wiele linii wyłącznie z powodu liczby parametrów.
ktlint_standard_function-signature = disabled
ktlint_standard_class-signature = disabled
# Pozwól na blok z return zamiast wymuszania zapisu wyrażeniowego.
ktlint_standard_function-expression-body = disabled
# Zostaw włączone reguły odstępów - to bezpieczne, mechaniczne poprawki bez ryzyka.
ktlint_standard_op-spacing = enabled
ktlint_standard_colon-spacing = enabled
ktlint_standard_comma-spacing = enabled
```

**Wynik próby** na tym samym pliku `Faktura.kt` co w sekcji 5.6/5.7 `SKILL.md`: z tym
`.editorconfig` w katalogu `ktlint "src/**/*.kt"` przestał zgłaszać `standard:class-signature`,
`standard:function-signature` i `standard:function-expression-body` — dokładnie te trzy grupy
zniknęły z wyjścia. Wszystkie pozostałe naruszenia ze złagodzonego pliku (`standard:colon-spacing`
×3, `standard:op-spacing` ×3, `standard:comma-spacing`, `standard:curly-spacing`,
`standard:function-return-type-spacing`, `standard:function-start-of-body-spacing`) zgłosiły się
normalnie, bez zmian względem przebiegu bez `.editorconfig` — złagodzenie jest precyzyjne, nie
wyłącza lintu jako całości. Nazwy reguł do wyłączenia w `.editorconfig` mają przedrostek
`ktlint_standard_` i myślnik zamiast dwukropka względem nazwy widocznej w raporcie
(`standard:function-signature` w raporcie → `ktlint_standard_function-signature` w
`.editorconfig`) — jeśli nazwa się nie zgadza, sprawdź dokładną pisownię przez
`ktlint --reporter=json` na pliku z tym naruszeniem.

## 3. Plik grupujący dla `code-maat -g` (agregacja po module/warstwie)

Na dużym repozytorium klienta analiza pliku po pliku bywa zbyt drobnoziarnista — `code-maat -g`
agreguje wyniki na poziomie warstwy/modułu zamiast pojedynczego pliku. **Format pliku grupującego
NIE jest CSV** (pierwsza próba z nagłówkiem `layer,pattern` kończy się błędem parsera
`Invalid group specification`) — prawdziwa gramatyka jest wprost w kodzie źródłowym narzędzia,
dołączonym jako plik `code_maat/app/grouper.clj` wewnątrz samego jara (zweryfikowano wyciągnięciem
`unzip -p code-maat-1.0.4-standalone.jar code_maat/app/grouper.clj` i testem na naszym małym
repozytorium). Każdy wiersz to `ścieżka_lub_regex => nazwa_grupy`:

```
some-path => some_name
^some-regexp$ => some_name
```

Ścieżka **bez** `^` na początku jest automatycznie zamieniana na regex `^ścieżka/` — czyli dopasuje
wszystko **pod tym katalogiem** (wymaga ukośnika po nazwie, więc nie złapie pliku o identycznej
nazwie na najwyższym poziomie). Ścieżka zaczynająca się od `^` (i kończąca się `$`) jest używana jako
dowolny regex wprost — jedyny sposób na dopasowanie pojedynczych plików w płaskim katalogu, jak w
naszym repozytorium testowym:

```
^a\.py$ => kod
^b\.py$ => kod
^c\.md$ => dokumentacja
```

```
code-maat -l log.txt -c git2 -a coupling -g grupy.txt -n 1 -m 1 -i 1
code-maat -l log.txt -c git2 -a revisions -g grupy.txt -n 1
```

**Wynik próby**: `coupling` → `dokumentacja,kod,28,4` (grupa „dokumentacja” sprzężona z grupą „kod”
w 28% wspólnych rewizji); `revisions` → `kod,8` / `dokumentacja,2` (suma rewizji `a.py`+`b.py`
zgrupowana pod „kod”). Na prawdziwym repozytorium klienckim z katalogami użyj formy bez `^`, np.:

```
server/api => backend-api
server/core => backend-core
server/migrations => migracje
client/src => frontend
```

Wynik pokaże sprzężenia między **warstwami**, nie pojedynczymi plikami — np. `frontend` sprzężone z
`backend-api` w wysokim odsetku commitów sugeruje brakującą warstwę kontraktu (typy/DTO) między nimi,
klasyczny sygnał do wydzielenia wspólnego schematu zamiast osobnego dostosowywania obu stron przy
każdej zmianie.

## 4. Wyciszanie pojedynczych ustaleń `zizmor` komentarzem w pliku workflow

Gdy zespół klienta świadomie akceptuje jedno konkretne ryzyko (np. `unpinned-uses` na akcji
utrzymywanej wewnętrznie, gdzie ryzyko podmiany tagu jest znikome), zamiast tłumić globalnie przez
`--min-severity`, `zizmor` czyta **komentarz wprost w pliku YAML** obok linii, której dotyczy —
mechanizm potwierdzony testem na serwerze (istnienie takiego mechanizmu widać też pośrednio w
`--help`: flaga `--no-ignores` opisana jako „Don't honor ignore comments or ignore rules in
configuration”):

```yaml
steps:
  - uses: actions/checkout@v4  # zizmor: ignore[unpinned-uses]
```

**Wynik próby**: uruchomienie `zizmor --offline plik.yml` na workflow z takim komentarzem zgłosiło w
podsumowaniu „6 findings (**1 ignored**), …” i nie wypisało już samego ustalenia `unpinned-uses` w
treści raportu — pozostałe ustalenia (`dangerous-triggers`, `template-injection`) zostały zgłoszone
normalnie, bez zmian. Uruchomienie tego samego pliku z dodatkową flagą `zizmor --offline --no-
ignores plik.yml` **przywróciło** ustalenie `unpinned-uses` mimo obecności komentarza — dokładnie
zgodnie z opisem flagi w `--help`, co potwierdza, że to ten sam mechanizm. Format nazwy reguły w
komentarzu (`unpinned-uses`) to dokładnie identyfikator widoczny w nawiasie kwadratowym na początku
każdego ustalenia w zwykłym raporcie tekstowym (`error[unpinned-uses]: ...`) — kopiuj go stamtąd, nie
zgaduj. Traktuj takie wyciszenie jako świadomą decyzję udokumentowaną w samym pliku klienta (widoczną
w code review), nie jako sposób na szybkie przejście bramki jakości — używaj go tylko dla ustaleń
faktycznie przeanalizowanych i zaakceptowanych, nigdy dla `dangerous-triggers`/`template-injection`
bez realnej naprawy przyczyny.

## 5. Pełna tabela metryk `git-sizer --json --json-version=2` (wszystkie 23 klucze, zweryfikowane wprost)

Lista wydobyta bezpośrednio z prawdziwego wyjścia (`python3 -c "import json;d=json.load(open('w.json'));
[print(k, v['referenceValue'], '—', v['description']) for k,v in sorted(d.items())]"`) na naszym
repozytorium testowym po `git-sizer --verbose` (sekcja 5.10b `SKILL.md`) — nie przepisana z pamięci
ani z dokumentacji. Kolumna „wartość w teście” pokazuje, co dało nasze małe, czyste repozytorium
(6 commitów, 3 pliki, 10 blobów) — przydatne jako punkt odniesienia „jak wygląda repozytorium bez
żadnego problemu”.

| Klucz JSON | Co mierzy | `referenceValue` (próg „zaczyna martwić”) | Wartość w naszym teście |
|---|---|---|---|
| `maxBlobSize` | rozmiar największego pojedynczego blobu (pliku) w całej historii | 10 000 000 B | 99 B |
| `maxCheckoutBlobCount` | liczba plików w największym checkout | 50 000 | 3 |
| `maxCheckoutBlobSize` | suma rozmiarów plików w największym checkout | 1 000 000 000 B | 259 B |
| `maxCheckoutLinkCount` | liczba dowiązań symbolicznych w checkout | 25 000 | 0 |
| `maxCheckoutPathDepth` | najgłębsze zagnieżdżenie katalogów w checkout | 10 | 1 |
| `maxCheckoutPathLength` | najdłuższa ścieżka pliku (B) | 100 | 4 |
| `maxCheckoutSubmoduleCount` | liczba submodułów w checkout | 100 | 0 |
| `maxCheckoutTreeCount` | liczba katalogów w największym checkout | 2000 | 1 |
| `maxCommitParentCount` | największa liczba rodziców pojedynczego commita (merge) | 10 | 1 |
| `maxCommitSize` | rozmiar największego pojedynczego commita | 50 000 B | 259 B |
| `maxHistoryDepth` | najdłuższy łańcuch commitów w historii | 500 000 | 6 |
| `maxTagDepth` | najdłuższy łańcuch tagów opisanych (annotated) wskazujących na siebie | 1,001 | 0 |
| `maxTreeEntries` | najwięcej wpisów w jednym drzewie (katalogu) | 1000 | 3 |
| `referenceCount` | łączna liczba referencji (gałęzie + tagi + inne) — **nie** `maxNumReferences`, jak sugerowałby wzorzec nazw reszty pól | 25 000 | 1 |
| `refgroup.branches` | liczba referencji w grupie „branches” | 25 000 | 1 |
| `uniqueBlobCount` | łączna liczba odrębnych obiektów blob | 1 500 000 | 10 |
| `uniqueBlobSize` | łączny rozmiar wszystkich odrębnych blobów | 10 000 000 000 B | 651 B |
| `uniqueCommitCount` | łączna liczba odrębnych commitów | 500 000 | 6 |
| `uniqueCommitSize` | łączny rozmiar wszystkich commitów | 250 000 000 B | 1461 B |
| `uniqueTagCount` | łączna liczba tagów opisanych | 25 000 | 0 |
| `uniqueTreeCount` | łączna liczba odrębnych drzew (katalogów) | 1 500 000 | 6 |
| `uniqueTreeEntries` | łączna liczba wpisów we wszystkich odrębnych drzewach | 50 000 000 | 17 |
| `uniqueTreeSize` | łączny rozmiar wszystkich odrębnych drzew | 2 000 000 000 B | 544 B |

Tryb domyślny (`--threshold=1`, bez `--verbose`) pokazuje tylko wiersze, których `levelOfConcern`
(patrz niżej) już coś sygnalizuje — na czystym małym repozytorium testowym to żaden z powyższych
23 kluczy, stąd komunikat `No problems above the current threshold were found` w sekcji 5.10. Na
prawdziwym repozytorium klienta `git-sizer --verbose` (5.10b) pokazuje wszystkie metryki
niezależnie od progu — dopiero pełny obraz pozwala śledzić trend w czasie (np. `maxCheckoutBlobCount`
rosnące z każdym kwartałem, nawet gdy jeszcze nie przekracza 50 000).

**Interpretacja `levelOfConcern`**: dla metryk rozmiaru/liczby zachowuje się w przybliżeniu jak
`wartość / referenceValue` (potwierdzone w teście: blob 99 B wobec progu 10 000 000 B dało
`9.9e-06`, czyli dokładnie `99/10000000`). Wartość `1.0` odpowiada więc osiągnięciu progu, `30.0`
(próg flagi `--critical`) oznacza wielokrotne, poważne przekroczenie. Dla repozytorium klienta
warto zapisywać wynik `--json` przy każdym większym wydaniu i porównywać w czasie (`diff`/skrypt
Pythona odejmujący `levelOfConcern` między dwoma plikami JSON) — rosnący trend nawet poniżej progu
1.0 to wczesny sygnał ostrzegawczy, zanim `git-sizer` zacznie w ogóle coś pokazywać w trybie
domyślnym.
