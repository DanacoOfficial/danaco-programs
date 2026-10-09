---
name: rdflib
description: "Dane powiązane (RDF, linked data) na serwerze Danaco z rdflib 7.6 — polecenia rdfpipe (zamiana formatów Turtle, N-Triples, N-Quads, RDF/XML, JSON-LD, TriG, TriX, HexT), sparqlquery (SPARQL SELECT, ASK, CONSTRUCT, DESCRIBE na plikach i punktach końcowych, wynik JSON/CSV/XML/Turtle), rdf2dot i rdfs2dot (rysunek grafu i ontologii przez Graphviz) oraz rdfgraphisomorphism (czy dwa pliki to ten sam graf, niezależnie od kolejności trójek i węzłów pustych), a także API Pythona (python-web): budowa grafu, zapytania, różnice grafów. Użyj, gdy pada „przekonwertuj Turtle na JSON-LD”, „zapytanie SPARQL do pliku”, „narysuj ontologię”, „czy po konwersji nic nie zginęło”, „dane strukturalne schema.org”, „porównaj dwie wersje grafu”, „wyciągnij z RDF tabelę CSV”. CSV→RDF: csv2rdf (skill dane-tabelaryczne); duże bazy trójek (dziesiątki milionów) — nie rdflib w pamięci."
license: rdflib — BSD-3-Clause; bez ograniczeń użycia komercyjnego. Graphviz (dot) — EPL-1.0.
---

# rdflib — konwersja, zapytania SPARQL, porównanie i rysunki grafów RDF

## 1. Do czego służy, kiedy sięgać, a kiedy nie

RDF zapisuje wiedzę jako trójki **podmiot – orzeczenie – obiekt** (np. `ex:anna ex:pracujeW ex:danaco`).
Ten sam graf ma wiele zapisów (serializacji): Turtle (czytelny dla człowieka), N-Triples (jedna trójka
w wierszu — dobry do `grep`, `sort`, `diff`), RDF/XML, JSON-LD (dane strukturalne na stronach WWW,
schema.org), TriG i N-Quads (grafy nazwane). rdflib 7.6 to biblioteka Pythona z czterema poleceniami
wiersza poleceń i nakładką porównującą grafy.

| Polecenie | Do czego |
|---|---|
| `rdfpipe` | wczytuje RDF (plik, URL, stdin `-`) i zapisuje w innym formacie na stdout |
| `sparqlquery` | zapytanie SPARQL do plików (także kilku naraz), stdin albo punktu końcowego |
| `rdf2dot` | graf danych (węzły, krawędzie z etykietą właściwości) w języku DOT |
| `rdfs2dot` | schemat RDFS/OWL (klasy, podklasy, właściwości z dziedziną) w języku DOT |
| `rdfgraphisomorphism` | czy pliki opisują ten sam graf (kod 0 = tak, 1 = nie) |

Kiedy sięgać:
- konwersja formatów RDF (Turtle ↔ JSON-LD ↔ RDF/XML ↔ N-Triples), także dla danych schema.org;
- wyciągnięcie odpowiedzi z pliku RDF zapytaniem SPARQL i oddanie jej jako CSV/JSON;
- kontrola, że konwersja lub „uporządkowanie” pliku nie zmieniło grafu;
- rysunek małej ontologii lub fragmentu grafu do dokumentacji;
- skrypt Pythona budujący lub łączący grafy (API rdflib).

Kiedy NIE — i czym:

