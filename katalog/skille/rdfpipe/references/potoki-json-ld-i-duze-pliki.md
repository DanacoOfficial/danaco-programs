---
skill: rdfpipe
danaco-id: danaco-id-0207
program: rdfpipe
plik: references/potoki-json-ld-i-duze-pliki.md
temat: "N-Triples w potokach uniksowych, JSON-LD z kontekstem i dane strukturalne stron, grafy nazwane, duże pliki, profil pliku"
---

# Potoki, JSON-LD, grafy nazwane i duże pliki

## Kiedy czytać ten plik

Czytaj go, gdy po konwersji trzeba analizować graf zwykłymi narzędziami tekstowymi, gdy pracujesz z JSON-LD
(dane strukturalne stron, schema.org), gdy plik zawiera grafy nazwane (TriG, N-Quads), gdy plik jest duży
albo gdy przygotowujesz zbiór RDF do publikacji.

## N-Triples w potokach

N-Triples (jedna trójka w wierszu) pozwala analizować graf `sort`, `cut`, `grep` i `comm`:

```bash
rdfpipe -o nt g.ttl 2>/dev/null | LC_ALL=C sort > a.nt
cut -d' ' -f2 a.nt | sort | uniq -c | sort -rn | head
LC_ALL=C comm -3 a.nt b.nt
grep -F '<http://przyklad.pl/imie>' a.nt | wc -l
cat a.nt c.nt | LC_ALL=C sort -u > suma.nt
```

Pułapki:

- `sort` i `comm` w polskiej lokalizacji (`pl_PL.UTF-8`) porządkują inaczej niż bajtowo. Bez `LC_ALL=C` `comm`
  zgłasza „file 1 is not in sorted order”.
- Przy węzłach pustych `comm` widzi różnice tam, gdzie ich nie ma (inne etykiety `_:b0`). Wtedy porównuj
  grafy programem `rdfgraphisomorphism` albo funkcją `graph_diff` z Pythona.

## JSON-LD i dane strukturalne stron

```bash
rdfpipe -i json-ld -o turtle produkt.jsonld
```

Polecenie pokazuje, co faktycznie mówi znacznik na stronie. Uwaga na `http://schema.org/` i
`https://schema.org/` w kontekście JSON-LD: od tego zależą IRI w grafie i dopasowanie zapytań SPARQL.
Wyciąganie JSON-LD ze stron realizuje program `extruct`.

`rdfpipe -o json-ld` daje pełne IRI w kluczach. Dla aplikacji lepszy bywa zapis z kontekstem (`@context`),
który skraca nazwy. Generuje się go w Pythonie przez `Graph.serialize(format="json-ld", context=ctx)`.
Kontekst nie zmienia grafu: `rdfgraphisomorphism` potwierdzi, że to ten sam graf (po zamianie obu stron na `nt`).

## Grafy nazwane

Format TriG i N-Quads trzyma w jednym pliku kilka grafów, na przykład stan danych na różne lata:

```turtle
@prefix ex: <http://przyklad.pl/> .
ex:g2025 { ex:anna ex:stanowisko "analityk" . }
ex:g2026 { ex:anna ex:stanowisko "kierownik" . ex:jan ex:stanowisko "analityk" . }
```

`rdfpipe -o nquads zb.trig` zwraca trzy czwórki: trójkę i nazwę grafu na końcu wiersza. Zapytanie SPARQL z
`GRAPH ?g { ... }` na pliku TriG przez `sparqlquery` zwraca pusty wynik, bo ten program łączy wszystko w jeden
graf. Grafy nazwane odpytuj w Pythonie przez `rdflib.Dataset`.

## Duże pliki

Pomiar (200 000 trójek N-Triples, jeden rdzeń):

| Operacja | Czas | Pamięć |
|---|---|---|
| `rdfpipe` N-Triples na Turtle | 6,1 s | 329 MB |
| `sparqlquery` COUNT i AVG | 4,3 s | 282 MB |
| `rdfgraphisomorphism` dwóch takich plików | 13,4 s | 528 MB |

Wniosek: do kilku milionów trójek `rdflib` jest w porządku (około 2 do 3 KB pamięci na trójkę). Dla większych
plików dziel je (`split -l 1000000 duzy.nt czesc_`), filtruj `grep` po predykacie albo przenieś dane do bazy.
Parsowanie N-Triples jest najszybsze, a RDF/XML i JSON-LD wolniejsze.

## Profil pliku przed publikacją

Przed oddaniem zbioru RDF zapisz: liczbę trójek (`rdfpipe -o nt plik | wc -l`), listę klas z liczebnością,
liczbę literałów bez typu i języka oraz wynik reguł jakości. Literały bez typu i języka (zwykłe napisy) mogą
być pomyłką, na przykład liczby zapisane jako napisy, które psują filtry porównujące liczby.

## Licencje danych

Biblioteka `rdflib` ma licencję BSD-3-Clause. Dane RDF mają własne licencje (Wikidata CC0, DBpedia CC BY-SA);
sprawdź je przed publikacją połączonych zbiorów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfpipe` · danaco-id-0207 · plik `references/potoki-json-ld-i-duze-pliki.md`
