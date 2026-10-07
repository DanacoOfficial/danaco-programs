---
skill: rdfgraphisomorphism
danaco-id: danaco-id-0206
program: rdfgraphisomorphism
plik: references/izomorfizm-i-roznice.md
temat: "Izomorfizm grafów RDF, węzły puste, kody wyjścia, formaty wejścia, różnica dwóch wersji grafu w Pythonie i narzędziami tekstowymi"
---

# Izomorfizm grafów i różnice wersji

## Kiedy czytać ten plik

Czytaj go, gdy `rdfgraphisomorphism` zwraca nieoczekiwany wynik (kod 1 dla plików, które wyglądają tak samo),
gdy trzeba ustalić, co dokładnie się różni między dwiema wersjami grafu, gdy graf ma węzły puste albo gdy
porównujesz bardzo duże pliki.

## Co oznacza „ten sam graf”

Dwa pliki RDF mogą mieć inną kolejność trójek, inne prefiksy, inny format i inne nazwy węzłów pustych, a
opisywać ten sam graf. `rdfgraphisomorphism` porównuje grafy przez izomorfizm, czyli sprawdza, czy istnieje
wzajemnie jednoznaczne odwzorowanie węzłów pustych między nimi. Nazwy węzłów pustych (`_:a`, `_:zz`) i kolejność
trójek nie mają znaczenia. Zmiana choćby jednego literału zmienia wynik.

Sprawdzone przypadki:

| Przypadek | Wynik |
|---|---|
| `_:a <x> "1". _:b <y> _:a.` i `_:zz <y> _:q. _:q <x> "1".` | kod 0 |
| zmiana literału z `"1"` na `"2"` | kod 1, na stderr `b1.nt != b3.nt` |
| plik i jego odwrotnie posortowana kopia | kod 0 |

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | grafy są takie same |
| 1 | grafy są różne (różne pary na stderr) |

Wynik jest tylko w kodzie wyjścia, więc w skryptach sprawdzaj `$?`. Przy kilku plikach porównywana jest każda
para.

## Formaty wejścia

Opcja `--format` przyjmuje: `xml` (domyślny), `n3`, `nt`, `trix`, `rdfa`. Turtle nie jest na liście:

- wczytuj Turtle jako `n3` (`--format=n3`), bo N3 jest nadzbiorem Turtle,
- albo najpierw zamień plik poleceniem `rdfpipe -i turtle -o nt` i użyj `--format=nt`.

Pułapka: domyślny format `xml` powoduje kod 1 dla identycznych plików Turtle, bo plik nie jest wczytywany
jako RDF/XML. Zawsze podawaj `--format` jawnie. Opcja `-s` dokłada graf ze standardowego wejścia.

## Węzły puste

Węzły puste (na przykład adres w `[ ex:miasto "Kraków" ]`) nie mają stałych nazw. Dlatego porównanie tekstowe
(`diff`, `comm`) widzi różnice tam, gdzie ich nie ma. Izomorfizm to rozwiązuje, ale kanonizacja grafów z
wieloma węzłami pustymi jest kosztowna i dla dużych grafów może trwać bardzo długo.

## Różnica trójka po trójce

Gdy grafy są różne i trzeba wskazać różnice, użyj funkcji `graph_diff` w Pythonie (środowisko `python-web`):

```python
from rdflib import Graph
from rdflib.compare import to_isomorphic, graph_diff
a = Graph().parse("stary.nt")
b = Graph().parse("nowy.nt")
wspolne, tylko_a, tylko_b = graph_diff(to_isomorphic(a), to_isomorphic(b))
for t in sorted(tylko_a): print("-", t)
for t in sorted(tylko_b): print("+", t)
```

Węzły puste dostają w wyniku stabilne nazwy kanoniczne (`cb...`), więc różnica jest powtarzalna.

Bez węzłów pustych wystarczą narzędzia tekstowe:

```bash
rdfpipe -o nt a.ttl 2>/dev/null | LC_ALL=C sort > a.nt
rdfpipe -o nt b.ttl 2>/dev/null | LC_ALL=C sort > b.nt
LC_ALL=C comm -3 a.nt b.nt
```

`LC_ALL=C` jest konieczne: w polskiej lokalizacji `comm` zgłasza „file 1 is not in sorted order”.

## Wydajność

Pomiar: porównanie dwóch plików po 200 000 trójek N-Triples trwało 13,4 s i zajęło 528 MB. Do kilku
milionów trójek jest to akceptowalne. Dla większych zbiorów dziel dane, porównuj podzbiory (po predykacie)
albo przenieś dane do bazy trójek.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1 dla identycznych Turtle | domyślny `--format=xml` | `--format=n3` albo konwersja do `nt` |
| porównanie trwa bardzo długo | wiele węzłów pustych w dużym grafie | dziel dane, porównuj podzbiory |
| brak komunikatu o różnicy | wynik tylko w kodzie | sprawdzaj `$?` |
| `diff` pokazuje różnice, a graf jest ten sam | inne etykiety węzłów pustych | używaj izomorfizmu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfgraphisomorphism` · danaco-id-0206 · plik `references/izomorfizm-i-roznice.md`