| Sytuacja | Czym | Dlaczego |
|---|---|---|
| CSV z metadanymi → RDF | `csv2rdf` (skill `dane-tabelaryczne`) | standard W3C CSVW |
| Dziesiątki milionów trójek, stała baza z serwerem SPARQL | silnik grafowy (brak na serwerze — zgłoś potrzebę) | rdflib trzyma graf w pamięci (ok. 2,6 KB na trójkę przy 200 tys.) |
| Analiza tabel, agregaty na dużych danych | `duckdb`, `qsv` | znacznie szybsze |
| Walidacja kształtów SHACL | brak `pyshacl` na serwerze — reguły jako zapytania `ASK` (przepis 9) | |
| Wnioskowanie OWL/RDFS | brak `owlrl` — proste reguły jako `CONSTRUCT` (przepis 7) | |
| Graf ogólny (sieć kontaktów, zależności) bez semantyki RDF | `networkx` (środowisko python-glos), Graphviz `dot` | prostsze |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| `rdfpipe`, `sparqlquery`, `rdf2dot`, `rdfs2dot` | `/danaco-nexus/danaco-programs/bin/` → `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/` |
| `rdfgraphisomorphism` | `/danaco-nexus/danaco-programs/bin/rdfgraphisomorphism` (nakładka Pythona na `rdflib.compare.isomorphic`) |
| rdflib 7.6.0 w Pythonie | środowiska `python-web` (zalecane do skryptów), `dzwiek/glos`, `kod/scancode` |
| Graphviz | `dot` (w PATH) |

Polecenia pochodzą ze środowiska głosu (rdflib przyszedł tam jako zależność) — działają niezależnie
od jego przeznaczenia. Do własnych skryptów używaj `python-web` (`python-web skrypt.py`). W tym
środowisku NIE ma `networkx` (jest w `dzwiek/glos`).

## 3. Pliki tymczasowe i cache

rdflib niczego nie zapisuje poza plikami, które wskażesz. Pracuj w katalogu projektu albo w `$TMPDIR`
(`/danaco-nexus/danaco-cache/konta/<konto>/tmp`). Wczytywanie z URL (`rdfpipe https://…`) wymaga sieci — w
piaskownicy Nexusa sieć idzie przez pośrednika, więc pobierz plik i pracuj lokalnie.

## 4. Formaty

| Nazwa w `-i/-o` | Rozszerzenie | Uwagi |
|---|---|---|
| `turtle`, `ttl` | `.ttl` | czytelny, z prefiksami; `longturtle` — jeden predykat w wierszu (dobry do diff) |
| `nt`, `ntriples`, `nt11` | `.nt` | jedna trójka w wierszu; idealny do `sort`/`diff`/`grep` i łączenia `cat` |
| `xml`, `pretty-xml` | `.rdf`, `.owl` | RDF/XML; `pretty-xml` zagnieżdża opisy |
| `json-ld` | `.jsonld` | dane strukturalne stron; kontekst przez `context=` w API |
| `n3` | `.n3` | nadzbiór Turtle |
| `trig`, `nquads`, `trix` | `.trig`, `.nq`, `.trix` | grafy nazwane (zbiory danych) |
| `hext` | `.hext` | JSON w wierszach (strumieniowy) |

Bez `-i` rdfpipe zgaduje format po rozszerzeniu. Parametry parsera/serializera: `FORMAT:(+)KW1,-KW2,KW3=WARTOŚĆ`.
Prefiksy w wyniku: `--ns=ex=http://przyklad.pl/`.

## 5. Przepisy krok po kroku (sprawdzone 01.10.2026)

Przykładowy plik `g.ttl` (22 trójki po zamianie na N-Triples):

```turtle
@prefix ex: <http://przyklad.pl/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
ex:Osoba a owl:Class ; rdfs:label "Osoba"@pl .
ex:Pracownik a owl:Class ; rdfs:subClassOf ex:Osoba ; rdfs:label "Pracownik"@pl .
ex:imie a owl:DatatypeProperty ; rdfs:domain ex:Osoba .
ex:pracujeW a owl:ObjectProperty ; rdfs:domain ex:Pracownik ; rdfs:range ex:Firma .
ex:anna a ex:Pracownik ; ex:imie "Anna" ; ex:pracujeW ex:danaco ; ex:wiek "34"^^xsd:integer .
ex:jan a ex:Osoba ; ex:imie "Jan" ; ex:wiek "51"^^xsd:integer .
ex:danaco a ex:Firma ; rdfs:label "Danaco" ; ex:adres [ ex:miasto "Kraków" ; ex:kod "30-001" ] .
```

