---
skill: rdfs2dot
danaco-id: danaco-id-0208
program: rdfs2dot
plik: references/dot-i-wywolania.md
temat: "Wywołania rdfs2dot, format wejścia, rysowanie przez dot, komunikaty na stderr, zawężanie dużych grafów, środowisko"
---

# Wywołania rdfs2dot i rysowanie przez dot

## Kiedy czytać ten plik

Czytaj go, gdy układasz wywołanie `rdfs2dot`, plik DOT jest uszkodzony (`syntax error`), program nie rozpoznaje
formatu wejścia, potrzebny jest obraz (SVG, PNG), albo ontologia jest zbyt duża na czytelny rysunek. Zakres
diagramu opisuje `references/zakres-diagramu.md`.

## Wywołanie

```bash
rdfs2dot -f turtle ontologia.ttl | dot -Tsvg -o ontologia.svg
```

| Element | Znaczenie |
|---|---|
| plik | wejście RDF; program czyta pliki albo standardowe wejście |
| `-f FORMAT` | format wejścia: `turtle`, `json-ld`, `nt`, `xml` i inne |
| `-h` | pomoc programu |
| wynik | diagram w języku DOT na standardowym wyjściu |

Zasady:

1. Bez `-f` program zgaduje format z rozszerzenia pliku, a dla danych ze standardowego wejścia zakłada Turtle.
   Dla JSON-LD z potoku podaj `-f json-ld`.
2. Pomoc wywołuj opcją `-h`. Opcja `--help` kończy się wyjątkiem `GetoptError`, bo program nie zna długich opcji.
3. Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy (`rdfs2dot -h`).

## Komunikaty na stderr

Program wypisuje komunikaty wczytywania na stderr (na przykład „Loading ...”). Jeśli przekierujesz stderr do
pliku z diagramem, plik DOT będzie uszkodzony, a `dot` zgłosi `syntax error in line 1 near 'Loading'`. Przekierowuj
tylko standardowe wyjście do pliku DOT:

```bash
rdfs2dot -f turtle ontologia.ttl 2>/dev/null > schemat.dot
```

Nie używaj przekierowania, które łączy oba strumienie w jednym pliku (`> schemat.dot 2>&1`). Do potoku z `dot`
dodawaj `2>/dev/null` po `rdfs2dot`.

## Rysowanie przez dot

`dot` należy do pakietu Graphviz i zamienia DOT na obraz:

| Wynik | Polecenie |
|---|---|
| SVG | `dot -Tsvg schemat.dot -o schemat.svg` |
| PNG | `dot -Tpng schemat.dot -o schemat.png` |
| PDF | `dot -Tpdf schemat.dot -o schemat.pdf` |

SVG jest najlepszy do dokumentacji internetowej (skaluje się bez utraty jakości), PNG do prezentacji, PDF do
druku. Diagram z `rdf2dot` dla 22 trójek miał rozmiar około 21 KB w SVG.

## Duże ontologie

Przy setkach klas diagram bywa nieczytelny, a `dot` potrafi liczyć minuty. Zawęź dane przed rysowaniem:

1. Wybierz fragment ontologii zapytaniem CONSTRUCT (`sparqlquery -f turtle -q ...`), na przykład klasy jednej gałęzi.
2. Zapisz fragment do pliku i narysuj go `rdfs2dot`.
3. Dla pozostałych gałęzi narysuj osobne diagramy.

## Format wejścia

Obsługiwane serializacje to te, które zna rdflib: Turtle, N-Triples, RDF/XML, JSON-LD, N3, TriG, N-Quads, TriX
i HexT. Jeżeli rozszerzenie jest nietypowe, podaj `-f` jawnie albo zamień plik na Turtle poleceniem
`rdfpipe -o turtle plik > plik.ttl`.

## Środowisko

| Element | Gdzie |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/rdfs2dot` (nakładka na środowisko głosu) |
| środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko` (rdflib 7.6 jako zależność) |
| rysowanie | `dot` (Graphviz) w PATH |

Polecenie pochodzi z zależności środowiska głosu: działa, ale może zniknąć albo zmienić wersję przy przebudowie
tego środowiska. Wyniki zapisuj w katalogu projektu lub w `$TMPDIR`; program niczego nie zapisuje sam.

## Kontrola wyniku

1. Plik DOT zaczyna się od słowa `digraph`.
2. `dot -Tsvg` kończy się kodem 0 i tworzy niepusty plik.
3. Obraz zawiera oczekiwane klasy i krawędzie podklas.
4. Brak instancji na diagramie jest oczekiwany; potrzebne instancje rysuje `rdf2dot`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfs2dot` · danaco-id-0208 · plik `references/dot-i-wywolania.md`
