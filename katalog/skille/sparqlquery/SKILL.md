---
name: sparqlquery
description: "sparqlquery (rdflib 7.6): zapytania SPARQL (SELECT, ASK, CONSTRUCT, DESCRIBE) do lokalnych plików RDF, standardowego wejścia albo zdalnych punktów końcowych SPARQL; wynik JSON, CSV, TSV, XML lub Turtle. OBOWIĄZKOWO użyj, gdy trzeba zadać zapytanie SPARQL do pliku Turtle, N-Triples, RDF/XML lub JSON-LD, wyciągnąć z grafu RDF tabelę CSV, sprawdzić regułę jakości danych zapytaniem albo odpytać zdalny punkt końcowy SPARQL. Do samej konwersji formatów służy rdfpipe, do zwykłego JSON bez RDF jq, a do dużych baz trójek (dziesiątki milionów) nie rdflib w pamięci. Zawsze podawaj format wyniku opcją f."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program sparqlquery (rdflib): BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0216
  program: sparqlquery
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6"
---

# sparqlquery

Skill opisuje polecenie `sparqlquery` z biblioteki rdflib 7.6, dostępne na serwerze danaco-nexus. Program wykonuje
zapytania SPARQL do grafów RDF zapisanych w plikach albo udostępnianych przez zdalne punkty końcowe.

## Do czego służy

RDF zapisuje wiedzę jako trójki: podmiot, orzeczenie, obiekt (na przykład `ex:anna ex:pracujeW ex:danaco`). SPARQL
to język zapytań do takich grafów. `sparqlquery` wczytuje dane z jednego lub kilku plików (Turtle, N-Triples,
RDF/XML, JSON-LD i inne), ze standardowego wejścia albo łączy się ze zdalnym punktem końcowym, wykonuje zapytanie i
zapisuje wynik w wybranym formacie.

Najważniejsze cechy:

- obsługuje SELECT, ASK, CONSTRUCT i DESCRIBE,
- formaty wyniku: JSON, CSV, TSV, XML, Turtle i inne serializacje grafów,
- zapytanie podaje się w wierszu poleceń (`-q`) albo z pliku (`-qf`),
- prefiksy z wczytanego pliku Turtle działają w zapytaniu,
- działa na CPU, a graf trzyma w pamięci (około 2 do 3 KB na trójkę),
- nic nie zapisuje poza wynikiem na standardowym wyjściu.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| zapytanie SPARQL do pliku Turtle | `sparqlquery` | podaj format wyniku opcją `-f` |
| zapytanie do zdalnego punktu końcowego | `sparqlquery` lub `curl` | `curl`, gdy usługa wymaga własnego User-Agent |
| wyciągnięcie tabeli CSV z grafu RDF | `sparqlquery -f csv` | |
| reguła jakości danych jako zapytanie | `sparqlquery` | pusty wynik oznacza brak naruszeń |
| zamiana formatu RDF | `rdfpipe` | nie zapytanie |
| sprawdzenie, że dwa pliki to ten sam graf | `rdfgraphisomorphism` | kod 0 oznacza zgodność |
| diagram całego grafu | `rdf2dot` | z `dot` |
| diagram schematu RDFS lub OWL | `rdfs2dot` | tylko klasy i właściwości |
| zwykły JSON bez RDF | `jq` | |
| CSV na RDF | `csv2rdf` | |
| analiza dużych tabel | `duckdb`, `qsv` | szybsze |
| baza z dziesiątkami milionów trójek | silnik grafowy | rdflib trzyma graf w pamięci |

Zasada rozstrzygania: jeśli pytanie dotyczy zawartości grafu RDF, użyj `sparqlquery`. Jeśli chodzi o format pliku,
użyj `rdfpipe`.

### Czego sparqlquery nie robi

