---
skill: joern
danaco-id: danaco-id-0066
program: joern
plik: references/cpgql-operatory.md
temat: "Operatory CPGQL: punkty startowe, filtry, nawigacja po grafie, przepływ danych, materializacja wyniku"
---

# Operatory CPGQL w Joern

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz własne zapytanie do grafu własności kodu (CPG) w skrypcie `.sc`
albo w konsoli `joern` i potrzebujesz listy operatorów sprawdzonych na serwerze, wzorca budowy
zapytania albo wyjaśnienia, dlaczego wynik jest „leniwy” i nic nie wypisuje.

## Spis treści

1. Wzorzec zapytania
2. Punkty startowe
3. Filtrowanie
4. Nawigacja po grafie
5. Przepływ danych
6. Materializacja wyniku
7. Zapytania sprawdzone na pliku podatny.c
8. Operatory wewnętrzne w wynikach
9. Typowe błędy w zapytaniach

## 1. Wzorzec zapytania

Większość zapytań ma pięć etapów: start, filtr, nawigacja, analiza przepływu, materializacja.

```scala
importCode("kod_c")                                   // budowa CPG
cpg.call.name("strcpy").argument(2)                   // start, filtr, nawigacja
  .reachableByFlows(cpg.method.name("main").parameter.name("argv"))   // przepływ
  .l                                                   // materializacja
```

Ten wzorzec pokrywa większość praktycznych pytań: czy X dociera do Y, kto wywołuje Z, jakich
stałych albo zmiennych używa funkcja.

## 2. Punkty startowe

Każdy punkt startowy zwraca kolekcję węzłów danego typu z całego grafu.

| Wyrażenie | Zwraca |
|---|---|
| `cpg.method` | wszystkie metody oraz operatory wewnętrzne |
| `cpg.call` | wszystkie wywołania |
| `cpg.literal` | wszystkie stałe literalne |
| `cpg.identifier` | wszystkie odwołania do zmiennych |
| `cpg.parameter` | wszystkie parametry metod |

## 3. Filtrowanie

| Wyrażenie | Działanie |
|---|---|
| `.name("wzorzec")` | dopasowanie nazwy (dokładne albo wyrażenie regularne) |
| `.code("wzorzec")` | dopasowanie do oryginalnego tekstu źródłowego |

Przykład: `cpg.call.name("strcpy")` znajduje wywołania funkcji `strcpy`, a `.code` zwraca
oryginalny fragment kodu, np. `strcpy(bufor, wejscie)`.

## 4. Nawigacja po grafie

| Wyrażenie | Działanie |
|---|---|
| `.caller` | kto wywołuje daną metodę |
| `.callee`, `.call` | co jest wywoływane |
| `.parameter`, `.argument` | parametry metody, argumenty wywołania (`argument(2)` to drugi argument) |
| `.ast`, `.astChildren` | poddrzewo składniowe |
| `.isIdentifier` | zawęża węzły drzewa do identyfikatorów |

Nawigacja idzie przez granice funkcji, bo opiera się na krawędziach grafu wywołań zbudowanych
przy tworzeniu CPG. Przykład: `cpg.method.name("kopiuj").caller.name.l` zwraca `main`,
bez pisania własnego przeszukiwania treści metod.

## 5. Przepływ danych

`.reachableByFlows(zrodlo)` sprawdza, czy i jak dane ze źródła dochodzą do węzła, na którym
wywołano operator. Wynik to lista ścieżek; każda ścieżka ma elementy w kolejności propagacji:

```scala
val zrodlo = cpg.method.name("main").parameter.name("argv")
val cel = cpg.call.name("strcpy").argument(2)
val sciezki = cel.reachableByFlows(zrodlo).l
println("LICZBA_SCIEZEK: " + sciezki.size)
sciezki.foreach(p => println(p.elements.map(_.code).mkString(" -> ")))
```

Dla pliku `podatny.c` wynik to jedna ścieżka z każdym krokiem pośrednim:

```
LICZBA_SCIEZEK: 1
char **argv -> argv[1] -> char *wejscie -> wejscie
```

To nie tylko odpowiedź „tak” lub „nie”, ale pełny ślad propagacji z niekontrolowanego wejścia
programu (`argv`) przez wywołanie `kopiuj(argv[1])` do drugiego argumentu `strcpy`.

## 6. Materializacja wyniku

| Wyrażenie | Działanie |
|---|---|
| `.l` | zamienia wynik w listę Scali, którą można iterować |
| `.size` | liczba elementów |
| `.name`, `.code` | wyciąga pole tekstowe z węzła |
| `.distinct` | usuwa powtórzenia |

Bez `.l` na końcu zapytanie pozostaje leniwym opisem grafu (`Traversal` albo `Iterator`), a nie
listą gotową do `foreach` i `println`. W skrypcie nieinteraktywnym takie zapytanie nic nie
wypisze.

## 7. Zapytania sprawdzone na pliku podatny.c

Skrypt `$SKILL_DIR/scripts/skrypt-operatory.sc` wykonuje cztery zapytania. Wyniki:

| Zapytanie | Wynik |
|---|---|
| `cpg.literal.code.l` | `16`, `1`, `1`, `10`, `0`: wszystkie stałe liczbowe w źródle (`bufor[16]`, `argc > 1`, `argv[1]`, `malloc(10)`, `return 0`) |
| `cpg.method.name("kopiuj").parameter.name.l` | `wejscie` |
| `cpg.method.name("kopiuj").caller.name.l` | `main` |
| `cpg.method.name("main").ast.isIdentifier.name.l.distinct` | `argc`, `argv`, `p` |

Zastosowania: `cpg.literal` do audytu liczb magicznych i rozmiarów buforów, `.caller` do
ustalenia, kto używa niebezpiecznej funkcji, `.ast.isIdentifier` do szybkiego przeglądu zmiennych w
dużej, nieznanej funkcji.

## 8. Operatory wewnętrzne w wynikach

Lista `cpg.method.name.l` zawiera nie tylko metody z kodu (`kopiuj`, `main`), ale także
operatory wewnętrzne CPG, na przykład `<operator>.assignment` i `<operator>.alloc`. To
reprezentacje wbudowanych operacji języka jako „wywołań” w grafie. Do listy własnych funkcji
filtruj wyniki po nazwie albo odrzucaj nazwy zaczynające się od `<operator>`.

## 9. Typowe błędy w zapytaniach

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zapytanie nic nie wypisuje | brak `.l` i `println` | dodaj `.l.foreach(println)` |
| pusta lista przepływów | źródło lub cel źle wskazane | sprawdź osobno `zrodlo.l` i `cel.l` |
| lista zawiera `<operator>...` | operatory wewnętrzne grafu | filtruj po nazwie |
| `joern` wisi | uruchomiony bez `--script` | `joern --script plik.sc < /dev/null` |
| wynik z poprzedniej wersji kodu | zapisany CPG w `workspace/` | `rm -rf workspace` albo `joern-scan --overwrite` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern` · danaco-id-0066 · plik `references/cpgql-operatory.md`