### Przepis 1. Zamiana formatu

```bash
rdfpipe -o nt g.ttl > g.nt                  # 22 wiersze-trójki
rdfpipe -o json-ld g.ttl > g.jsonld         # lista obiektów z "@id", "@type"
rdfpipe -o longturtle g.ttl > g.long.ttl    # Turtle do przeglądu zmian w git
rdfpipe -i nt -o turtle --ns=ex=http://przyklad.pl/ g.nt > g2.ttl
```

Komunikaty o wczytywaniu idą na stderr — do potoku dawaj `2>/dev/null`.

### Przepis 2. Sprawdzenie, że konwersja niczego nie zgubiła

```bash
rdfpipe -o nt g.ttl > a.nt
rdfpipe -o nt g.jsonld > b.nt
rdfgraphisomorphism --format=nt a.nt b.nt && echo "ten sam graf"
```

`rdfgraphisomorphism` porównuje przez izomorfizm: nazwy węzłów pustych (`_:a`, `_:zz`) i kolejność
trójek nie mają znaczenia. Sprawdzone: `_:a <x> "1". _:b <y> _:a.` i `_:zz <y> _:q. _:q <x> "1".`
→ kod 0; zmiana literału na `"2"` → kod 1 i na stderr `b1.nt != b3.nt`. Opcje: `--format` =
`xml` (domyślny!), `n3`, `nt`, `trix`, `rdfa`; `-s` dokłada graf ze stdin. Turtle wczytuj jako `n3`
albo najpierw zamień na `nt`. Przy kilku plikach porównywana jest każda para.

### Przepis 3. SELECT do CSV

```bash
sparqlquery -f csv -q 'PREFIX ex: <http://przyklad.pl/>
SELECT ?kto ?imie ?wiek WHERE { ?kto ex:imie ?imie ; ex:wiek ?wiek FILTER(?wiek > 40) } ORDER BY ?imie' g.ttl
# kto,imie,wiek
# http://przyklad.pl/jan,Jan,51
```

Domyślne formaty wyniku: SELECT → JSON (SPARQL Results JSON), ASK → XML, CONSTRUCT/DESCRIBE → Turtle.
W skryptach zawsze podawaj `-f` (`json`, `csv`, `tsv`, `xml`, `turtle`, `nt`…). Zapytanie z pliku:
`-qf zapytanie.rq`. Kilka plików naraz: `sparqlquery -f csv -qf q.rq a.ttl b.ttl c.nt`.

### Przepis 4. ASK w warunku skryptu

```bash
if sparqlquery -f json -q 'ASK { ?s a <http://przyklad.pl/Pracownik> }' g.ttl 2>/dev/null | grep -q '"boolean": true'; then
  echo "są pracownicy"
fi
```

### Przepis 5. CONSTRUCT — nowy graf z zapytania

```bash
sparqlquery -f turtle -q 'PREFIX ex: <http://przyklad.pl/>
CONSTRUCT { ?k ex:nazwa ?i } WHERE { ?k ex:imie ?i }' g.ttl > nazwy.ttl
```

Pułapka: prefiksy z zapytania NIE przechodzą do wyniku — w Turtle pojawi się `ns1:jan ns1:nazwa "Jan"`.
Graf jest poprawny, ale nieczytelny; popraw: `rdfpipe -i turtle -o turtle --ns=ex=http://przyklad.pl/ nazwy.ttl`.

### Przepis 6. Agregaty, OPTIONAL, grupowanie

```sparql
PREFIX ex: <http://przyklad.pl/>
SELECT ?klasa (COUNT(?s) AS ?ile) (AVG(?w) AS ?srednia)
WHERE { ?s a ?klasa . OPTIONAL { ?s ex:wiek ?w } }
GROUP BY ?klasa ORDER BY DESC(?ile)
```

Zmierzone na 200 000 trójek (100 tys. osób): `SELECT (COUNT(?s)) (AVG(?w))` → 4,3 s, 282 MB pamięci;
wynik `100000,54.04`.