- Nie waliduje kształtów SHACL; reguły jakości zapisuje się jako zapytania.
- Nie wnioskuje według OWL; proste reguły zapisuje się jako `CONSTRUCT`.
- Nie obsługuje grafów nazwanych z plików TriG zapytaniem `GRAPH`; do tego służy `Dataset` w Pythonie.
- Nie przechowuje danych między wywołaniami; każde wywołanie wczytuje plik od nowa.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `sparqlquery` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/sparqlquery` |
| Środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko` (rdflib 7.6 jako zależność) |
| Pozostałe polecenia rdflib | `rdfpipe`, `rdf2dot`, `rdfs2dot`, `rdfgraphisomorphism` |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | zapytanie ASK na jednej trójce ze standardowego wejścia |

Polecenie pochodzi z zależności środowiska głosu: działa, ale może zniknąć albo zmienić wersję przy przebudowie
tego środowiska. Do własnych skryptów używaj `python-web`. `/danaco-nexus/danaco-programs` jest szafką tylko do odczytu; wyniki
zapisuj w katalogu projektu lub w `$TMPDIR`.

## Zasady uruchamiania

1. **Format wyniku jawnie.** Podawaj `-f` (`csv`, `json`, `turtle`), bo domyślne formaty zależą od rodzaju zapytania.
2. **Prefiksy.** Przy wielu plikach i zdalnych punktach deklaruj `PREFIX` w zapytaniu.
3. **Typy literałów.** Do porównań liczbowych używaj `xsd:integer` albo rzutowania w zapytaniu.
4. **Stderr osobno.** Komunikaty wczytywania nie mogą trafić do pliku wynikowego.
5. **Zawsze `LIMIT` dla zdalnych punktów.** Duże zapytania bez limitu trwają długo.
6. **Zapytania w plikach `.rq`.** Powtarzalne zapytania trzymaj w plikach i wołaj `-qf`.
7. **Małe i średnie grafy.** Dla większych dziel plik albo filtruj przed zapytaniem.

## Wywołania i opcje

```
sparqlquery PLIK [PLIK...] -q 'ZAPYTANIE' [-f FORMAT]
sparqlquery PLIK -qf zapytanie.rq -f csv
sparqlquery - -q 'ZAPYTANIE'
```

| Element | Znaczenie |
|---|---|
| `-q` | zapytanie w wierszu poleceń |
| `-qf` | zapytanie z pliku |
| `-f` | format wyniku: `json`, `csv`, `tsv`, `xml`, `turtle`, `nt` |
| `-` | dane ze standardowego wejścia |

Domyślne formaty: SELECT dla JSON, ASK dla XML, CONSTRUCT i DESCRIBE dla Turtle. Opcji spoza tej tabeli nie
dopisuj z pamięci. Pełny opis składni i formatów: `references/skladnia-i-formaty.md`.

## Przepisy

Przepisy uruchamiane korzystają z pliku `assets/g.ttl` (22 trójki: klasy `Osoba` i `Pracownik`, osoby `anna` i
`jan`, firma `danaco`) albo tworzą dane same. Wyniki nie wymagają sieci.

### Przepis 1: zapytanie ASK na jednej trójce

```bash przepis
printf '<urn:a> <urn:b> <urn:c> .\n' | sparqlquery - -q 'ASK {?s ?p ?o}' 2>/dev/null | grep -o 'true' | sort -u
# oczekiwane: true
```

### Przepis 2: SELECT do CSV z filtrem

```bash przepis
sparqlquery -f csv -q 'PREFIX ex: <http://przyklad.pl/>
SELECT ?kto ?imie ?wiek WHERE { ?kto ex:imie ?imie ; ex:wiek ?wiek FILTER(?wiek > 40) } ORDER BY ?imie' "$SKILL_DIR/assets/g.ttl" 2>/dev/null
# oczekiwane: kto,imie,wiek
# oczekiwane: http://przyklad.pl/jan,Jan,51
```

### Przepis 3: SELECT z wynikiem JSON

