---
name: rdfgraphisomorphism
description: "Sprawdza, czy pliki RDF opisują ten sam graf niezależnie od kolejności trójek, prefiksów i nazw węzłów pustych (nakładka Danaco na rdflib.compare.isomorphic, rdflib 7.6): kod 0 gdy wszystkie pary są izomorficzne, 1 gdy któraś się różni (pary na stderr), 2 przy złej opcji; formaty xml (domyślny), n3 (także Turtle), nt, trix, rdfa, -s dokłada stdin. Sięgaj po ten skill, gdy trzeba potwierdzić, że konwersja formatu RDF niczego nie zgubiła, porównać dwie wersje grafu, wpiąć taką kontrolę w skrypt lub CI albo wyjaśnić kod 1 dla identycznych plików Turtle. Listę różnic daje graph_diff w Pythonie, konwersje rdfpipe."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0206
  program: rdfgraphisomorphism
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6.0"
---

# rdfgraphisomorphism

`/danaco-nexus/danaco-programs/bin/rdfgraphisomorphism` to skrypt Danaco w Pythonie środowiska
`dzwiek/glos` (rdflib 7.6.0). Zastępuje polecenie z rdflib, które kończyło się `TypeError`, i
zachowuje jego wywołanie: `[--format=F] [-s] PLIK…`. Porównuje każdą parę plików.

## Kiedy rdfgraphisomorphism, a kiedy inny program

- Czy dwa pliki to ten sam graf (węzły puste, kolejność, prefiksy bez znaczenia): `rdfgraphisomorphism`.
- Co dokładnie się różni: `rdflib.compare.graph_diff` (przepis 3).
- Graf bez węzłów pustych: wystarczy `rdfpipe -o nt` obu plików, `LC_ALL=C sort` i `comm`.
- Konwersja formatów: `rdfpipe`.

## Formaty i kody wyjścia

| `--format` | Pliki |
|---|---|
| `xml` (domyślny) | RDF/XML; Turtle wczytany tak kończy się `SAXParseException` i kodem 1 |
| `n3` | N3 i Turtle |
| `nt` | N-Triples — najpewniejszy wspólny format |
| `trix`, `rdfa` | TriX, RDFa |

`--format=turtle` jest odrzucane (`invalid choice`, kod 2). JSON-LD i TriG najpierw zamień
`rdfpipe -o nt`. Kod 0: wszystkie pary izomorficzne; 1: różnica albo błąd wczytania; 2: zła opcja.
Kod 1 nie odróżnia „grafy różne” od „plik nieczytelny” — przy 1 przejrzyj stderr.

## Przepisy

### Te same grafy mimo innych nazw węzłów pustych i prefiksów

```bash przepis
printf '@prefix ex: <http://przyklad.pl/> .\nex:anna ex:wiek 34 ; ex:adres [ ex:miasto "Kraków" ] .\n' > a.ttl
printf '@prefix p: <http://przyklad.pl/> .\np:anna p:adres [ p:miasto "Kraków" ] ; p:wiek 34 .\n' > b.ttl
rdfgraphisomorphism --format=n3 a.ttl b.ttl && echo ten-sam-graf
printf '@prefix p: <http://przyklad.pl/> .\np:anna p:adres [ p:miasto "Krakow" ] ; p:wiek 34 .\n' > c.ttl
rdfgraphisomorphism --format=n3 a.ttl b.ttl c.ttl 2> roznice.txt || echo "kod=$?"
cat roznice.txt
# oczekiwane: ten-sam-graf
# oczekiwane: kod=1
# oczekiwane: a.ttl != c.ttl
```

### Kontrola konwersji Turtle → JSON-LD → N-Triples

```bash przepis
rdfpipe -o nt "$SKILL_DIR/assets/g.ttl" 2>/dev/null > a.nt
rdfpipe -o json-ld "$SKILL_DIR/assets/g.ttl" 2>/dev/null > g.jsonld
rdfpipe -i json-ld -o nt g.jsonld 2>/dev/null > b.nt
sort -r a.nt > a-odwrotnie.nt
rdfgraphisomorphism --format=nt a.nt b.nt a-odwrotnie.nt && echo konwersja-bez-straty
rdfgraphisomorphism "$SKILL_DIR/assets/g.ttl" a.nt > /dev/null 2>&1 || echo "domyslny-xml kod=$?"
# oczekiwane: konwersja-bez-straty
# oczekiwane: domyslny-xml kod=1
```

### Lista różnic, gdy kod jest 1

```bash przepis
printf '<urn:a> <urn:p> "34" .\n<urn:a> <urn:q> "Anna"@pl .\n' > stary.nt
printf '<urn:a> <urn:p> "34"^^<http://www.w3.org/2001/XMLSchema#integer> .\n<urn:a> <urn:q> "Anna"@pl .\n' > nowy.nt
rdfgraphisomorphism --format=nt stary.nt nowy.nt 2>/dev/null || /danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python -c "
import rdflib
from rdflib.compare import graph_diff, to_isomorphic
a, b = (to_isomorphic(rdflib.Graph().parse(f, format='nt')) for f in ('stary.nt', 'nowy.nt'))
_, tylko_a, tylko_b = graph_diff(a, b)
print('tylko w starym:', len(tylko_a), 'tylko w nowym:', len(tylko_b))
for t in tylko_b: print(t[2].datatype)"
# oczekiwane: tylko w starym: 1 tylko w nowym: 1
# oczekiwane: http://www.w3.org/2001/XMLSchema#integer
```

Najczęstsza „niewidoczna” różnica po konwersji to typ albo język literału (`"34"` a
`"34"^^xsd:integer`, `"Anna"` a `"Anna"@pl`), także `http` zamiast `https` w IRI.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1 dla identycznych plików Turtle | domyślny `--format=xml` | `--format=n3` albo konwersja do `nt` |
| `invalid choice: 'turtle'` | brak takiej nazwy formatu | `--format=n3` |
| kod 1 bez pary na stderr | błąd wczytania pliku (ślad wyjątku) | przeczytaj stderr, popraw format |
| porównanie trwa bardzo długo | wiele podobnych węzłów pustych w dużym grafie | porównuj podzbiory, ustaw `timeout` |
| sukces przyjęty bez sprawdzenia | wynik tylko w kodzie wyjścia | `if rdfgraphisomorphism …; then` |

Pomiar z 01.10.2026: dwa pliki po 200 000 trójek N-Triples — 13,4 s i 528 MB pamięci.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/g.ttl` | mały graf z węzłem pustym do prób konwersji i porównań |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfgraphisomorphism` · danaco-id-0206 · plik `SKILL.md`