### Przepis 7. Proste wnioskowanie RDFS jako CONSTRUCT (zamiast owlrl)

Każdy Pracownik jest Osobą:

```sparql
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
CONSTRUCT { ?s a ?nad } WHERE { ?s a ?pod . ?pod rdfs:subClassOf+ ?nad }
```

Wynik połącz z oryginałem: `cat <(rdfpipe -o nt g.ttl) <(sparqlquery -f nt -qf wnioski.rq g.ttl) | sort -u > pelny.nt`.

### Przepis 8. DESCRIBE — wszystko o zasobie

```bash
sparqlquery -f turtle -q 'DESCRIBE <http://przyklad.pl/anna>' g.ttl
```

### Przepis 9. Reguły jakości danych jako ASK (zamiast SHACL)

```bash
# każdy Pracownik musi mieć imię — szukamy naruszeń
sparqlquery -f csv -q 'PREFIX ex: <http://przyklad.pl/>
SELECT ?s WHERE { ?s a ex:Pracownik FILTER NOT EXISTS { ?s ex:imie ?i } }' dane.ttl
```

Pusta tabela (sam nagłówek) = brak naruszeń. Zbiór takich zapytań w katalogu `reguly/*.rq` i pętla
w skrypcie dają powtarzalną walidację.

### Przepis 10. Rysunek grafu i schematu

```bash
rdf2dot g.ttl 2>/dev/null | dot -Tsvg > graf.svg        # 21 KB SVG dla 22 trójek
rdfs2dot g.ttl 2>/dev/null | dot -Tpng > schemat.png    # klasy Osoba ← Pracownik
rdf2dot -f nt duzy.nt …                                 # -f FORMAT, gdy rozszerzenie mylące
```

`rdf2dot`/`rdfs2dot` nie znają `--help` (kończą się `GetoptError`) — pomoc: `-h`. Duże grafy najpierw
zawęź `CONSTRUCT`-em do kilkudziesięciu węzłów, inaczej rysunek jest nieczytelny. `rdfs2dot` pokazuje
tylko zasoby zadeklarowane jako `rdfs:Class`/`owl:Class` — instancje (np. `ex:anna`) pomija.

### Przepis 11. Python: budowa, zapytanie, zapis (python-web)

```python
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF
g = Graph(); g.parse("g.ttl")                 # format po rozszerzeniu
EX = Namespace("http://przyklad.pl/"); g.bind("ex", EX)
g.add((EX.ewa, RDF.type, EX.Osoba))
g.add((EX.ewa, EX.imie, Literal("Ewa", lang="pl")))
print(len(g))                                 # 24
for r in g.query("PREFIX ex: <http://przyklad.pl/> SELECT ?i WHERE { ?s ex:imie ?i } ORDER BY ?i"):
    print(r.i)                                # Anna, Jan, Ewa (porządek: literały bez języka przed @pl)
g.serialize("wynik.ttl", format="turtle")
```

Uruchomienie: `python-web skrypt.py`. Aktualizacje SPARQL Update: `g.update("INSERT DATA { … }")`.

### Przepis 12. Różnica dwóch wersji grafu (co dodano, co usunięto)

```python
from rdflib import Graph
from rdflib.compare import to_isomorphic, graph_diff
a = Graph().parse("stary.nt"); b = Graph().parse("nowy.nt")
wspolne, tylko_a, tylko_b = graph_diff(to_isomorphic(a), to_isomorphic(b))
for t in sorted(tylko_a): print("-", t)
for t in sorted(tylko_b): print("+", t)
```

Węzły puste dostają w wyniku stabilne nazwy kanoniczne (`cb…`), więc różnica jest powtarzalna.
Bez węzłów pustych wystarczy: `rdfpipe -o nt a.ttl | sort > a.nt; …; diff a.nt b.nt`.

### Przepis 13. Dane strukturalne strony (schema.org JSON-LD)