```bash przepis
sparqlquery -f json -q 'PREFIX ex: <http://przyklad.pl/>
SELECT ?kto WHERE { ?kto ex:wiek ?w FILTER(?w > 40) }' "$SKILL_DIR/assets/g.ttl" 2>/dev/null | jq -r '.results.bindings | length'
# oczekiwane: 1
```

### Przepis 4: liczba trójek w grafie

```bash przepis
sparqlquery -f csv -q 'SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }' "$SKILL_DIR/assets/g.ttl" 2>/dev/null
# oczekiwane: 22
```

### Przepis 5: prefiks z wczytanego pliku

Zapytanie używa prefiksu `ex:` zadeklarowanego w pliku Turtle.

```bash przepis
sparqlquery -f csv -q 'SELECT ?kto WHERE { ?kto ex:pracujeW ex:danaco }' "$SKILL_DIR/assets/g.ttl" 2>/dev/null
# oczekiwane: http://przyklad.pl/anna
```

### Przepis 6: ASK z wynikiem JSON

```bash przepis
sparqlquery -f json -q 'ASK { ?s a <http://przyklad.pl/Pracownik> }' "$SKILL_DIR/assets/g.ttl" 2>/dev/null
# oczekiwane: "boolean": true
```

### Przepis 7: CONSTRUCT buduje nowy graf

```bash przepis
sparqlquery -f turtle -q 'PREFIX ex: <http://przyklad.pl/>
CONSTRUCT { ?k ex:nazwa ?i } WHERE { ?k ex:imie ?i }' "$SKILL_DIR/assets/g.ttl" 2>/dev/null | grep -o '"Jan"' | sort -u
# oczekiwane: "Jan"
```

### Przepis 8: agregat średniej

```bash przepis
sparqlquery -f csv -q 'PREFIX ex: <http://przyklad.pl/>
SELECT (AVG(?w) AS ?srednia) WHERE { ?s ex:wiek ?w }' "$SKILL_DIR/assets/g.ttl" 2>/dev/null
# oczekiwane: 42.5
```

### Przepis 9: reguła jakości jako zapytanie

Każdy `Pracownik` musi mieć imię. Wynik z samym nagłówkiem (jeden wiersz) oznacza brak naruszeń.

```bash przepis
sparqlquery -f csv -q 'PREFIX ex: <http://przyklad.pl/>
SELECT ?s WHERE { ?s a ex:Pracownik FILTER NOT EXISTS { ?s ex:imie ?i } }' "$SKILL_DIR/assets/g.ttl" 2>/dev/null | wc -l
# oczekiwane: 1
```

### Przepis 10: zapytanie do dwóch plików naraz

```bash przepis
printf '@prefix ex: <http://przyklad.pl/> .\nex:ewa a ex:Osoba .\n' > dodatek.ttl
sparqlquery -f csv -q 'SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o }' "$SKILL_DIR/assets/g.ttl" dodatek.ttl 2>/dev/null
# oczekiwane: 23
```

### Przepis 11: zdalny punkt końcowy SPARQL

```bash przepis-bez-uruchomienia
# powód: wymaga dostępu do sieci i działającego zdalnego punktu końcowego; wynik zależy od zawartości usługi
sparqlquery https://dbpedia.org/sparql -q 'SELECT ?s WHERE { ?s ?p ?o } LIMIT 3' -f csv
```

### Przepis 12: punkt końcowy wymagający User-Agent przez curl

```bash przepis-bez-uruchomienia
# powód: wymaga dostępu do sieci i zdalnej usługi Wikidata; wynik zależy od zawartości usługi
curl -s -G https://query.wikidata.org/sparql -H 'Accept: text/csv' -A 'DanacoBot/1.0 (kontakt@firma.pl)' \
  --data-urlencode 'query=SELECT ?item WHERE { ?item <http://www.wikidata.org/prop/direct/P31> <http://www.wikidata.org/entity/Q515> } LIMIT 3'
```

