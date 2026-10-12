---
name: rdfs2dot
description: "Rysuje schemat RDFS jako diagram klas w DOT dla Graphviza (rdfs2dot z rdflib 7.6): klasy rdfs:Class i hierarchia rdfs:subClassOf jako węzły i krawędzie, właściwości rdf:Property z dziedziną i zakresem jako niebieskie krawędzie między klasami albo pola w tabeli klasy, gdy zakres to literał lub typ xsd. Sięgaj po ten skill, gdy trzeba narysować diagram klas słownika lub ontologii, sprawdzić hierarchię klas na obrazku albo zrozumieć, dlaczego diagram schematu wyszedł pusty (deklaracje OWL bez rdfs). Cały graf z instancjami rysuje rdf2dot, diagram pisany ręcznie d2 albo mmdc."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0208
  program: rdfs2dot
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6.0"
---

# rdfs2dot

Punkt wejścia `rdflib` 7.6.0 ze środowiska `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`
(rdflib jest tam zależnością). Wypisuje DOT; obraz robi `dot` z Graphviza. Opcje jak w `rdf2dot`:
`-f FORMAT`, `-o PLIK`, `-h` (`--help` kończy się `GetoptError`); stdin czytany jako Turtle.

## Co program rozpoznaje (sprawdzone w źródle i na danych)

| Deklaracja w grafie | Na diagramie |
|---|---|
| `X a rdfs:Class` | węzeł klasy |
| `X rdfs:subClassOf Y` | węzły X i Y, czarna krawędź Y → X |
| `p a rdf:Property` z `rdfs:domain` **i** `rdfs:range` będącym klasą | niebieska krawędź z etykietą `p` |
| `p a rdf:Property` z zakresem `rdfs:Literal` albo typem `xsd:*` | wiersz `p | typ` w tabeli klasy dziedziny |
| `owl:Class`, `owl:ObjectProperty`, `owl:DatatypeProperty` | **nic** — program zna tylko słownik RDFS |
| instancje, literały danych | nic (od tego `rdf2dot`) |

Ontologia zapisana wyłącznie w OWL daje pusty `digraph { }` albo same klasy połączone `subClassOf`.
Dopisz deklaracje RDFS (przepis 3) albo wybierz `rdf2dot` na fragmencie schematu.

## Kiedy rdfs2dot, a kiedy inny program

- Diagram klas i właściwości słownika RDFS: `rdfs2dot` + `dot`.
- Cały graf z instancjami albo schemat OWL bez deklaracji RDFS: `rdf2dot`.
- Diagram pisany ręcznie, z kontrolą układu: `d2`, `mmdc`.
- Sprawdzenie kompletności schematu (właściwości bez zakresu): zapytanie SPARQL.

## Przepisy

### Schemat RDFS: klasy, krawędź właściwości, pole literału

```bash przepis
cat > schemat.ttl <<'TTL'
@prefix ex: <http://przyklad.pl/> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> . @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
ex:Firma a rdfs:Class . ex:Osoba a rdfs:Class . ex:Pracownik rdfs:subClassOf ex:Osoba .
ex:pracujeW a rdf:Property ; rdfs:domain ex:Pracownik ; rdfs:range ex:Firma .
ex:nip a rdf:Property ; rdfs:domain ex:Firma ; rdfs:range xsd:string .
TTL
rdfs2dot -o schemat.dot schemat.ttl 2>/dev/null
grep -o 'label="pracujeW"' schemat.dot
grep -o '<td align=.left.>nip</td><td>string</td>' schemat.dot
dot -Tsvg schemat.dot -o schemat.svg && grep -c '<g id="node' schemat.svg
# oczekiwane: label="pracujeW"
# oczekiwane: nip</td><td>string
# oczekiwane: 3
```

### Ontologia OWL: tylko podklasy

```bash przepis
rdfs2dot "$SKILL_DIR/assets/g.ttl" 2>/dev/null | grep -o '<B>[A-Za-z]*</B>' | sort | paste -sd' '
rdfs2dot "$SKILL_DIR/assets/g.ttl" 2>/dev/null | grep -c -- '->'
rdfs2dot "$SKILL_DIR/assets/g.ttl" 2>/dev/null | grep -c anna || true
# oczekiwane: <B>Osoba</B> <B>Pracownik</B>
# oczekiwane: 1
# oczekiwane: 0
```

`assets/g.ttl` deklaruje `owl:Class` i `owl:ObjectProperty`: na diagramie zostaje tylko
`Pracownik` → `Osoba` z `rdfs:subClassOf`; `pracujeW` i klasa `Firma` znikają.

### Dopisanie deklaracji RDFS do schematu OWL

```bash przepis
/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python - "$SKILL_DIR/assets/g.ttl" > rdfs.ttl <<'PY'
import sys, rdflib
from rdflib.namespace import OWL, RDF, RDFS
g = rdflib.Graph().parse(sys.argv[1])
for k in list(g.subjects(RDF.type, OWL.Class)): g.add((k, RDF.type, RDFS.Class))
for t in (OWL.ObjectProperty, OWL.DatatypeProperty):
    for p in list(g.subjects(RDF.type, t)): g.add((p, RDF.type, RDF.Property))
print(g.serialize(format="turtle"))
PY
rdfs2dot rdfs.ttl 2>/dev/null | grep -o 'label="pracujeW"'
# oczekiwane: label="pracujeW"
```

Właściwość `imie` nadal nie ma krawędzi ani pola, bo nie ma `rdfs:range`.

### Lista braków w schemacie

```bash przepis
PY=/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python
$PY -I "$SKILL_DIR/scripts/braki-w-schemacie.py" "$SKILL_DIR/assets/g.ttl" || echo "kod=$?"
# oczekiwane: owl:Class bez rdfs:Class (2)
# oczekiwane: właściwości bez rdfs:range (1)
# oczekiwane: kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pusty `digraph { }` | klasy tylko jako `owl:Class` | dopisz `rdfs:Class` (przepis 3) albo `rdf2dot` |
| brak krawędzi właściwości | brak `rdf:Property`, `rdfs:domain` albo `rdfs:range` | uzupełnij deklaracje |
| `syntax error in line 1 near 'Loading'` | stderr w pliku DOT | `-o plik.dot` albo `2>/dev/null` |
| brak instancji | program rysuje tylko schemat | `rdf2dot` |
| `GetoptError` | `--help` | `-h` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/g.ttl` | mała ontologia OWL z instancjami — pokazuje, co rdfs2dot pomija |
| `references/diagnoza-schematu.md` | gdy diagram jest pusty lub niepełny albo przed rysowaniem trzeba sprawdzić kompletność deklaracji RDFS |
| `scripts/braki-w-schemacie.py` | gdy trzeba wypisać deklaracje OWL bez RDFS oraz właściwości bez domeny lub zakresu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfs2dot` · danaco-id-0208 · plik `SKILL.md`
