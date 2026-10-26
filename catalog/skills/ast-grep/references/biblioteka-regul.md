---
skill: ast-grep
danaco-id: danaco-id-0631
program: ast-grep
plik: references/biblioteka-regul.md
temat: "Spis 65 gotowych reguł ast-grep dla Go, TypeScript, Tsx, Pythona i Rusta (78 z kopiami Tsx) z wagą, poprawką i opisem"
---

# Biblioteka gotowych reguł (assets/reguly)

Kiedy czytać ten plik: zanim napiszesz własną regułę (być może już jest), przy wyborze reguł do
skanu i przy ocenie, czego dana reguła nie obejmuje.

Zestaw to gotowy projekt ast-grep: `sgconfig.yml`, reguły w `rules/*.yml`, testy w `rule-tests/*.yml`.
Skopiuj całość do repozytorium jako `.ast-grep/` i uruchom `ast-grep scan -c .ast-grep/sgconfig.yml .`.
Każda reguła ma test z przypadkami dobrymi i złymi, a każda poprawka `fix` jest sprawdzona w
`scripts/kontrola-zestawu.py` pod kątem idempotencji. Reguły z poprawką przepisano na prawdziwym
kodzie z kompilacją i testami (`przepisy-migracje.md`).

Wagi: `error` blokuje CI (poprawność, bezpieczeństwo), `warning` to ryzyko lub koszt,
`hint` to modernizacja i styl. Reguły stylu pomijają pliki testowe (`ignores`), reguły
bezpieczeństwa nie.

Dostosowanie do projektu: zmień wagę w pliku reguły albo z linii poleceń (`scan --warning=ID`,
`--error=ID`, `--off=ID`), wyłącz regułę przez `--off=ID`, wyjątki w kodzie zostaw jako komentarz
`// ast-grep-ignore: ID` w poprzedzającym wierszu (działa w każdym języku jako komentarz tego języka).

## Go

| id | waga | poprawka | co wykrywa |
|---|---|---|---|
| `go-defer-w-petli` | warning | nie | defer w pętli wykona się dopiero przy wyjściu z funkcji |
| `go-errorf-v-zamiast-w` | warning | tak | fmt.Errorf opakowuje błąd przez %v |
| `go-errors-new-sprintf` | warning | tak | errors.New(fmt.Sprintf(...)) to fmt.Errorf(...) |
| `go-http-domyslny-klient` | warning | nie | http.Get/Post/Head używają klienta bez limitu czasu |
| `go-http-klient-bez-timeoutu` | warning | nie | http.Client bez pola Timeout czeka bez końca na wolny serwer |
| `go-interface-pusty` | hint | tak | interface{} zapisuje się od Go 1.18 jako any |
| `go-ioutil-readall` | warning | tak | ioutil.ReadAll jest przestarzałe od Go 1.16 |
| `go-ioutil-readfile` | warning | tak | ioutil.ReadFile jest przestarzałe od Go 1.16 |
| `go-ioutil-writefile` | warning | tak | ioutil.WriteFile jest przestarzałe od Go 1.16 |
| `go-ioutil-nopcloser` | warning | tak | ioutil.NopCloser jest przestarzałe od Go 1.16 |
| `go-ioutil-tempdir` | warning | tak | ioutil.TempDir jest przestarzałe od Go 1.17 |
| `go-ioutil-discard` | warning | tak | ioutil.Discard jest przestarzałe od Go 1.16 |
| `go-ioutil-tempfile` | warning | tak | ioutil.TempFile jest przestarzałe od Go 1.17 |
| `go-polecenie-powloki` | error | nie | exec.Command("sh", "-c", <zmienna>) wykonuje tekst jako polecenie powłoki |
| `go-pusty-blok-bledu` | warning | nie | Pusty blok po sprawdzeniu błędu |
| `go-sklejanie-sprintf` | warning | nie | s += fmt.Sprintf(...) w pętli |
| `go-skrot-md5-sha1` | warning | nie | MD5 i SHA-1 nie nadają się do haseł, podpisów ani tokenów (kolizje) |
| `go-sql-z-konkatenacji` | error | nie | Zapytanie SQL sklejane z napisów (+ albo fmt.Sprintf) |
| `go-sql-z-konkatenacji-kontekst` | error | nie | Zapytanie SQL sklejane z napisów (+ albo fmt.Sprintf) |
| `go-wg-add-w-gorutynie` | error | nie | WaitGroup.Add wewnątrz gorutyny |

## TypeScript (kopie Tsx: ten sam zestaw z przedrostkiem tsx-)

| id | waga | poprawka | co wykrywa |
|---|---|---|---|
| `ts-any-jawny` | hint | nie | any wyłącza kontrolę typów w tym miejscu |
| `ts-await-w-petli` | warning | nie | await w pętli for |
| `ts-console` | warning | nie | console.log/debug w kodzie produkcyjnym |
| `ts-eval` | error | nie | eval i new Function wykonują tekst jako kod |
| `ts-foreach-async` | error | nie | forEach nie czeka na async callback |
| `ts-ignore-komentarz` | warning | nie | @ts-ignore wycisza każdy błąd w następnym wierszu, także przyszły |
| `ts-innerhtml` | error | nie | innerHTML z wartości innej niż literał |
| `ts-luzna-rownosc` | error | tak | == z niejawną konwersją typów ('' == 0 jest true) |
| `ts-luzna-nierownosc` | error | tak | != z niejawną konwersją typów |
| `ts-new-buffer` | warning | tak | new Buffer() jest przestarzałe i niebezpieczne (niezainicjowana pamięć) |
| `ts-promise-async-executor` | error | nie | async w wykonawcy new Promise |
| `ts-puste-catch` | warning | nie | Pusty catch połyka błąd |
| `ts-sql-w-szablonie` | error | nie | Zapytanie SQL z interpolacją ${...} |