### Przepis 13: grafy nazwane w Pythonie

```bash przepis-bez-uruchomienia
# powód: wymaga środowiska python-web i pliku zb.trig z grafami nazwanymi; zapytanie GRAPH na zwykłym pliku zwraca pusty wynik
python-web skrypt-dataset.py
```

## Scenariusze zleceń

### A. Wyciągnij tabelę z pliku RDF

1. Rozpoznaj format pliku (rozszerzenie) i obejrzyj prefiksy.
2. Napisz zapytanie SELECT i zapisz je w pliku `.rq`.
3. Uruchom `sparqlquery -f csv -qf zapytanie.rq plik.ttl > wynik.csv 2>/dev/null`.
4. Sprawdź liczbę wierszy i nagłówek.
5. Przekaż wynik do `duckdb`, `qsv` albo arkusza.

### B. Sprawdź regułę jakości danych

1. Napisz zapytanie, które zwraca naruszenia reguły (`FILTER NOT EXISTS`).
2. Uruchom je na pliku z `-f csv`.
3. Sam nagłówek oznacza brak naruszeń; wiersze to lista naruszeń.
4. Zbiór zapytań w `reguly/*.rq` wołaj w pętli.

### C. Nowy graf z istniejącego

1. Użyj `CONSTRUCT` i `-f turtle`.
2. Nadaj czytelne prefiksy: `rdfpipe -i turtle -o turtle --ns=ex=... plik.ttl`.
3. Sprawdź wynik `rdfgraphisomorphism` względem oczekiwanego grafu.

### D. Warunek w skrypcie

1. Użyj zapytania ASK z `-f json`.
2. Sprawdź `"boolean": true` poleceniem `grep`.
3. W skrypcie zawsze wycisz stderr (`2>/dev/null`).

### E. Zapytanie do zdalnego punktu

1. Dodaj `LIMIT` do zapytania.
2. Sprawdź, czy usługa nie wymaga własnego User-Agent; jeśli tak, użyj `curl`.
3. Zapisz wynik do pliku i dalej pracuj lokalnie.
4. Szanuj limity publicznych punktów końcowych.

## Najczęstsze pułapki

1. **Brak `-f`.** Wynik SELECT to JSON, nie tabela.
2. **Pusty wynik mimo danych.** IRI `http` kontra `https`, ukośnik na końcu, literał z językiem.
3. **Porównanie liczb jako napisów.** Literał bez typu; dodaj `xsd:integer` albo rzutuj.
4. **Prefiksy w wyniku CONSTRUCT.** Pojawiają się jako `ns1:`; nadaj prefiksy przez `rdfpipe`.
5. **`GRAPH` na pliku TriG.** Zwraca pusty wynik; użyj `Dataset` w Pythonie.
6. **Komunikaty wczytywania w pliku wynikowym.** Stderr przekierowany do pliku.
7. **Zdalny punkt bez `LIMIT`.** Zapytanie trwa długo.
8. **Usługa wymaga User-Agent.** Błąd `ValueError: You did something wrong formulating...`; użyj `curl`.
9. **Duży graf w pamięci.** Kilka GB; dziel plik lub filtruj.
10. **Wielokrotne wczytywanie dużego pliku.** Wiele zapytań wykonaj w jednym skrypcie Pythona.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik JSON zamiast tabeli | brak `-f` | `-f csv` |
| pusty wynik SELECT | niezgodne IRI, język lub typ literału | sprawdź dane w N-Triples, użyj `str(?x)` |
| porównanie liczb nie działa | literał bez typu | `xsd:integer(?w) > 40` |
| `ns1:` w wyniku CONSTRUCT | prefiksy nie przechodzą do wyniku | `rdfpipe ... --ns=ex=...` |
| `Could not guess RDF format` | nietypowe rozszerzenie | wskaż format lub zmień rozszerzenie |
| `GRAPH ?g` zwraca pusty wynik | plik wczytany do zwykłego grafu | `Dataset` w Pythonie |
| `ValueError` dla Wikidata | brak User-Agent | `curl -A ...` |
| proces zjada kilka GB | graf wielomilionowy w pamięci | dziel plik, filtruj |
| wynik w pliku zaczyna się od `Loading` | stderr w pliku | `2>/dev/null` |

