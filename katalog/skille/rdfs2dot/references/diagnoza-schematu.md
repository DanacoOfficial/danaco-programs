---
skill: rdfs2dot
danaco-id: danaco-id-0208
program: rdfs2dot
plik: references/diagnoza-schematu.md
temat: "Co rdfs2dot rysuje, jak pokazuje literały i wiele dziedzin, jak znaleźć braki w schemacie i dlaczego diagram jest pusty lub niepełny"
---

# Diagnoza schematu dla rdfs2dot

## Kiedy czytać ten plik

Czytaj go, gdy diagram klas jest pusty lub nie zawiera oczekiwanych właściwości, gdy schemat jest
zapisany w OWL albo gdy trzeba sprawdzić kompletność deklaracji RDFS przed rysowaniem. Zapisy sprawdzono
na serwerze (rdflib 7.6.0) na schemacie z klasami, podklasą, trzema typami zakresów i właściwościami
bez dziedziny lub zakresu.

## Jak wygląda diagram

| Deklaracja | Wynik w DOT |
|---|---|
| `ex:Pracownik rdfs:subClassOf ex:Osoba` | czarna krawędź od klasy nadrzędnej do podrzędnej |
| właściwość z `rdfs:range` będącym klasą | niebieska krawędź z etykietą (`label="pracujeW"`) |
| zakres `xsd:integer` | wiersz w tabeli klasy: nazwa i `integer` |
| zakres `rdfs:Literal` | wiersz w tabeli klasy: nazwa i `literal` |
| właściwość z dwiema dziedzinami | wiersz w tabelach obu klas |
| właściwość bez `rdfs:range` | nie pojawia się |
| właściwość bez `rdfs:domain` | nie pojawia się |

Tytuł tabeli klasy to wartość `rdfs:label`, jeżeli klasa ją ma (etykieta `Człowiek` zastępuje nazwę
`Osoba`), a w przeciwnym razie lokalna nazwa IRI. Klasa użyta tylko w
`rdfs:subClassOf`, bez deklaracji `a rdfs:Class`, nadal trafia na diagram jako węzeł.

## Wyszukiwanie braków

`$PY -I "$SKILL_DIR/scripts/braki-w-schemacie.py" schemat.ttl` (gdzie `PY` to
`/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python`) wypisuje sekcje: deklaracje OWL bez
odpowiednika RDFS, właściwości bez `rdfs:domain`, właściwości bez `rdfs:range` i klasy użyte w schemacie bez
`a rdfs:Class`. Kod wyjścia to 1 przy jakimkolwiek braku i 0 bez braków. Przykład wyniku dla schematu z
jedną właściwością bez zakresu i jedną bez dziedziny:

```
właściwości bez rdfs:domain (1):
  ex:bezDziedziny
właściwości bez rdfs:range (1):
  ex:bezZakresu
```

Dla ontologii z `assets/g.ttl` skrypt zgłasza dwie klasy `owl:Class` i dwie właściwości OWL bez odpowiedników
RDFS oraz właściwość `imie` bez zakresu — to wyjaśnia, dlaczego diagram z `rdfs2dot` zawiera tylko
`Pracownik` i `Osoba`.

## Procedura przy pustym lub niepełnym diagramie

1. Uruchom `braki-w-schemacie.py`. Sekcje o OWL oznaczają, że `rdfs2dot` nie zna tych deklaracji.
2. Dla OWL dopisz deklaracje RDFS (przepis 3 w głównym pliku paczki) albo narysuj graf przez `rdf2dot`.
3. Dla właściwości bez dziedziny lub zakresu uzupełnij schemat; bez pary `domain` i `range` właściwość
   nie jest rysowana.
4. Narysuj ponownie: `rdfs2dot -o schemat.dot schemat.ttl 2>/dev/null` (komunikaty `Loading` idą na
   stderr i bez `-o` psują plik DOT), potem `dot -Tsvg`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfs2dot` · danaco-id-0208 · plik `references/diagnoza-schematu.md`