```bash
rdfpipe -i json-ld -o turtle produkt.jsonld        # sprawdzenie, co faktycznie mówi znacznik
sparqlquery -f csv -q 'PREFIX s: <https://schema.org/>
SELECT ?nazwa ?cena WHERE { ?p a s:Product ; s:name ?nazwa ; s:offers/s:price ?cena }' produkt.jsonld
```

Uwaga na `http://schema.org/` vs `https://schema.org/` w kontekście JSON-LD — od tego zależą IRI
w grafie i dopasowanie zapytań. Wyciąganie JSON-LD ze stron: `extruct` (skill `analiza-tresci-i-stron-www`).

### Przepis 14. Duże pliki

Zmierzone (200 000 trójek N-Triples, 1 rdzeń): `rdfpipe nt→turtle` 6,1 s i 329 MB;
`sparqlquery COUNT/AVG` 4,3 s i 282 MB; `rdfgraphisomorphism` dwóch takich plików 13,4 s i 528 MB.
Wniosek: do kilku milionów trójek rdflib jest w porządku (pamięć ~2–3 KB/trójkę); więcej — dziel
plik (`split -l 1000000 duzy.nt czesc_`), filtruj `grep` po predykacie albo przenieś do bazy.

### Przepis 15. Grafy nazwane (TriG, N-Quads) — wersje i źródła danych

Grafy nazwane trzymają w jednym pliku kilka grafów, np. stan danych na różne lata albo z różnych
źródeł. Plik `zb.trig`:

```turtle
@prefix ex: <http://przyklad.pl/> .
ex:g2025 { ex:anna ex:stanowisko "analityk" . }
ex:g2026 { ex:anna ex:stanowisko "kierownik" . ex:jan ex:stanowisko "analityk" . }
```

```bash
rdfpipe -o nquads zb.trig      # 3 czwórki: trójka + nazwa grafu na końcu wiersza
```

Pułapka (sprawdzona): `sparqlquery` wczytuje pliki do zwykłego grafu, więc zapytanie z `GRAPH ?g { … }`
na pliku TriG zwraca **pusty** wynik. Grafy nazwane odpytuj w Pythonie przez `Dataset`:

```python
from rdflib import Dataset
d = Dataset(); d.parse("zb.trig", format="trig")
for r in d.query("SELECT ?g ?s ?st WHERE { GRAPH ?g { ?s <http://przyklad.pl/stanowisko> ?st } } ORDER BY ?g ?s"):
    print(r.g, r.s, r.st)
# http://przyklad.pl/g2025 http://przyklad.pl/anna analityk
# http://przyklad.pl/g2026 http://przyklad.pl/anna kierownik
# http://przyklad.pl/g2026 http://przyklad.pl/jan analityk
```

### Przepis 16. JSON-LD z kontekstem (zwięzły zapis dla aplikacji)

`rdfpipe -o json-ld` daje pełne IRI w kluczach. Dla programistów aplikacji lepszy jest zapis
z kontekstem (`@context`), który skraca nazwy:

```python
from rdflib import Graph
g = Graph().parse("g.ttl")
ctx = {"ex": "http://przyklad.pl/", "imie": "ex:imie",
       "wiek": {"@id": "ex:wiek", "@type": "http://www.w3.org/2001/XMLSchema#integer"}}
open("g.jsonld", "w").write(g.serialize(format="json-ld", context=ctx, indent=1))
# {"@context": {...}, "@graph": [{"@id": "ex:pracujeW", ...}, ...]}
```

Kontekst nie zmienia grafu — `rdfgraphisomorphism` potwierdzi, że to ten sam graf co `g.ttl`
(po zamianie obu na `nt`).

### Przepis 17. Zdalny punkt końcowy SPARQL (Wikidata) — przez curl

`sparqlquery https://query.wikidata.org/sparql -q …` kończy się na serwerze po 0,5 s błędem
`ValueError: You did something wrong formulating either the URI or your SPARQL query` — Wikidata
wymaga własnego nagłówka User-Agent, którego rdflib nie wysyła. Działa `curl` (sprawdzone, kod 200):

