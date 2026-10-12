---
name: rdf2dot
description: "Rysuje cały graf RDF (Turtle, N-Triples, RDF/XML, JSON-LD) jako diagram DOT dla Graphviza (rdf2dot z rdflib 7.6): zasoby i węzły puste to węzły z tabelą literałów, właściwości wskazujące zasoby to krawędzie z etykietą, rdfs:label staje się tytułem węzła; czyta pliki albo stdin, -f podaje format, -o zapisuje plik DOT. Sięgaj po ten skill, gdy trzeba pokazać graf wiedzy albo dane strukturalne strony jako obrazek SVG lub PNG, zawęzić duży graf do czytelnego fragmentu albo naprawić plik DOT zepsuty komunikatami Loading. Sam schemat klas rysuje rdfs2dot, konwersje formatów RDF robi rdfpipe."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0205
  program: rdf2dot
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6.0"
---

# rdf2dot

Punkt wejścia `rdflib` 7.6.0 ze środowiska `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`
(rdflib jest tam zależnością). Wypisuje DOT; obraz robi `dot` z Graphviza.

## Kiedy rdf2dot, a kiedy inny program

| Zadanie | Program |
|---|---|
| obraz danych RDF z instancjami i literałami | `rdf2dot` + `dot` |
| obraz samego schematu (klasy, podklasy, właściwości) | `rdfs2dot` |
| konwersja formatów, liczba trójek | `rdfpipe` |
| wycięcie fragmentu grafu | zapytanie `CONSTRUCT` (`sparqlquery` albo rdflib w Pythonie) |
| diagram pisany ręcznie | `d2`, `mmdc` |

## Jak wygląda diagram

- Każdy zasób i węzeł pusty to węzeł-tabela: tytuł z `rdfs:label` (albo lokalna nazwa IRI), pod nim
  pełny IRI, niżej wiersze `właściwość | literał` (`ex:wiek | "34"^^xsd:integer`).
- Trójka z obiektem-zasobem to krawędź z etykietą właściwości (`ex:pracujeW`, `rdf:type`).
- `rdfs:label` nie jest rysowane jako krawędź. Graf 22 trójek z `assets/g.ttl` daje 13 krawędzi.

## Opcje i strumienie

| Opcja | Działanie |
|---|---|
| `-f FORMAT` | `turtle`, `nt`, `xml`, `json-ld`, `n3`, `trig`…; bez niej format z rozszerzenia pierwszego pliku, a stdin jako Turtle |
| `-o PLIK` | zapis DOT do pliku (UTF-8) — bezpieczniejsze niż przekierowanie |
| `-h` | pomoc (`--help` kończy się `GetoptError`) |

Kilka plików jest łączonych w jeden graf. Komunikaty `Loading … as turtle… done.` idą na stderr:
`rdf2dot g.ttl > g.dot 2>&1` daje plik, na którym `dot` zgłasza `syntax error in line 1 near 'Loading'`.

## Przepisy

### Graf z Turtle do SVG

```bash przepis
rdf2dot -o g.dot "$SKILL_DIR/assets/g.ttl" 2> log.txt
dot -Tsvg -Nfontname="Noto Sans" -Efontname="Noto Sans" g.dot -o g.svg
grep -c -- '->' g.dot
grep -o 'Danaco' g.svg | head -1
grep -o 'done.*' log.txt | head -1
# oczekiwane: 13
# oczekiwane: Danaco
# oczekiwane: (22 triples
```

`-Nfontname` i `-Efontname` usuwają z SVG domyślny krój Times w etykietach krawędzi.

### JSON-LD z potoku i N-Triples o nietypowym rozszerzeniu

```bash przepis
printf '{"@id":"urn:a","urn:b":{"@id":"urn:c"},"urn:d":"tekst"}' | rdf2dot -f json-ld 2>/dev/null | grep -c -- '->'
rdfpipe -o nt "$SKILL_DIR/assets/g.ttl" 2>/dev/null > g.dane
rdf2dot -f nt g.dane 2>/dev/null | head -1
# oczekiwane: 1
# oczekiwane: digraph {
```

Bez `-f json-ld` stdin jest czytany jako Turtle i kończy się błędem parsera.

### Fragment grafu zamiast całości

```bash przepis
/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python - "$SKILL_DIR/assets/g.ttl" > fragment.ttl <<'PY'
import sys, rdflib
g = rdflib.Graph().parse(sys.argv[1])
q = "PREFIX ex: <http://przyklad.pl/> CONSTRUCT { ?o ex:imie ?i ; ex:pracujeW ?f } WHERE { ?o ex:imie ?i OPTIONAL { ?o ex:pracujeW ?f } }"
print(g.query(q).serialize(format="turtle").decode())
PY
rdf2dot fragment.ttl 2>/dev/null | grep -c -- '->'
# oczekiwane: 1
```

Duży graf (setki węzłów) jest nieczytelny i `dot` liczy go minutami — rysuj fragment wybrany
`CONSTRUCT`-em i zapisz zapytanie razem z obrazem.

### Otoczenie zasobu jako obraz

```bash przepis
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
$PY -I "$SKILL_DIR/scripts/fragment-grafu.py" "$SKILL_DIR/assets/g.ttl" http://przyklad.pl/anna 1 > f1.ttl 2> log.txt
cat log.txt
bash "$SKILL_DIR/scripts/rdf-do-obrazu.sh" f1.ttl f1.svg turtle LR
# oczekiwane: # trójek: 4 z 22
# oczekiwane: zapisano f1.svg (krawędzi: 2)
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `syntax error in line 1 near 'Loading'` | stderr w pliku DOT | `-o plik.dot` albo `2>/dev/null` |
| błąd parsera na danych z potoku | stdin czytany jako Turtle | `-f json-ld`, `-f xml` |
| `Could not guess RDF format` | nietypowe rozszerzenie | `-f FORMAT` |
| `GetoptError` | `--help` | `-h` |
| krój Times w SVG | Graphviz bez kroju dla krawędzi | `dot -Nfontname=… -Efontname=…` |
| pomoc mówi o „RDFS schema” | błąd w tekście pomocy rdflib | rysowany jest cały graf |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/g.ttl` | mały graf do prób (22 trójki: klasy, dwie osoby, firma z adresem w węźle pustym) |
| `references/czytelnosc-i-fragmenty.md` | gdy graf ma więcej niż kilkadziesiąt zasobów: struktura DOT, pomiary czasu i rozmiaru, wycinanie fragmentu, potok do obrazu |
| `scripts/fragment-grafu.py` | gdy trzeba narysować tylko otoczenie jednego zasobu do zadanej głębokości |
| `scripts/rdf-do-obrazu.sh` | gdy potrzebny jest powtarzalny potok od pliku RDF do SVG lub PNG z krojem i kierunkiem układu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdf2dot` · danaco-id-0205 · plik `SKILL.md`
