---
skill: csv2rdf
danaco-id: danaco-id-0118
program: csv2rdf
plik: references/behavior-and-errors.md
temat: "Reguły nazw właściwości, wartości puste i wielowierszowe, ustawienia domyślne, definicje klasy, błędy wejścia i droga do Turtle"
---

# Zachowanie csv2rdf i typowe błędy

## Kiedy czytać ten plik

Czytaj go, gdy wynik `csv2rdf` ma być wczytany do grafu, gdy nazwy właściwości powstające z nagłówków
zaskakują, gdy w danych są puste komórki, cudzysłowy albo znaki nowego wiersza albo gdy polecenie kończy
się wyjątkiem. Zapisy sprawdzono na serwerze (rdflib 7.6.0).

## Nazwy właściwości z nagłówków

Nazwa właściwości to adres z `-p` i nagłówek zapisany w camelCase (pierwsze słowo małymi literami, kolejne
wielką literą, spacje i znaki interpunkcyjne usunięte); sprawdzone przykłady:

| Nagłówek | Właściwość |
|---|---|
| `imię` | `imię` (polska litera zostaje w adresie) |
| `adres e-mail` | `adresEMail` |
| `Kwota (zł)` | `kwotaZł` |

Przed konwersją zamień nagłówki na ASCII bez spacji, jeżeli adresy mają być przenośne.

## Wartości

| Dane w CSV | Wynik |
|---|---|
| pusta komórka | brak trójki dla tej kolumny |
| wiersz krótszy niż nagłówek | trójki tylko dla istniejących komórek (bez błędu) |
| cudzysłów w wartości (`"Jan ""Kot"""`) | literał `"Jan \"Kot\""` |
| przecinek dziesiętny (`"12,5"`) | literał tekstowy `"12,5"`, bez zmiany |
| znak nowego wiersza w komórce | literał w potrójnych cudzysłowach `"""…"""` |
| wszystkie wartości | literały tekstowe, także liczby |

Literał w potrójnych cudzysłowach nie jest poprawnym N-Triples: parser N-Triples (rdflib) kończy się
błędem `ParserError: Invalid line`, a ten sam plik wczytany jako Turtle ma wszystkie trójki. Gdy dane mogą
zawierać znaki nowego wiersza, traktuj wynik jako Turtle albo użyj `scripts/csv-do-turtle.sh`.

## Ustawienia domyślne i opcje

- Bez `-b` zasoby mają adres `http://example.org/instances/` + numer wiersza od 0, bez `-p` właściwości
  mają adres `http://example.org/props/` + nazwa. Produkcyjnie zawsze podawaj oba adresy.
- `-c KLASA` dodaje `rdf:type`; `-C` dodatkowo dopisuje definicje: `KLASA rdf:type rdfs:Class` oraz dla
  każdej kolumny `rdf:type rdf:Property`, `rdfs:label` (nazwa nagłówka), `rdfs:domain` (klasa) i
  `rdfs:range rdfs:Literal`.
- Komunikaty `Output to`, `Converted N rows into M triples.` i `Took … seconds.` trafiają na stderr.

## Błędy wejścia

| Sytuacja | Zachowanie |
|---|---|
| brak pliku CSV | `FileNotFoundError: … 'nie-ma.csv'` |
| plik pusty | `StopIteration` (brak nagłówka) |
| sam nagłówek | `Converted 0 rows into 0 triples.`, wynik pusty |
| wiersz dłuższy niż nagłówek | `KeyError: 3` (numer nadmiarowej kolumny) |
| `-i`, `-l`, `--colN` | błędy opisane w głównym pliku paczki |

## Turtle zamiast N-Triples

`bash "$SKILL_DIR/scripts/csv-do-turtle.sh" plik.csv http://p.pl/o/ http://p.pl/w/ [http://p.pl/Osoba]`
uruchamia `csv2rdf`, wczytuje wynik parserem Turtle i wypisuje poprawny Turtle z przedrostkiem
właściwości; stderr z konwersji jest odrzucany, a kod wyjścia niezerowy oznacza błąd konwersji (np. brak pliku) albo parsera.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csv2rdf` · danaco-id-0118 · plik `references/behavior-and-errors.md`
