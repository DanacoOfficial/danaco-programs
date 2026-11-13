---
name: joern
description: "joern: konsola Scala (CPGQL) do zapytań o graf własności kodu (Code Property Graph, CPG) zbudowany przez joern-parse, wersja 4.0.640. Własne analizy przepływu danych od źródeł do ujść w C/C++, Java, JS/TS, Python, Go, PHP, C#, tryb skryptu joern --script i serwer REST. Sięgaj po ten skill przy zleceniach: własne zapytanie o przepływ danych w kodzie (taint), kto wywołuje niebezpieczną funkcję (strcpy, eval, exec), prześledź dane od wejścia użytkownika do niebezpiecznego miejsca, skrypt analizy grafu CPG w Scali, Joern jako serwer zapytań. Gotowe reguły bez pisania zapytań to joern-scan albo semgrep."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie joern; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0066
  program: joern
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "4.0.640"
---

# joern — graf własności kodu i własne zapytania CPGQL

Polecenie `joern` to konsola analizy kodu oparta na grafie własności kodu (Code Property
Graph, CPG). Graf łączy drzewo składniowe (AST), graf przepływu sterowania, graf zależności
danych i graf wywołań w jedną strukturę. Zapytania pisze się w języku CPGQL, czyli w DSL
zbudowanym na Scali. Najcenniejsze możliwości `joern` to własne zapytania o przepływ danych
(taint): skąd niekontrolowane wejście dociera do niebezpiecznej funkcji i którędy.

Graf budują `joern-parse` (osobny krok, plik `cpg.bin`) albo sam `joern` poleceniem `importCode`.
Gotowe reguły podatności bez pisania zapytań uruchamia `joern-scan`.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `joern`, jak go uruchamiać nieinteraktywnie, jakie
zapytania zostały sprawdzone, gdzie leżą pułapki i gdzie szukać szczegółów. Pliki tematyczne,
skrypty i dane przykładowe są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `joern`

- Własne zapytanie o przepływ danych w kodzie (taint tracking) z pełną ścieżką propagacji.
- Ustalenie, kto wywołuje niebezpieczną funkcję (`strcpy`, `eval`, `exec`).
- Skrypt analizy grafu CPG w Scali, uruchamiany w automatyzacji (`joern --script`).
- Joern jako serwer REST do zapytań programowych z potoku CI.
- Przegląd struktury nieznanego kodu: metody, wywołania, literały, identyfikatory.

Mocne strony potwierdzone na serwerze:

- Zapytanie `reachableByFlows` od `argv` do drugiego argumentu `strcpy` zwróciło dokładną
  ścieżkę: `char **argv -> argv[1] -> char *wejscie -> wejscie`, czyli każdy krok pośredni.
- Ten sam silnik CPGQL działa niezależnie od języka analizowanego kodu.
- Tryb serwera REST działa w pełnym cyklu: `POST /query` zwraca `uuid`, a `GET /result/<uuid>`
  zwraca wynik.
- Pierwsze zapytanie można zbudować z kilku operatorów (sekcja „Podstawy CPGQL”), bez nauki całej dokumentacji.

## 2. Kiedy inny program zamiast `joern`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Gotowe reguły podatności bez pisania zapytań | `joern-scan` | skan na tym samym grafie |
| Budowa grafu CPG jako osobny krok | `joern-parse` | plik `cpg.bin` do dalszego użycia |
| Szeroki skan SAST wzorcami | `semgrep`, `codeql` | więcej reguł |
| Szybki skan Java i Kotlin | `spotbugs`, `findsecbugs`, `pmd` | prostsze i lepiej pokrywają Javę |
| Analiza null, pamięci i wątków | `infer` | inny silnik i inne kategorie błędów |

Wybierz `joern`, gdy gotowe reguły nie pokrywają wzorca, który cię interesuje, i trzeba napisać
własne zapytanie.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `joern`, plik `/danaco-nexus/danaco-programs/bin/joern` |
| Katalog programu | `/danaco-nexus/danaco-programs/security/joern/` |
| Wersja | 4.0.640 |
| Środowisko | JVM (JDK 21), Scala 3 |
| Dział | bezpieczeństwo |
| Wywołanie | `joern-parse src/ -o cpg.bin && joern --script zapytanie.sc --param cpgFile=cpg.bin` |
| Sprawdzenie działania | `joern --help < /dev/null` |
| Powiązane | `joern-parse`, `joern-scan`, `codeql` |
| Serwer | tylko danaco-nexus |