## Weryfikacja wyniku

1. Sprawdź kod wyjścia i to, że wynik nie jest pusty tam, gdzie spodziewasz się danych.
2. Policz trójki w grafie zapytaniem `COUNT` i porównaj z oczekiwaniem.
3. Dla CSV sprawdź nagłówek i liczbę wierszy.
4. Dla reguł jakości: sam nagłówek oznacza brak naruszeń.
5. Zapisz zapytanie, plik danych i polecenie w notatce projektu.

## Łączenie z innymi programami

1. `rdfpipe` zmienia format i nadaje prefiksy wynikom.
2. `jq` przetwarza wynik JSON, `duckdb` i `qsv` wynik CSV.
3. `rdfgraphisomorphism` kontroluje zgodność grafów.
4. `rdf2dot`, `rdfs2dot` i `dot` rysują graf lub schemat.
5. `curl` obsługuje punkty końcowe z własnym User-Agent.
6. `python-web` pozwala na wiele zapytań do jednego grafu i grafy nazwane.

## Listy kontrolne

### Przed uruchomieniem

- [ ] Format pliku i prefiksy rozpoznane.
- [ ] Zapytanie w pliku `.rq` lub w poprawnym cudzysłowie.
- [ ] Format wyniku podany opcją `-f`.
- [ ] Stderr oddzielony od stdout.
- [ ] Dla zdalnego punktu: `LIMIT` i kontrola User-Agent.

### Po uruchomieniu

- [ ] Wynik niepusty tam, gdzie oczekiwano danych.
- [ ] Typy liczb poprawne.
- [ ] Liczba wierszy zgodna z oczekiwaniem.
- [ ] Wynik zapisany w katalogu projektu.
- [ ] Zapytanie zapisane do ponownego użycia.

## Wzór raportu

| Pole | Treść |
|---|---|
| Dane | pliki, liczba trójek |
| Zapytanie | treść lub nazwa pliku `.rq` |
| Format wyniku | wartość `-f` |
| Wynik | liczba wierszy, kluczowe wartości |
| Weryfikacja | kontrole liczby wierszy i typów |
| Ograniczenia | brak SHACL i wnioskowania, rozmiar grafu |

## Wzory zapytań do ponownego użycia

Poniższe wzory są punktem wyjścia; adresy i nazwy dostosuj do własnych danych.

| Cel | Wzór |
|---|---|
| lista klas z liczebnością | `SELECT ?klasa (COUNT(?s) AS ?ile) WHERE { ?s a ?klasa } GROUP BY ?klasa ORDER BY DESC(?ile)` |
| wszystkie właściwości zasobu | `SELECT ?p ?o WHERE { <http://przyklad.pl/anna> ?p ?o }` |
| zasoby bez etykiety | `SELECT ?s WHERE { ?s a ?k FILTER NOT EXISTS { ?s rdfs:label ?l } }` |
| najczęstsze predykaty | `SELECT ?p (COUNT(*) AS ?ile) WHERE { ?s ?p ?o } GROUP BY ?p ORDER BY DESC(?ile)` |
| podklasy przechodnie | `SELECT ?pod ?nad WHERE { ?pod rdfs:subClassOf+ ?nad }` |
| literały bez typu i języka | `SELECT (COUNT(*) AS ?n) WHERE { ?s ?p ?o FILTER(isLiteral(?o) && lang(?o) = "" && datatype(?o) = xsd:string) }` |
| wartości liczbowe z rzutowaniem | `SELECT ?s WHERE { ?s ex:wiek ?w FILTER(xsd:integer(?w) > 40) }` |

