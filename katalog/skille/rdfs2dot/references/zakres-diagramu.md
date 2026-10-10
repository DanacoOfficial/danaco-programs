---
skill: rdfs2dot
danaco-id: danaco-id-0208
program: rdfs2dot
plik: references/zakres-diagramu.md
temat: "Co pokazuje rdfs2dot: klasy, podklasy, właściwości z dziedziną i zakresem; czego nie pokazuje; wybór między rdfs2dot i rdf2dot"
---

# Zakres diagramu rdfs2dot

## Kiedy czytać ten plik

Czytaj go, gdy na diagramie brakuje elementów, które spodziewasz się zobaczyć (na przykład instancji), gdy wybierasz
między `rdfs2dot` a `rdf2dot`, albo gdy musisz wyjaśnić zamawiającemu, co przedstawia wygenerowany schemat. Wywołania,
formaty wejścia i sposób rysowania opisuje `references/dot-i-wywolania.md`.

## Co przedstawia diagram

`rdfs2dot` czyta graf RDF i rysuje jego warstwę schematu jako graf skierowany w języku DOT:

| Element schematu | Jak jest rysowany |
|---|---|
| klasa (`rdfs:Class`, `owl:Class`) | węzeł |
| podklasa (`rdfs:subClassOf`) | krawędź od podklasy do nadklasy |
| właściwość | krawędź z etykietą nazwy właściwości |
| dziedzina (`rdfs:domain`) | początek krawędzi właściwości |
| zakres (`rdfs:range`) | koniec krawędzi właściwości |

Dla przykładu z pliku `assets/g.ttl` diagram przedstawia klasy `Osoba` i `Pracownik` z relacją podklasy oraz
właściwość `pracujeW` łączącą `Pracownik` z `Firma`.

## Czego diagram nie przedstawia

1. **Instancji.** Zasoby, które są tylko egzemplarzami klas (w przykładzie `anna`, `jan`, `danaco`), nie trafiają na
   diagram. Pokazuje on wyłącznie zasoby zadeklarowane jako klasy i właściwości RDFS.
2. **Literałów i wartości właściwości.** Imię czy wiek konkretnej osoby nie są częścią schematu.
3. **Ograniczeń OWL poza podstawowymi.** Diagram opiera się na klasach, podklasach, dziedzinach i zakresach.
4. **Właściwości bez dziedziny i zakresu.** Nie mają dokąd poprowadzić krawędzi.

Jeśli instancje mają być widoczne, użyj `rdf2dot`, który rysuje cały graf: wszystkie trójki, węzły i krawędzie z
etykietą właściwości.

## Wybór programu

| Potrzeba | Program |
|---|---|
| diagram klas ontologii RDFS lub OWL | `rdfs2dot` |
| schemat słownika RDF jako obrazek | `rdfs2dot` |
| diagram wszystkich trójek, także instancji | `rdf2dot` |
| diagram pisany ręcznie | `d2` albo `mermaid` |
| zapytanie o konkretne klasy lub właściwości | `sparqlquery` |
| zmiana formatu pliku | `rdfpipe` |

## Czytanie diagramu

1. Zacznij od węzłów klas bez nadklas; to korzenie hierarchii.
2. Podążaj krawędziami podklas w górę, żeby zobaczyć dziedziczenie.
3. Czytaj krawędzie właściwości od dziedziny do zakresu: „Pracownik pracujeW Firma”.
4. Brak krawędzi właściwości oznacza, że w grafie nie zadeklarowano jej dziedziny lub zakresu.

## Przygotowanie ontologii pod diagram

Aby diagram był kompletny:

- zadeklaruj każdą klasę jawnie (`a owl:Class` lub `a rdfs:Class`),
- dla właściwości podaj `rdfs:domain` i `rdfs:range`,
- relacje dziedziczenia zapisuj przez `rdfs:subClassOf`,
- nadaj klasom etykiety `rdfs:label`, jeśli diagram ma być czytany przez zamawiającego.

Kontrolę kompletności schematu można wykonać zapytaniem `sparqlquery`, na przykład wypisać właściwości bez
dziedziny: `SELECT ?p WHERE { ?p a owl:ObjectProperty FILTER NOT EXISTS { ?p rdfs:domain ?d } }`.

## Ograniczenia programu

- Program rysuje to, co jest w grafie; nie wnioskuje brakujących relacji.
- Przy dużych ontologiach (setki klas) diagram bywa nieczytelny; zawęź graf przed rysowaniem.
- Wynik jest tekstem w języku DOT; do obrazu potrzebny jest `dot` (Graphviz).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfs2dot` · danaco-id-0208 · plik `references/zakres-diagramu.md`
