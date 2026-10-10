---
skill: rdf2dot
danaco-id: danaco-id-0205
program: rdf2dot
plik: references/zawezanie-grafu.md
temat: "Zawężanie grafu przed rysunkiem: CONSTRUCT w sparqlquery, DESCRIBE, filtr po klasie, łączenie rdfpipe i rdf2dot"
---

# Zawężanie grafu przed rysunkiem

## Kiedy czytać ten plik

Czytaj go, gdy rysunek z `rdf2dot` jest nieczytelny, bo graf ma setki węzłów, gdy chcesz narysować tylko
fragment (jedną klasę, jednego pracownika, jeden obszar) albo gdy dane trzeba wcześniej przekonwertować.

## Zasada

Rysunek jest użyteczny dla grafów rzędu kilkudziesięciu węzłów. Dla większych zawęź graf do fragmentu
zapytaniem SPARQL `CONSTRUCT` lub `DESCRIBE` i dopiero ten fragment narysuj.

## CONSTRUCT: fragment grafu do pliku

```bash
sparqlquery -f turtle -q 'PREFIX ex: <http://przyklad.pl/>
CONSTRUCT { ?k ex:imie ?i ; ex:pracujeW ?f } WHERE { ?k ex:imie ?i . OPTIONAL { ?k ex:pracujeW ?f } }' g.ttl \
  > fragment.ttl
rdf2dot fragment.ttl 2>/dev/null | dot -Tsvg > fragment.svg
```

Pułapka: prefiksy z zapytania nie przechodzą do wyniku. W Turtle pojawi się `ns1:jan ns1:imie "Jan"`. Graf
jest poprawny, ale nieczytelny; popraw go: `rdfpipe -i turtle -o turtle --ns=ex=http://przyklad.pl/
fragment.ttl`.

## DESCRIBE: wszystko o jednym zasobie

```bash
sparqlquery -f turtle -q 'DESCRIBE <http://przyklad.pl/anna>' g.ttl > anna.ttl
rdf2dot anna.ttl 2>/dev/null | dot -Tpng -o anna.png
```

## Fragment po klasie

Rysunek tylko osób (bez schematu):

```sparql
PREFIX ex: <http://przyklad.pl/>
CONSTRUCT { ?s ?p ?o } WHERE { ?s a ex:Osoba ; ?p ?o }
```

Zapytanie przekaż przez `-qf zapytanie.rq`, gdy jest długie.

## Konwersja przed rysunkiem

Gdy dane są w formacie, którego `rdf2dot` nie zgaduje (nietypowe rozszerzenie), nie ma potrzeby konwersji:
wystarczy `-f FORMAT`. Konwersja jest potrzebna, gdy chcesz połączyć kilka plików albo sprawdzić poprawność:

```bash
cat a.nt b.nt | LC_ALL=C sort -u > suma.nt
rdf2dot -f nt suma.nt 2>/dev/null | dot -Tsvg > suma.svg
```

## Schemat

Diagram samego schematu klas i właściwości robi `rdfs2dot`. Dla dużych ontologii zawęź graf do podklas jednej
klasy zapytaniem `CONSTRUCT` z `rdfs:subClassOf+`, zanim go narysujesz.

## Ile węzłów jest czytelne

| Liczba trójek | Zalecenie |
|---|---|
| do około 30 | rysuj cały graf |
| kilkadziesiąt do stu | rysuj, ale sprawdź czytelność; w razie potrzeby zawęź |
| więcej | zawęź do fragmentu zapytaniem przed rysunkiem |

Liczby są orientacyjne i zależą od długości etykiet. Czytelność oceniasz na gotowym rysunku: gdy etykiety
krawędzi zlewają się ze sobą, zawęź graf jeszcze raz albo narysuj kilka mniejszych fragmentów w osobnych
plikach.

## Kolejność pracy

1. Policz trójki: `rdfpipe -o nt plik 2>/dev/null | wc -l`.
2. Jeśli trójek jest więcej niż kilkadziesiąt, zawęź graf zapytaniem.
3. Narysuj fragment: `rdf2dot ... | dot -Tsvg`.
4. Obejrzyj rysunek i w razie potrzeby zawęź jeszcze raz.
5. Do dokumentacji dołącz zapytanie, które wybrało fragment, żeby rysunek dało się odtworzyć.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdf2dot` · danaco-id-0205 · plik `references/zawezanie-grafu.md`