```bash
curl -s -G https://query.wikidata.org/sparql -H 'Accept: text/csv' -A 'DanacoBot/1.0 (kontakt@firma.pl)' \
  --data-urlencode 'query=SELECT ?item ?itemLabel WHERE {
    ?item <http://www.wikidata.org/prop/direct/P31> <http://www.wikidata.org/entity/Q515> ;
          <http://www.wikidata.org/prop/direct/P17> <http://www.wikidata.org/entity/Q36> .
    SERVICE wikibase:label { bd:serviceParam wikibase:language "pl" } } LIMIT 3'
# item,itemLabel
# http://www.wikidata.org/entity/Q255385,Miastko
```

`Accept: text/csv` → CSV, `application/sparql-results+json` → JSON, `text/turtle` przy CONSTRUCT.
Szanuj limity publicznych punktów końcowych (zapytanie do 60 s, rozsądne `LIMIT`); wynik zapisz do
pliku i dalej pracuj lokalnie. W piaskownicy Nexusa sieć idzie przez pośrednika — gdy zapytanie
zwraca błąd połączenia, poproś użytkownika o eksport danych.

### Przepis 18. N-Triples w potokach uniksowych

N-Triples (jedna trójka w wierszu) pozwala analizować graf zwykłymi narzędziami tekstowymi:

```bash
rdfpipe -o nt g.ttl 2>/dev/null | LC_ALL=C sort > a.nt
cut -d' ' -f2 a.nt | sort | uniq -c | sort -rn | head      # najczęstsze predykaty (7× rdf:type …)
LC_ALL=C comm -3 a.nt b.nt                                  # różnica dwóch wersji bez węzłów pustych
grep -F '<http://przyklad.pl/imie>' a.nt | wc -l             # ile imion
cat a.nt c.nt | LC_ALL=C sort -u > suma.nt                  # suma grafów
```

Pułapka: `comm` i `sort` w polskiej lokalizacji (`pl_PL.UTF-8`) porządkują inaczej niż bajtowo —
bez `LC_ALL=C` `comm` zgłasza „file 1 is not in sorted order”. Przy węzłach pustych `comm` widzi
różnice tam, gdzie ich nie ma (inne etykiety `_:b0`) — wtedy przepis 12.

### Przepis 19. Profil pliku przed publikacją

Zanim oddasz zbiór RDF, sprawdź, co w nim jest — dwa zapytania wystarczą do wyłapania większości
niespodzianek (sprawdzone na `g.ttl`):

```bash
sparqlquery -f csv -q 'SELECT ?klasa (COUNT(?s) AS ?ile) WHERE { ?s a ?klasa } GROUP BY ?klasa ORDER BY DESC(?ile)' g.ttl
# owl:Class 2, owl:DatatypeProperty 1, owl:ObjectProperty 1, ex:Pracownik 1, ex:Osoba 1, ex:Firma 1
sparqlquery -f csv -q 'SELECT (COUNT(*) AS ?bezTypu) WHERE { ?s ?p ?o
  FILTER(isLiteral(?o) && datatype(?o) = <http://www.w3.org/2001/XMLSchema#string> && lang(?o) = "") }' g.ttl
# bezTypu = 5 (np. "Anna", "30-001") — czy na pewno mają być zwykłymi napisami bez języka?
```

Do raportu dołącz liczbę trójek (`rdfpipe -o nt plik | wc -l`), listę klas z liczebnością, liczbę
literałów bez typu i języka oraz wynik reguł jakości z przepisu 9.

## 6. Integracja z innymi programami serwera

- `csv2rdf`, `csvw2json`, `csvwvalidate` — CSV na RDF według CSVW (skill `dane-tabelaryczne`).
- `dot` (Graphviz) — rysunki z `rdf2dot`/`rdfs2dot`; skill `dot`.
- `jq` — obróbka JSON-LD i wyników SPARQL JSON (`jq '.results.bindings[].i.value'`).
- `duckdb`, `qsv` — analiza wyników CSV z `sparqlquery -f csv`.
- `extruct` — dane strukturalne (JSON-LD, Microdata, RDFa) ze stron WWW.
- `datasette` — publikacja tabel wynikowych jako przeglądarka WWW.