Pliki wynikowe (`cpg.bin`, katalog `workspace/`) zapisuj w katalogu projektu albo w `$TMPDIR`.
Katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Najważniejsza pułapka: tryb interaktywny

Polecenie `joern` bez `--script` uruchamia interaktywną powłokę i czeka na wejście. W skrypcie
lub potoku zawiesza to cały proces. Potwierdzone: `joern --version` nie jest opcją programu, więc
wchodzi w powłokę i zawiesza skrypt powłoki.

Zasady dla automatyzacji:

1. Zawsze `joern --script plik.sc < /dev/null`.
2. Do sprawdzenia, że polecenie działa: `joern --help < /dev/null`.
3. Wersję odczytaj z pierwszego wiersza `joern-scan --help` (`Version: 4.0.640`).
4. Do pracy interaktywnej człowieka służy `joern --for-input-path katalog`; w agencie tego nie
   używaj.

## 5. Opcje i wywołania

| Wywołanie | Znaczenie |
|---|---|
| `joern --script plik.sc` | wykonanie skryptu CPGQL i wyjście |
| `joern --script plik.sc --param cpgFile=cpg.bin` | skrypt z parametrem; wywołanie z rejestru programów |
| `joern --server --server-host H --server-port P` | tryb REST |
| `joern --for-input-path katalog` | sesja interaktywna na danym katalogu (człowiek) |
| `joern --help` | pomoc |
| `importCode("katalog")` w skrypcie | zbudowanie CPG wewnątrz skryptu |
| `cpg.method`, `cpg.call`, `.reachableByFlows(...)` | podstawowe operatory CPGQL |

Katalog roboczy `workspace/` powstaje w katalogu uruchomienia (sekcja „Katalog workspace”).

## 6. Podstawy CPGQL

Zapytanie ma pięć etapów: start, filtr, nawigacja, przepływ, materializacja.

| Etap | Przykłady |
|---|---|
| Punkt startowy | `cpg.method`, `cpg.call`, `cpg.literal`, `cpg.identifier`, `cpg.parameter` |
| Filtr | `.name("strcpy")`, `.code("...")` |
| Nawigacja | `.caller`, `.callee`, `.parameter`, `.argument(2)`, `.ast`, `.isIdentifier` |
| Przepływ | `.reachableByFlows(zrodlo)` |
| Materializacja | `.l`, `.size`, `.name`, `.code`, `.distinct` |

Bez `.l` na końcu zapytanie jest leniwym opisem grafu, który niczego nie wypisze. Pełny katalog
operatorów i uwagi: `references/cpgql-operatory.md`.

### 6.1. Plik przykładowy `assets/podatny.c`

```c
void kopiuj(char *wejscie) {
    char bufor[16];
    strcpy(bufor, wejscie);
}
int main(int argc, char **argv) {
    if (argc > 1) { kopiuj(argv[1]); }
    char *p = malloc(10);
    free(p);
    free(p);
    return 0;
}
```

Plik zawiera przepełnienie bufora (`strcpy` z niekontrolowanego `argv[1]` do `bufor[16]`), podwójne
`free` i `malloc` bez sprawdzenia wyniku. Na nim sprawdzono wszystkie przepisy.

### 6.2. Typowe pytania i operatory

| Pytanie | Operatory | Wynik na `podatny.c` |
|---|---|---|
| Jakie metody są w kodzie? | `cpg.method.name.l` | `kopiuj`, `main`, operatory wewnętrzne |
| Gdzie wywołano `strcpy`? | `cpg.call.name("strcpy").l` | `strcpy(bufor, wejscie)` |
| Kto wywołuje `kopiuj`? | `cpg.method.name("kopiuj").caller.name.l` | `main` |
| Jakie stałe są w kodzie? | `cpg.literal.code.l` | `16`, `1`, `1`, `10`, `0` |
| Jakie parametry ma `kopiuj`? | `cpg.method.name("kopiuj").parameter.name.l` | `wejscie` |
| Jakich zmiennych używa `main`? | `cpg.method.name("main").ast.isIdentifier.name.l.distinct` | `argc`, `argv`, `p` |
| Czy `argv` dochodzi do `strcpy`? | `.reachableByFlows(...)` | jedna ścieżka, cztery kroki |

