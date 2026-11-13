---
skill: sparqlquery
danaco-id: danaco-id-0216
program: sparqlquery
plik: references/performance-and-integrations.md
temat: "Wydajność sparqlquery na plikach RDF, Python i rdflib, N-Triples w potokach, integracja z jq i duckdb, środowisko i ścieżki"
---

# Wydajność i integracje sparqlquery

## Kiedy czytać ten plik

Czytaj go, gdy zapytanie trwa długo lub zużywa dużo pamięci, gdy wiele zapytań ma dotyczyć tego samego dużego grafu,
gdy wynik trzeba przekazać dalej (`jq`, `duckdb`, `qsv`) albo gdy zapytania mają być częścią skryptu Pythona.
Składnia i formaty są w `references/syntax-and-formats.md`.

## Środowisko i ścieżki

| Element | Gdzie |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/sparqlquery` (nakładka na środowisko głosu) |
| środowisko Pythona z poleceniem | `/danaco-nexus/danaco-programs/audio/glos/srodowisko` (rdflib 7.6, dostarczony jako zależność) |
| rdflib w Pythonie do własnych skryptów | środowisko `python-web` (`python-web skrypt.py`) |
| konwersja formatów | `rdfpipe` |
| izomorfizm grafów | `rdflib.compare.isomorphic` w Pythonie środowiska |

Polecenie pochodzi z zależności środowiska głosu: działa, ale może zniknąć albo zmienić wersję przy przebudowie
tego środowiska. Do skryptów produkcyjnych używaj `python-web`. W środowisku `python-web` nie ma biblioteki
`networkx`, która jest w środowisku głosu.

`sparqlquery` niczego nie zapisuje poza wynikiem na standardowym wyjściu. Komunikaty wczytywania idą na stderr,
więc do potoku i do pliku wynikowego kieruj tylko stdout (`2>/dev/null` albo osobny plik dziennika).

## Pomiary wydajności

Zmierzone na grafie 200 000 trójek (100 tys. osób), jeden rdzeń:

| Operacja | Czas | Pamięć |
|---|---|---|
| `sparqlquery` z `COUNT` i `AVG` | 4,3 s | 282 MB |
| `rdfpipe` N-Triples na Turtle | 6,1 s | 329 MB |

Wynik zapytania `SELECT (COUNT(?s)) (AVG(?w))` na tym grafie to `100000,54.04`. Czas i pamięć rosną liniowo z liczbą
trójek, a pamięć wynosi około 2 do 3 KB na trójkę. Do kilku milionów trójek rdflib jest wystarczający. Dla
większych grafów dziel plik (`split -l 1000000 duzy.nt czesc_`), filtruj `grep` po predykacie albo przenieś dane
do bazy trójek (poza rdflib w pamięci).

## Wiele zapytań do jednego grafu

`sparqlquery` za każdym razem wczytuje cały plik. Jeśli do tego samego dużego grafu kierujesz wiele zapytań,
wczytaj graf raz w skrypcie Pythona i wykonaj kilka `g.query`:

```python
from rdflib import Graph
g = Graph()
g.parse("g.ttl")
for r in g.query("PREFIX ex: <http://przyklad.pl/> SELECT ?i WHERE { ?s ex:imie ?i } ORDER BY ?i"):
    print(r.i)
```

Uruchomienie: `python-web skrypt.py`. Aktualizacje SPARQL Update: `g.update("INSERT DATA { ... }")`.

## Grafy nazwane w Pythonie

```python
from rdflib import Dataset
d = Dataset()
d.parse("zb.trig", format="trig")
for r in d.query("SELECT ?g ?s ?st WHERE { GRAPH ?g { ?s <http://przyklad.pl/stanowisko> ?st } } ORDER BY ?g ?s"):
    print(r.g, r.s, r.st)
```

Taki sposób pozwala odpytywać wersje danych lub dane z różnych źródeł zapisane w jednym pliku TriG lub N-Quads.

## N-Triples w potokach tekstowych

Format N-Triples (jedna trójka w wierszu) pozwala analizować graf zwykłymi narzędziami:

```bash
rdfpipe -o nt g.ttl 2>/dev/null | LC_ALL=C sort > a.nt
cut -d' ' -f2 a.nt | sort | uniq -c | sort -rn | head
LC_ALL=C comm -3 a.nt b.nt
grep -F '<http://przyklad.pl/imie>' a.nt | wc -l
```

Pułapka: `sort` i `comm` w polskiej lokalizacji porządkują inaczej niż bajtowo, więc bez `LC_ALL=C` `comm` zgłasza
„file 1 is not in sorted order”. Przy węzłach pustych `comm` widzi różnice tam, gdzie ich nie ma (inne etykiety
`_:b0`); wtedy użyj porównania przez izomorfizm: `rdflib.compare.isomorphic` w Pythonie środowiska (`rdfgraphisomorphism` z rdflib 7.6.0 kończy się wyjątkiem `TypeError`).

## Integracje

| Program | Zastosowanie z wynikiem `sparqlquery` |
|---|---|
| `jq` | obróbka wyniku JSON: `jq '.results.bindings[].i.value'` |
| `duckdb`, `qsv` | analiza wyniku CSV z `-f csv` |
| `rdfpipe` | konwersja i nadanie prefiksów wynikowi CONSTRUCT |
| `rdflib.compare.isomorphic` | kontrola, że przekształcenie nie zmieniło grafu |
| `rdf2dot`, `rdfs2dot`, `dot` | rysunki grafu i schematu |
| `csv2rdf` | budowa RDF z CSV przed zapytaniem |
| `datasette` | publikacja tabel wynikowych jako przeglądarka WWW |
| `curl` | zapytania do punktów końcowych wymagających własnego User-Agent |

## Profil pliku RDF przed publikacją

Dwa zapytania wystarczają do wyłapania większości niespodzianek:

```sparql
SELECT ?klasa (COUNT(?s) AS ?ile) WHERE { ?s a ?klasa } GROUP BY ?klasa ORDER BY DESC(?ile)
```

```sparql
SELECT (COUNT(*) AS ?bezTypu) WHERE { ?s ?p ?o
  FILTER(isLiteral(?o) && datatype(?o) = <http://www.w3.org/2001/XMLSchema#string> && lang(?o) = "") }
```

Pierwsze pokazuje klasy z liczebnością, drugie literały bez typu i języka. Do raportu dołącz liczbę trójek
(`rdfpipe -o nt plik | wc -l`), listę klas, liczbę literałów bez typu i wynik reguł jakości.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sparqlquery` · danaco-id-0216 · plik `references/performance-and-integrations.md`