Zasady pisania zapytań:

1. Zaczynaj od najprostszego wzorca i dokładaj warunki po jednym, sprawdzając liczbę wyników.
2. Zawsze deklaruj prefiksy, które zapytanie wykorzystuje.
3. Używaj `OPTIONAL` dla pól, których może brakować, żeby nie gubić wierszy.
4. Używaj `FILTER NOT EXISTS` dla reguł „czegoś brakuje”.
5. Zapytania powtarzalne zapisuj w plikach `.rq` w repozytorium projektu.

## Wskazówki dla skryptów

- Zapytanie przekazuj w apostrofach, a treść z apostrofami w pliku `.rq` (`-qf`).
- Wynik do pliku kieruj tylko ze stdout (`> wynik.csv 2>/dev/null`).
- Wynik JSON sprawdzaj przez `jq`, wynik CSV przez `wc -l` lub `duckdb`.
- Dla ASK używaj `-f json` i testu `grep -q '"boolean": true'`.
- Przy kilku zapytaniach do tego samego dużego grafu przejdź na skrypt Pythona.
- Ścieżki do plików przekazuj z `$SKILL_DIR` lub z katalogu projektu, nie wpisuj na sztywno.

## Odczyt wyniku JSON

Wynik SELECT w formacie JSON ma strukturę SPARQL Results: pole `head.vars` z nazwami zmiennych i pole
`results.bindings` z listą wierszy. Każde powiązanie ma `type` (`uri`, `literal`, `bnode`) i `value`, a literał
może mieć `datatype` lub `xml:lang`. Przykłady odczytu przez `jq`:

| Cel | Filtr |
|---|---|
| liczba wierszy | `jq '.results.bindings | length'` |
| wartości jednej zmiennej | `jq -r '.results.bindings[].imie.value'` |
| nazwy zmiennych | `jq -r '.head.vars[]'` |
| tylko adresy URI | `jq -r '.results.bindings[].kto | select(.type=="uri") | .value'` |

Wynik ASK w JSON ma pole `boolean` z wartością `true` albo `false`. Pole `results` nie występuje w wyniku ASK.

## Odczyt wyniku CSV i Turtle

- **CSV:** pierwszy wiersz to nazwy zmiennych bez znaku zapytania, kolejne to wartości; adresy IRI są zapisane
  w całości, literały bez cudzysłowów (cudzysłowy pojawiają się, gdy wartość zawiera przecinek). Rozdzielacz to
  przecinek, a końce wierszy mogą mieć znak powrotu karetki. Liczbę wierszy danych oblicz jako liczbę wierszy
  minus jeden.
- **TSV:** jak CSV, ale z tabulatorami, co ułatwia odczyt przy wartościach z przecinkami.
- **Turtle (CONSTRUCT, DESCRIBE):** graf z prefiksami nadanymi automatycznie (`ns1:`), do przeczytania lub dalszej
  obróbki `rdfpipe`.
- **XML:** format SPARQL Results XML; domyślny dla ASK.

Do porównywania wyników z różnych uruchomień posortuj wiersze i usuń znaki powrotu karetki, bo kolejność wierszy
bez `ORDER BY` nie jest gwarantowana.

## Dane i prywatność

Dane RDF mogą zawierać dane osobowe (imiona, adresy, identyfikatory). Przetwarzaj je lokalnie, nie wysyłaj do
zdalnych punktów końcowych treści, które nie są publiczne. Zapytania do zdalnych usług zawierają literały z
zapytania, więc nie umieszczaj w nich danych poufnych. W raportach podawaj liczby i nazwy kolumn, a nie pełne
dane osobowe.

## Kolejność działań w skrócie