Lista `cpg.method.name.l` zawiera także operatory wewnętrzne, takie jak
`<operator>.assignment`, bo CPG reprezentuje wbudowane operacje języka jako wywołania.

Dobrą praktyką jest zaczynanie od zapytań z tej tabeli na własnym kodzie: sprawdzają, czy graf
zbudowano poprawnie (czy funkcje, które znasz, w nim są), zanim zaufasz wynikowi zapytania o przepływ.

## 7. Skrypty paczki

Wszystkie skrypty zakładają, że kod do analizy leży w katalogu `kod_c` w katalogu bieżącym.

| Skrypt | Działanie |
|---|---|
| `scripts/skrypt-metody.sc` | lista metod i wywołań `strcpy` |
| `scripts/skrypt-dataflow.sc` | ścieżki przepływu od `argv` do drugiego argumentu `strcpy` |
| `scripts/skrypt-operatory.sc` | literały, parametry, wywołujący, identyfikatory |
| `scripts/zapytanie-rest.py` | zapytanie do serwera REST ze skryptu Python |

Uruchomienie każdego `.sc`:

```bash
mkdir -p kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern --script $SKILL_DIR/scripts/skrypt-dataflow.sc < /dev/null
```

## 8. Katalog workspace

Każde `importCode` tworzy `workspace/<nazwa-projektu>/` z zapisanym CPG w katalogu uruchomienia.
Powtórne uruchomienie na tym samym katalogu źródłowym korzysta z zapisanego grafu (w logu:
`Loading base CPG from: ...`), co oszczędza czas, ale oznacza, że zmiany w plikach źródłowych nie
zostaną uwzględnione bez usunięcia `workspace/`. Szczegóły: `references/wydajnosc-i-pulapki.md`.

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki. Każde uruchomienie JVM trwa kilkanaście sekund, dlatego przepisy
mają limit czasu 600 s.

### Przepis 1: polecenie odpowiada

```bash przepis
joern --help < /dev/null >/dev/null 2>&1 && echo pomoc-dostepna
joern-scan --help < /dev/null 2>&1
# oczekiwane: pomoc-dostepna
# oczekiwane: 4.0.640
# limit: 600
```

### Przepis 2: lista metod i wywołań strcpy

`cpg.method.name.l` zwraca także operatory wewnętrzne CPG (`<operator>.assignment`).

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern --script $SKILL_DIR/scripts/skrypt-metody.sc < /dev/null
# oczekiwane: METODY:
# oczekiwane: kopiuj
# oczekiwane: WYWOLANIA_STRCPY:
# oczekiwane: strcpy(bufor, wejscie)
# limit: 600
```

### Przepis 3: przepływ danych od argv do strcpy

Flagowa możliwość Joern: zapytanie wskazuje jedną ścieżkę propagacji z wejścia programu do
niebezpiecznego wywołania, z każdym krokiem.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern --script $SKILL_DIR/scripts/skrypt-dataflow.sc < /dev/null
# oczekiwane: LICZBA_SCIEZEK: 1
# oczekiwane: char **argv -> argv[1] -> char *wejscie -> wejscie
# limit: 600
```

### Przepis 4: literały, wywołujący, identyfikatory

Cztery zapytania w jednym skrypcie: stałe w kodzie, parametr `kopiuj`, kto wywołuje `kopiuj`,
jakich zmiennych używa `main`.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern --script $SKILL_DIR/scripts/skrypt-operatory.sc < /dev/null
# oczekiwane: LITERALY:
# oczekiwane: PARAMETRY_KOPIUJ:
# oczekiwane: WYWOLUJACY_KOPIUJ:
# oczekiwane: IDENTYFIKATORY_W_MAIN:
# oczekiwane: argc
# limit: 600
```

### Przepis 5: serwer REST, pełny cykl

Serwer startuje w tle, skrypt ponawia połączenie do czasu startu serwera, wysyła `1+1` i odbiera wynik, serwer jest zatrzymywany po PID. Pole `stdout` odpowiedzi zawiera kody kolorów ANSI konsoli Scala, dlatego wynik przechodzi przez `sed`, zanim porównasz go z tekstem.

```bash przepis
joern --server --server-host 127.0.0.1 --server-port 14150 < /dev/null >serwer.log 2>&1 &
SERWER=$!
python3 $SKILL_DIR/scripts/zapytanie-rest.py "1+1" --port 14150 --limit 120 | sed 's/\x1b\[[0-9;]*m//g'
kill $SERWER; wait $SERWER 2>/dev/null || true
echo koniec-przepisu
# oczekiwane: : Int = 2
# oczekiwane: koniec-przepisu
# limit: 600
```

### Przepis 6: pamięć podręczna workspace

Drugie uruchomienie na tym samym katalogu korzysta z zapisanego CPG.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern --script $SKILL_DIR/scripts/skrypt-metody.sc < /dev/null >pierwsze.log 2>&1
joern --script $SKILL_DIR/scripts/skrypt-metody.sc < /dev/null 2>&1
# oczekiwane: Loading base CPG from
# limit: 600
```

