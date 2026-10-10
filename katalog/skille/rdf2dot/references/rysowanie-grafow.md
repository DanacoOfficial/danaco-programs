---
skill: rdf2dot
danaco-id: danaco-id-0205
program: rdf2dot
plik: references/rysowanie-grafow.md
temat: "Rysowanie grafów RDF: język DOT, formaty wejścia, render Graphvizem, rdfs2dot, komunikaty stderr, wydajność"
---

# Rysowanie grafów RDF

## Kiedy czytać ten plik

Czytaj go, gdy zamieniasz graf RDF na rysunek (SVG, PNG), gdy `dot` zgłasza błąd składni w pliku `.dot`, gdy
`rdf2dot` kończy się `ParserError`, gdy chcesz narysować schemat klas zamiast danych albo gdy rysunek jest
nieczytelny, bo graf jest zbyt duży.

## Jak działa `rdf2dot`

`rdf2dot` (rdflib 7.6) czyta graf RDF z pliku lub standardowego wejścia i wypisuje na standardowe wyjście
diagram w języku DOT. Rysunek powstaje dopiero po renderze programem `dot` z pakietu Graphviz. Węzły to zasoby
i literały, krawędzie to właściwości z etykietą.

```bash
rdf2dot -f turtle graf.ttl | dot -Tpng -o graf.png
rdf2dot g.ttl 2>/dev/null | dot -Tsvg > graf.svg
```

Pomiar: graf z 22 trójek daje SVG o rozmiarze około 21 KB.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-f FORMAT` | format wejścia: `turtle`, `nt`, `xml`, `json-ld` i inne |
| `-h` | pomoc |
| plik lub `-` | wejście z pliku albo standardowe wejście |

`rdf2dot` nie ma długiej opcji `--help`: kończy się błędem `GetoptError`. Pomoc daje `-h`.

## Format wejścia

- Bez `-f` format jest zgadywany z rozszerzenia pliku.
- Dla standardowego wejścia zakładany jest Turtle. JSON-LD lub RDF/XML z potoku wymaga `-f json-ld` albo
  `-f xml`, inaczej `ParserError`.
- Przy mylącym rozszerzeniu podaj `-f` jawnie, na przykład `rdf2dot -f nt duzy.nt`.

## Komunikaty na stderr

Komunikaty „Loading ... as turtle” idą na stderr. Przekierowanie `2>&1` do pliku `.dot` psuje ten plik: `dot`
zgłasza błąd składni. Kieruj do pliku tylko standardowe wyjście, a stderr odrzuć (`2>/dev/null`) albo zapisz
osobno.

## Render Graphvizem

| Format | Polecenie |
|---|---|
| SVG | `dot -Tsvg > graf.svg` |
| PNG | `dot -Tpng -o graf.png` |
| PDF | `dot -Tpdf -o graf.pdf` |

SVG skaluje się bez strat i nadaje się do dokumentacji. PNG wybierz, gdy rysunek ma trafić do narzędzia, które
nie czyta SVG.

## Schemat zamiast danych: `rdfs2dot`

`rdfs2dot` rysuje schemat RDFS lub OWL: klasy, podklasy i właściwości z dziedziną. Pokazuje tylko zasoby
zadeklarowane jako `rdfs:Class` lub `owl:Class`; instancje, na przykład `ex:anna`, pomija. Dla pliku z
przepisów rysunek pokazuje klasę `Osoba` i podklasę `Pracownik`. Do diagramu samego schematu użyj `rdfs2dot`,
do diagramu danych `rdf2dot`.

## Wydajność i czytelność

- Czas i pamięć rosną z liczbą trójek. Dla setek węzłów `dot` potrafi liczyć minuty.
- Rysunek grafu z tysięcy węzłów jest nieczytelny. Zawęź graf do kilkudziesięciu węzłów zapytaniem
  `CONSTRUCT` (patrz `references/zawezanie-grafu.md`).
- Graf z węzłami pustymi rysuje się poprawnie; etykiety węzłów pustych nie mają znaczenia.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `dot` zgłasza błąd składni | `2>&1` do pliku `.dot` | kieruj do pliku tylko stdout |
| `ParserError` | JSON-LD lub RDF/XML z potoku bez `-f` | `-f json-ld` albo `-f xml` |
| `GetoptError` przy `--help` | brak długiej opcji | `rdf2dot -h` |
| nieczytelny rysunek | zbyt duży graf | zawęź `CONSTRUCT`-em |
| `Could not guess RDF format` | nietypowe rozszerzenie | `-f FORMAT` |
| polecenie zniknęło po przebudowie środowiska | zależność środowiska głosu | środowisko `python-web` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdf2dot` · danaco-id-0205 · plik `references/rysowanie-grafow.md`
