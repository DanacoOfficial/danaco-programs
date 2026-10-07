# Dodatkowe operatory CPGQL — potwierdzone testem

Uzupełnienie do `joern/SKILL.md`. Wszystkie zapytania uruchomione na tym samym pliku `podatny.c`
z przepisów głównego skilla (`joern/proby/`).

## Cztery dodatkowe, potwierdzone operatory w jednym skrypcie

```scala
importCode("kod_c")
println("LITERALY:")
cpg.literal.code.l.foreach(println)
println("PARAMETRY_KOPIUJ:")
cpg.method.name("kopiuj").parameter.name.l.foreach(println)
println("WYWOLUJACY_KOPIUJ:")
cpg.method.name("kopiuj").caller.name.l.foreach(println)
println("IDENTYFIKATORY_W_MAIN:")
cpg.method.name("main").ast.isIdentifier.name.l.distinct.foreach(println)
```
Wynik potwierdzony testem:
```
LITERALY:
16
1
1
10
0
PARAMETRY_KOPIUJ:
wejscie
WYWOLUJACY_KOPIUJ:
main
IDENTYFIKATORY_W_MAIN:
argc
argv
p
```

### `cpg.literal` — wszystkie stałe literalne w kodzie

`cpg.literal.code.l` zwróciło `16, 1, 1, 10, 0` — dokładnie wszystkie stałe liczbowe obecne w
źródle (`bufor[16]`, `argc > 1`, wywołanie z argumentem `1` w `argv[1]`, `malloc(10)`, `return 0`).
Przydatne do szybkiego audytu „magicznych liczb" w kodzie albo wyszukiwania podejrzanych stałych
(np. rozmiarów buforów) bez ręcznego przeglądania źródła.

### `.caller` — nawigacja po grafie wywołań w odwrotnym kierunku

`cpg.method.name("kopiuj").caller.name.l` zwróciło `main` — **bez** pisania własnego zapytania
przeszukującego treść innych metod, CPGQL od razu daje **wszystkich wywołujących** daną metodę
poprzez krawędzie grafu wywołań (call graph) zbudowane przy tworzeniu CPG. To ten sam mechanizm,
na którym opiera się `reachableByFlows` (SKILL.md, przepis 7) — nawigacja idzie **przez granice
funkcji**, nie tylko w obrębie jednego pliku/metody.

### `.ast.isIdentifier` — wszystkie identyfikatory (zmienne) użyte w danej metodzie

`cpg.method.name("main").ast.isIdentifier.name.l.distinct` zwróciło `argc, argv, p` — `.ast`
schodzi do **wszystkich** węzłów drzewa składniowego pod daną metodą, `.isIdentifier` filtruje do
węzłów identyfikatorów (odwołań do zmiennych, nie ich deklaracji), `.distinct` usuwa powtórzenia
(każda zmienna użyta wielokrotnie liczy się raz). Szybki sposób na „jakich zmiennych używa ta
funkcja" bez ręcznego czytania kodu — przydatne przy analizie bardzo dużych, nieznanych funkcji.

## Wzorzec ogólny: budowa własnych zapytań

Z powyższych i z głównego skilla (przepisy 6-7) wyłania się spójny wzorzec API CPGQL:

1. **Wybór punktu startowego**: `cpg.method`, `cpg.call`, `cpg.literal`, `cpg.identifier`,
   `cpg.parameter` — każdy zwraca kolekcję węzłów danego typu z całego grafu.
2. **Filtrowanie**: `.name("wzorzec")` (dokładne dopasowanie albo regex), `.code("wzorzec")`
   (dopasowanie do oryginalnego tekstu źródłowego).
3. **Nawigacja po grafie**: `.caller` (kto wywołuje), `.callee`/`.call` (co jest wywoływane),
   `.parameter`/`.argument` (parametry/argumenty), `.ast`/`.astChildren` (poddrzewo składniowe).
4. **Analiza przepływu**: `.reachableByFlows(źródło)` (czy i jak dane źródło dociera do tego węzła).
5. **Materializacja wyniku**: `.l` (lista Scala), `.size` (liczba), `.code`/`.name` (wyciągnięcie
   konkretnego pola tekstowego z węzła) — bez `.l` na końcu zapytanie pozostaje **leniwym**
   opisem grafu (typ `Traversal`/`Iterator`), nie realną listą gotową do `foreach`/`println`.

Ten wzorzec (start → filtr → nawigacja → materializacja) wystarcza do zbudowania większości
własnych zapytań bezpieczeństwa bez potrzeby uczenia się pełnej dokumentacji CPGQL od podstaw —
połączenie tych kilku operatorów pokrywa zdecydowaną większość praktycznych pytań typu „czy X
dociera do Y", „kto wywołuje Z", „jakich stałych/zmiennych używa ta funkcja".