### Przepis 7: zapytanie z parametrem cpgFile

Forma z rejestru programów: graf zbudowany przez `joern-parse`, skrypt dostaje ścieżkę parametrem.

```bash przepis-bez-uruchomienia
# powód: forma skryptu z parametrem cpgFile nie została sprawdzona na serwerze
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-parse kod_c -o cpg.bin
joern --script zapytanie.sc --param cpgFile=cpg.bin < /dev/null
```

### Przepis 8: ciężkie uruchomienie w kolejce

```bash przepis-bez-uruchomienia
# powód: przepis ilustruje kolejkowanie dużych analiz, nie ma wyniku do sprawdzenia
flock "$TMPDIR/joern.blokada" nice -n 19 ionice -c3 timeout 1800 joern --script plik.sc < /dev/null
```

## 10. Serwer REST w skrócie

API jest asynchroniczne: `POST /query` zwraca `uuid` (nie wynik), a `GET /result/<uuid>` zwraca
wynik w polu `stdout`. Zapytanie `1+1` daje w nim wiersz `val resN: Int = 2` (numer N rośnie z każdym zapytaniem w sesji serwera, pierwszy bywa `res3`), z kodami kolorów ANSI. `GET /query` bez
POST zwraca kod 405. Serwer wykonuje dowolny kod Scali, więc nasłuchuje wyłącznie na `127.0.0.1`.
Uruchomienie, cykl i zatrzymanie: `references/serwer-rest.md`.

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Skrypt powłoki zawiesza się na `joern` | tryb interaktywny | `--script plik.sc < /dev/null` |
| `Warning: Unknown option --version` i brak końca | `joern` nie ma opcji `--version` | `joern-scan --help` pokazuje wersję |
| Zapytanie nic nie wypisuje | brak `.l` i `println` | `.l.foreach(println)` |
| Lista metod zawiera `<operator>.assignment` | operatory wewnętrzne CPG | filtruj po nazwie |
| Wynik nie uwzględnia zmian w kodzie | CPG zapisany w `workspace/` | usuń `workspace/` przez `rm` |
| Długi czas uruchomienia | start JVM kilkanaście sekund | jeden skrypt z wieloma zapytaniami albo serwer REST |
| Brak pamięci na dużym projekcie | graf dużego repozytorium | tylko potrzebne katalogi, `joern-parse` osobno |
| `GET /query` daje 405 | zła metoda | `POST /query` |
| Zapytanie REST bez wyniku | wynik jeszcze niegotowy | ponów `GET /result/<uuid>` |
| Zapis do `~` odrzucony | katalog domowy zamknięty | pliki w projekcie albo w `$TMPDIR` |

## 12. Weryfikacja wyniku

1. Przepływ danych sprawdź na przykładzie z `assets/podatny.c`: wynik ma być jedna ścieżka
   `char **argv -> argv[1] -> char *wejscie -> wejscie`.
2. Wynik własnego zapytania porównaj z niezależnym narzędziem tego samego języka (na przykład
   z `semgrep`). Zbieżność dwóch silników to silny sygnał, że wynik nie jest fałszywym alarmem.