## Tsx, tylko React

| id | waga | poprawka | co wykrywa |
|---|---|---|---|
| `tsx-react-dangerously-html` | error | nie | dangerouslySetInnerHTML z wartości innej niż literał |
| `tsx-react-key-indeks` | warning | nie | key={indeks} w liście, która zmienia kolejność lub długość, myli stan elementów po przestawieniu |
| `tsx-react-useeffect-bez-zaleznosci` | warning | nie | useEffect bez tablicy zależności wykonuje się po każdym renderze |

## Python

| id | waga | poprawka | co wykrywa |
|---|---|---|---|
| `py-assert-krotka` | error | nie | assert (warunek, komunikat) sprawdza niepustą krotkę, która jest zawsze prawdziwa |
| `py-eval-exec` | error | nie | eval i exec wykonują tekst jako kod |
| `py-goly-except` | error | nie | Goły except łapie też KeyboardInterrupt i SystemExit oraz ukrywa błędy |
| `py-mutowalny-domyslny` | error | nie | Mutowalna wartość domyślna ([] / {} / set()) jest współdzielona między wywołaniami |
| `py-porownanie-z-none` | error | tak | Porównanie z None przez == wywołuje __eq__ (w numpy i pandas zwraca tablicę) |
| `py-rozne-od-none` | error | tak | Porównanie z None przez != |
| `py-open-bez-with` | warning | nie | open() poza blokiem with |
| `py-os-system` | error | nie | os.system z tekstem zbudowanym ze zmiennych |
| `py-pickle` | warning | nie | pickle.load/loads wykonuje kod zawarty w danych |
| `py-requests-bez-timeout` | warning | nie | requests bez timeout czeka bez końca na zawieszony serwer |
| `py-skrot-md5-sha1` | warning | nie | MD5 i SHA-1 nie nadają się do haseł, podpisów ani tokenów (kolizje) |
| `py-sql-z-formatowania` | error | nie | Zapytanie SQL budowane przez f-string, %, format albo + |
| `py-subprocess-shell` | error | nie | subprocess z shell=True wykonuje tekst przez powłokę |
| `py-tempfile-mktemp` | error | nie | tempfile.mktemp zwraca nazwę, nie tworząc pliku |
| `py-typing-kolekcje` | hint | tak | List, Dict, Set, FrozenSet, Tuple i Type z typing zapisuje się od Pythona 3.9 małymi literami: list[int], dict[str, int] |
| `py-typing-kolekcje-kwalifikowane` | hint | tak | typing.List, typing.Dict, typing.Set, typing.FrozenSet, typing.Tuple i typing.Type zapisuje się od Pythona 3.9 małymi literami bez przedrostka: list[i |
| `py-typing-optional` | hint | tak | Optional[X] zapisuje się od Pythona 3.10 jako X / None |
| `py-unittest-assertequals` | error | tak | assertEquals usunięto w Pythonie 3.12 |
| `py-unittest-assertnotequals` | error | tak | assertNotEquals usunięto w Pythonie 3.12 |
| `py-unittest-assert-podkreslnik` | error | tak | assert_ usunięto w Pythonie 3.12 |
| `py-unittest-assertregexpmatches` | error | tak | assertRegexpMatches usunięto w Pythonie 3.12 |
| `py-unittest-assertraisesregexp` | error | tak | assertRaisesRegexp usunięto w Pythonie 3.12 |
| `py-utcnow` | warning | tak | datetime.utcnow() jest przestarzałe od Pythona 3.12 i zwraca czas bez strefy |
| `py-yaml-load` | error | tak | yaml.load bez Loadera może tworzyć dowolne obiekty Pythona |

## Rust

| id | waga | poprawka | co wykrywa |
|---|---|---|---|
| `rs-dbg` | error | nie | dbg! to pozostałość po debugowaniu |
| `rs-format-w-println` | hint | tak | println!("{}", format!(...)) alokuje napis tylko po to, by go wypisać |
| `rs-sleep-w-async` | error | nie | thread::sleep w funkcji async blokuje wątek wykonawcy i wstrzymuje inne zadania |
| `rs-niedokonczone-makro` | error | nie | Makra niedokończenia kodu panikują w czasie działania |
| `rs-unwrap-poza-testami` | warning | nie | unwrap() panikuje przy None/Err |

## Czego zestaw celowo nie robi

- `var` na `let` i `const` (wymaga analizy przypisań, której ast-grep nie ma): `eslint` z `prefer-const`.
- `Union[A, B]` na `A | B` i wersje języka Pythona: `ruff check --select UP --fix`, który zna `requires-python`.
- Rename symbolu z odwołaniami: `serena`, `gopls rename`.
- Szerokie reguły bezpieczeństwa (SSRF, XSS przepływowy): `semgrep`; zestaw ma wąskie reguły o
  wysokiej precyzji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ast-grep` · danaco-id-0631 · plik `references/biblioteka-regul.md`