## 7. Wydajność

- Czas i pamięć rosną liniowo z liczbą trójek (przepis 14). Parsowanie N-Triples jest najszybsze,
  RDF/XML i JSON-LD wolniejsze.
- `sparqlquery` za każdym razem wczytuje cały plik — wiele zapytań do tego samego dużego grafu rób
  w jednym skrypcie Pythona (wczytanie raz, kilka `g.query`).
- Rysowanie przez Graphviz: przy setkach węzłów `dot` potrafi liczyć minuty — zawęż graf.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `rdfgraphisomorphism` zwraca 1 dla identycznych Turtle | domyślny `--format=xml` | `--format=n3` albo zamień na `nt` |
| `ns1:`, `ns2:` w wyniku CONSTRUCT | prefiksy zapytania nie trafiają do grafu | `rdfpipe … --ns=ex=…` |
| `GetoptError` przy `rdf2dot --help` | brak długiej opcji | `rdf2dot -h` |
| Pusty wynik SELECT mimo danych | `http` vs `https`, ukośnik na końcu IRI, literał z językiem (`"Anna"@pl` ≠ `"Anna"`) | `FILTER(str(?i) = "Anna")`, sprawdź IRI w `nt` |
| Porównanie liczb nie działa | literał bez typu (`"34"`) | dane z `^^xsd:integer` albo `xsd:integer(?w) > 40` |
| `Could not guess RDF format` | nietypowe rozszerzenie | `-i turtle` / `-f FORMAT` |
| Proces zjada kilka GB | graf wielomilionowy w pamięci | dziel plik, filtruj, baza trójek |
| Komunikaty „Loading … done” w pliku wynikowym | stderr przekierowany do pliku | `2>/dev/null` albo osobny plik dziennika |
| `GRAPH ?g { … }` na pliku TriG zwraca pusty wynik | `sparqlquery` łączy wszystko w jeden graf | `Dataset` w Pythonie (przepis 15) |
| `ValueError: You did something wrong formulating…` przy Wikidata | brak nagłówka User-Agent | `curl -A …` (przepis 17) |
| `comm: file 1 is not in sorted order` | sortowanie w lokalizacji polskiej | `LC_ALL=C sort` i `LC_ALL=C comm` |
| `ModuleNotFoundError: networkx` w `python-web` | biblioteki nie ma w tym środowisku | analiza grafu w `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python` (ma networkx) albo eksport do `dot` |

## 9. Checklista

- [ ] Format wejścia znany (rozszerzenie lub `-i`), prefiksy ustawione w wyniku.
- [ ] Po konwersji: `rdfgraphisomorphism --format=nt` (kod 0).
- [ ] Zapytania w plikach `.rq` w repozytorium, wynik z jawnym `-f`.
- [ ] Liczby i daty z typami `xsd:` — inaczej FILTER porównuje napisy.
- [ ] Duże dane: zmierzona pamięć, ewentualny podział.
- [ ] Rysunki tylko z zawężonego grafu.

## 10. Ścieżka nauki

1. Przepisy 1–2 (konwersja i kontrola izomorfizmu).
2. Przepisy 3–6 (SPARQL: SELECT, ASK, CONSTRUCT, agregaty).
3. Przepis 9 (reguły jakości) i 7 (proste wnioskowanie).
4. Przepisy 11–12 (Python i różnice wersji) — automatyzacja.
5. Przepis 13 — dane strukturalne stron (SEO).

## 11. Licencja

rdflib — BSD-3-Clause (użycie komercyjne bez ograniczeń). Dane RDF mają własne licencje (np. Wikidata
CC0, DBpedia CC BY-SA) — sprawdź przed publikacją połączonych zbiorów.