3. Pusty wynik nie jest dowodem braku błędu: sprawdź osobno źródło i cel (`zrodlo.l`, `cel.l`).
4. Po zmianie kodu usuń `workspace/`, żeby analiza nie użyła starego grafu.
5. Zatrzymaj serwer REST i sprawdź port (`ss -ltn | grep -c ':14150 '` ma dać 0).
6. Nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Czy dane od użytkownika trafiają do tej funkcji?” | zapytanie `reachableByFlows` ze źródłem i celem (sekcja „Podstawy CPGQL”) |
| „Kto wywołuje `eval`?” | `cpg.call.name("eval")` i `.caller.name.l` |
| „Znajdź magiczne liczby w kodzie” | `cpg.literal.code.l` |
| „Jakich zmiennych używa ta funkcja?” | `cpg.method.name("f").ast.isIdentifier.name.l.distinct` |
| „Wiele zapytań do jednego repozytorium” | serwer REST albo jeden skrypt z wieloma zapytaniami |
| „Gotowy skan podatności” | `joern-scan`, nie `joern` |
| „Zbuduj graf raz, pytaj wiele razy” | `joern-parse -o cpg.bin`, potem zapytania |

## 14. Dlaczego własne zapytanie, a nie sam skan

Na pliku `assets/podatny.c` domyślny skan `joern-scan --language c kod_c` zgłosił jedno
znalezisko: `malloc` bez sprawdzenia wyniku (waga 3.0, linia 11, funkcja `main`). Rzeczywisty,
poważniejszy błąd, czyli przepełnienie bufora przez `strcpy(bufor, wejscie)` w linii 5, został
pominięty. Dopiero jawne `joern-scan --language c --names call-to-strcpy kod_c` je znalazło
(waga 4.0, `podatny.c:5:kopiuj`).

Wnioski dla pracy z `joern`:

1. Sam domyślny skan nie jest pełnym skanem. Gotowe reguły należą do skilla `joern-scan`.
2. Własne zapytanie `reachableByFlows` pokazuje więcej niż reguła wzorcowa: nie tylko, że
   `strcpy` jest wywołane, ale że dane z `argv` rzeczywiście do niego docierają, i którędy.
3. Gdy gotowa reguła i własne zapytanie wskazują ten sam problem, to silny sygnał, że nie jest to
   fałszywy alarm. Gdy tylko jedno go widzi, sprawdź kod ręcznie.
4. Pokrycie reguł skanera jest nierówne między językami (zdominowane wzorcami C/C++). Dla
   innych języków własne zapytanie często jest jedyną drogą do wzorca specyficznego dla projektu.

## 15. Obsługiwane języki

Frontendy budujące graf, według `joern-parse --list-languages` (18 wpisów; część to warianty
tego samego języka z różnym frontendem):

| Wpis | Język lub rodzaj wejścia |
|---|---|
| `c`, `newc` | C i C++ |
| `java`, `kotlin` | Java, Kotlin |
| `javascript`, `jssrc` | JavaScript i TypeScript |
| `python`, `pythonsrc` | Python |
| `golang` | Go |
| `php` | PHP |
| `csharp`, `csharpsrc` | C# |
| `rubysrc` | Ruby |
| `swiftsrc` | Swift |
| `rust` | Rust |
| `llvm` | kod pośredni LLVM |
| `ghidra` | binaria przez Ghidrę |
| `abap` | ABAP |

Ten sam silnik zapytań CPGQL działa niezależnie od języka źródła. Budowa grafu jest osobnym
krokiem (`joern-parse`), opisanym w skillu `joern-parse`.

## 16. Własny skrypt `.sc` krok po kroku

1. Przygotuj kod do analizy w katalogu `kod_c` (albo innym) w katalogu roboczym.
2. W skrypcie zacznij od `importCode("katalog")`.
3. Sformułuj pytanie jednym zdaniem, na przykład „czy dane z `argv` dochodzą do `strcpy`?”.
4. Wybierz punkt startowy i filtr dla źródła i dla celu (sekcja „Podstawy CPGQL”): `cpg.method.name("main").parameter.name("argv")`
   i `cpg.call.name("strcpy").argument(2)`.
5. Połącz je operatorem `reachableByFlows` i zakończ materializacją `.l`.
6. Wypisz wynik jawnie: `println` z liczbą ścieżek i `foreach(println)` dla elementów.
7. Uruchom `joern --script plik.sc < /dev/null` i porównaj wynik z oczekiwaniem.
8. Dodaj osobne zapytania kontrolne dla źródła i celu (`zrodlo.l.size`, `cel.l.size`), żeby pusty
   wynik przepływu dało się odróżnić od złego wyboru węzłów.
