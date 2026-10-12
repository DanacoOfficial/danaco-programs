---
name: csv2rdf
description: "Zamienia tabelę CSV na trójki RDF w N-Triples (csv2rdf z rdflib 7.6): każdy wiersz staje się zasobem pod adresem bazowym -b z numerem od 0, każda kolumna właściwością pod adresem -p z nazwy nagłówka, -c dodaje typ rdf:type, -C deklaruje klasę, -d zmienia separator, -s pomija wiersze, -o zapisuje plik, wejście także ze stdin. Sięgaj po ten skill, gdy tabelę z arkusza trzeba wczytać do grafu wiedzy, połączyć z innymi danymi RDF albo przekazać dalej do rdfpipe i sparqlquery. Wartości są zawsze literałami tekstowymi; typowany JSON z CSV da csvw2json, zwykłą konwersję CSV mlr."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0118
  program: csv2rdf
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6.0"
---

# csv2rdf

Punkt wejścia `rdflib` 7.6.0 ze środowiska `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`
(rdflib jest tam zależnością). Działa podstawowa konwersja; część opcji z pomocy w tej wersji
kończy się wyjątkiem — tabela niżej mówi, które.

## Kiedy csv2rdf, a kiedy inny program

- CSV do N-Triples jako surowiec do grafu: `csv2rdf`.
- Konwersja między formatami RDF (Turtle, JSON-LD, RDF/XML): `rdfpipe`.
- Zapytania SPARQL na wyniku: `sparqlquery`.
- JSON z typami według opisu zbioru: `csvw2json`; zwykły CSV → JSON: `mlr --icsv --ojson cat`.

## Opcje

| Opcja | Stan w tej wersji |
|---|---|
| `-b BAZA` | działa: zasoby `BAZA0`, `BAZA1`… (numer wiersza danych od 0) |
| `-p BAZA` | działa: właściwość `BAZA<nagłówek kolumny>` |
| `-c KLASA` | działa: trójka `rdf:type`; podawaj pełny IRI |
| `-C` | działa: dopisuje `KLASA rdf:type rdfs:Class` |
| `-d ZNAK`, `-s N`, `-o PLIK` | działają (separator, pominięcie N wierszy przed nagłówkiem, plik wyniku) |
| `-i`, `--ident` | `TypeError: a bytes-like object is required` — zostaw numerację automatyczną |
| `-l`, `--label` | `TypeError: 'int' object is not iterable` — etykiety dopisz zapytaniem SPARQL |
| `--colN`, `--propN` | `GetoptError: option --col2 not recognized` |
| `-D 'int()'` | przyjęte, ale wartości nadal są napisami |

Komunikaty `Output to …`, `Converted 3 rows into 12 triples.` i `Took … seconds.` idą na stderr.

## Przepisy

### Tabela na trójki z klasą

```bash przepis
printf 'id,imie,miasto\n1,Anna,Łódź\n2,Jan,Kraków\n' > ludzie.csv
csv2rdf -b http://przyklad.pl/osoba/ -p http://przyklad.pl/wl/ -c http://przyklad.pl/Osoba -o ludzie.nt ludzie.csv 2> log.txt
grep -c . ludzie.nt
grep 'osoba/0>.*miasto' ludzie.nt
tail -2 log.txt | head -1
# oczekiwane: 8
# oczekiwane: <http://przyklad.pl/osoba/0> <http://przyklad.pl/wl/miasto> "Łódź" .
# oczekiwane: Converted 2 rows into 8 triples.
```

### Średnik, pominięty wiersz nagłówka raportu i stdin

```bash przepis
printf 'Raport sprzedaży 2026\nid;produkt\n1;Śruba\n' | csv2rdf -b http://p.pl/r/ -p http://p.pl/w/ -d ';' -s 1 2>/dev/null
# oczekiwane: <http://p.pl/r/0> <http://p.pl/w/produkt> "Śruba" .
```

### Typy liczbowe nadane po konwersji

```bash przepis
printf 'id,wiek\n1,31\n' | csv2rdf -b http://p.pl/o/ -p http://p.pl/w/ 2>/dev/null > o.nt
grep wiek o.nt
cat > typy.rq <<'Q'
PREFIX w: <http://p.pl/w/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
CONSTRUCT { ?s w:wiek ?n } WHERE { ?s w:wiek ?t BIND(xsd:integer(?t) AS ?n) }
Q
/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python -c "
import rdflib; g = rdflib.Graph().parse('o.nt'); print(g.query(open('typy.rq').read()).serialize(format='nt').decode())"
# oczekiwane: "31" .
# oczekiwane: "31"^^<http://www.w3.org/2001/XMLSchema#integer>
```

### Turtle zamiast N-Triples dla danych z wielowierszowymi komórkami

```bash przepis
printf 'id,uwagi\n1,"linia 1\nlinia 2"\n' > u.csv
bash "$SKILL_DIR/scripts/csv-do-turtle.sh" u.csv http://p.pl/o/ http://p.pl/w/ http://p.pl/Osoba | grep -E '^<http|ns1:id'
# oczekiwane: <http://p.pl/o/0> a <http://p.pl/Osoba>
# oczekiwane: ns1:id "1"
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `<Osoba>` zamiast pełnego adresu | klasa podana jako nazwa względna | `-c http://…/Osoba` |
| wszystkie wartości `"31"` jako napisy | csv2rdf nie typuje | `CONSTRUCT` z `xsd:integer`, albo CSVW (`csvw2json`) |
| `TypeError` przy `-i` lub `-l` | usterka tej wersji | numeracja automatyczna, etykiety przez SPARQL |
| właściwość `aB` z nagłówka `a b` | nagłówek zamieniany na camelCase | nagłówki bez spacji i polskich znaków przed konwersją |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zachowanie-i-bledy.md` | gdy nagłówki, puste lub wielowierszowe komórki, ustawienia domyślne albo błędy wejścia wymagają wyjaśnienia |
| `scripts/csv-do-turtle.sh` | gdy dane mogą mieć znaki nowego wiersza w komórkach i potrzebny jest poprawny Turtle |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csv2rdf` · danaco-id-0118 · plik `SKILL.md`