1. Obejrzyj dane: format, prefiksy, liczba trójek (`COUNT`).
2. Napisz zapytanie i zapisz je w pliku `.rq`.
3. Uruchom z jawnym `-f` i stderr osobno.
4. Sprawdź liczbę wierszy i typy.
5. Zapisz wynik w katalogu projektu.
6. Opisz zapytanie, dane i wynik w raporcie.

## Rozstrzyganie niejasności w zleceniu

- „Wyciągnij dane z RDF”: ustal, jakie pola są potrzebne, i napisz SELECT; wynik w CSV.
- „Sprawdź poprawność danych”: reguły jakości jako zapytania; SHACL nie jest dostępny.
- „Zapytaj Wikidata”: sprawdź `LIMIT`, User-Agent i dostępność sieci.
- „Przekonwertuj plik”: to zadanie dla `rdfpipe`, nie `sparqlquery`.
- „Duży zbiór”: oszacuj pamięć (2 do 3 KB na trójkę) i zdecyduj o podziale.

## Najczęstsze pytania

**Czy sparqlquery zapisuje coś na dysku?**
Nie, poza wynikiem na standardowym wyjściu.

**Czy mogę zadać kilka zapytań naraz?**
Nie w jednym wywołaniu; wczytaj graf raz w skrypcie Pythona i wykonaj kilka zapytań.

**Czy zadziała na pliku JSON-LD?**
Tak, format jest rozpoznawany po rozszerzeniu.

**Dlaczego CONSTRUCT daje `ns1:`?**
Prefiksy zapytania nie trafiają do wyniku. Nadaj je przez `rdfpipe --ns=`.

**Czy muszę znać Pythona?**
Nie dla prostych zapytań; Python jest potrzebny do grafów nazwanych i wielu zapytań do jednego grafu.

## Słownik pojęć

- **Trójka:** zapis podmiot, orzeczenie, obiekt.
- **Graf RDF:** zbiór trójek.
- **SPARQL:** język zapytań do grafów RDF.
- **Punkt końcowy (endpoint):** adres usługi przyjmującej zapytania SPARQL.
- **IRI:** identyfikator zasobu w RDF.
- **Literał:** wartość (napis, liczba) z opcjonalnym typem lub językiem.
- **Graf nazwany:** graf w zbiorze danych identyfikowany nazwą.

## Granice zastosowania

`sparqlquery` odpowiada na zapytania do grafu, ale nie ocenia jakości ani prawdziwości danych. Brak wyniku nie
znaczy, że informacji nie ma w świecie, tylko że nie ma jej w wczytanym grafie. Przy dużych zbiorach i bazach
trójek rdflib w pamięci nie wystarcza; zgłoś zamawiającemu potrzebę silnika grafowego. Dane RDF mają własne
licencje (na przykład Wikidata CC0, DBpedia CC BY-SA), które trzeba sprawdzić przed publikacją połączonych
zbiorów.

## Pliki paczki

- `references/skladnia-i-formaty.md`: sięgnij po nią, gdy układasz wywołanie, wybierasz format wyniku, piszesz
  zapytanie z agregatami lub regułą jakości, wynik jest pusty albo zapytanie ma trafić do zdalnego punktu.
- `references/wydajnosc-i-integracje.md`: sięgnij po nią, gdy zapytanie jest wolne lub pamięciożerne, wykonujesz
  wiele zapytań do jednego grafu, używasz N-Triples w potokach albo łączysz wynik z `jq` i `duckdb`.
- `assets/g.ttl`: użyj go jako przykładowego grafu (22 trójki) do prób i przepisów.

## Licencja programu

rdflib jest wydawany na licencji BSD-3-Clause, bez ograniczeń użycia komercyjnego. Graphviz (`dot`), używany do
rysunków z poleceniami pokrewnymi, jest na licencji EPL-1.0. Dane RDF mają własne licencje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sparqlquery` · danaco-id-0216 · plik `SKILL.md`