9. Zachowaj skrypt w katalogu projektu razem z opisem pytania, na które odpowiada.

## 17. Ilustracje zapytań (nieuruchamiane w przepisach)

Poniższe wzory pokazują, jak łączyć sprawdzone operatory w kolejne pytania. Zapytania nie były
uruchamiane w tej paczce; przed użyciem sprawdź je na własnym kodzie.

```scala
// kto wywołuje funkcję strcpy
cpg.method.name("strcpy").caller.name.l.foreach(println)

// wszystkie wywołania wskazanej funkcji z oryginalnym kodem
cpg.call.name("free").l.foreach(c => println(c.code))

// ile jest wywołań danej funkcji
println(cpg.call.name("malloc").size)
```

Wzorce dostosuj do własnego kodu: nazwa funkcji, język i sposób zapisu wywołań decydują o
wyniku. Zawsze sprawdzaj źródło i cel osobno, zanim uznasz pusty wynik za dowód braku problemu.

## 18. Ograniczenia analizy przepływu

- Analiza jest statyczna: wskazuje możliwe ścieżki, a nie dowodzi, że dane dotrą do celu w
  czasie działania programu.
- Wynik zależy od modelu semantyki funkcji bibliotecznych. Dla funkcji, których Joern nie zna,
  przepływ może zostać przerwany i ścieżka nie powstanie mimo realnego problemu.
- Kod generowany, makra i wywołania dynamiczne mogą ukryć część przepływu.
- Pusty wynik oznacza „Joern nie znalazł ścieżki dla tego źródła i celu”, a nie „błędu nie ma”.
- Znalezioną ścieżkę zawsze potwierdź w kodzie źródłowym, zanim zgłosisz podatność.

## 19. Lista kontrolna przed oddaniem analizy

1. Zapytanie ma jedno zdanie opisu pytania i wskazane źródło oraz cel.
2. Skrypt uruchomiono z `--script` i `< /dev/null`.
3. Wynik zawiera pełną ścieżkę, a nie tylko liczbę.
4. Źródło i cel sprawdzono osobno.
5. Wynik porównano z niezależnym narzędziem lub ręcznym przeglądem kodu.
6. Katalog `workspace/` usunięto przed analizą zmienionego kodu.
7. Serwer REST (jeśli był) zatrzymano, port wolny.
8. W raporcie jest informacja, że analiza statyczna może pominąć przepływy (sekcja „Ograniczenia analizy przepływu”).
9. Raport wymienia, które pliki i które języki objęto grafem, a które pominięto.
10. Raport podaje wersję Joern (4.0.640) i polecenia, którymi wynik można powtórzyć.
11. Skrypty `.sc` użyte w analizie zapisano w katalogu projektu, a nie w `~`.
12. Wyniki zapytań w raporcie zawierają ścieżki plików i numery wierszy, żeby odbiorca mógł
    sprawdzić każde znalezisko w źródle.
13. Znaleziska poza zakresem zlecenia opisano w raporcie, ale nie naprawiano ich w kodzie.

## 20. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/cpgql-operatory.md](references/cpgql-operatory.md) | gdy piszesz własne zapytanie CPGQL i szukasz operatorów oraz wzorca |
| [references/serwer-rest.md](references/serwer-rest.md) | gdy zadajesz wiele zapytań przez serwer REST |
| [references/wydajnosc-i-pulapki.md](references/wydajnosc-i-pulapki.md) | gdy `joern` wisi, wynik jest nieaktualny albo analiza jest ciężka |
| [scripts/skrypt-metody.sc](scripts/skrypt-metody.sc) | gdy chcesz wypisać metody i wywołania wskazanej funkcji |
| [scripts/skrypt-dataflow.sc](scripts/skrypt-dataflow.sc) | gdy chcesz prześledzić przepływ danych od wejścia do `strcpy` |
| [scripts/skrypt-operatory.sc](scripts/skrypt-operatory.sc) | gdy chcesz zobaczyć literały, parametry, wywołujących i identyfikatory |
| [scripts/zapytanie-rest.py](scripts/zapytanie-rest.py) | gdy wysyłasz zapytanie do serwera REST ze skryptu |
| [assets/podatny.c](assets/podatny.c) | gdy potrzebujesz kodu z błędami do próby zapytań |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern` · danaco-id-0066 · plik `SKILL.md`
