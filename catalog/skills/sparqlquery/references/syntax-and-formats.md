---
skill: sparqlquery
danaco-id: danaco-id-0216
program: sparqlquery
plik: references/syntax-and-formats.md
temat: "Opcje sparqlquery, formaty wyniku, rodzaje zapytań SPARQL, prefiksy, grafy nazwane, zdalne punkty końcowe"
---

# Składnia, formaty i rodzaje zapytań

## Kiedy czytać ten plik

Czytaj go, gdy układasz wywołanie `sparqlquery`, wybierasz format wyniku, piszesz zapytanie SPARQL (SELECT, ASK,
CONSTRUCT, DESCRIBE, agregaty), wynik jest pusty mimo danych, albo zapytanie ma trafić do zdalnego punktu
końcowego. Wydajność i integracje z innymi programami opisuje `references/performance-and-integrations.md`.

## Wywołanie

```
sparqlquery PLIK [PLIK...] -q 'ZAPYTANIE' [-f FORMAT]
sparqlquery PLIK -qf zapytanie.rq -f csv
sparqlquery - -q 'ZAPYTANIE'          # dane ze standardowego wejścia
sparqlquery URL_PUNKTU_KONCOWEGO -q 'ZAPYTANIE'
```

| Element | Znaczenie |
|---|---|
| plik (jeden lub kilka) | dane RDF wczytywane do jednego grafu |
| `-` | dane ze standardowego wejścia |
| `-q` | zapytanie podane w wierszu poleceń |
| `-qf` | zapytanie z pliku (`.rq`) |
| `-f` | format wyniku |

Kilka plików naraz: `sparqlquery -f csv -qf q.rq a.ttl b.ttl c.nt`. Pliki są łączone w jeden graf bez rozróżnienia
źródła. Opcji spoza tej listy nie dopisuj z pamięci; sprawdź je w pomocy programu.

## Formaty wyniku

Domyślne formaty zależą od rodzaju zapytania:

| Rodzaj zapytania | Format domyślny |
|---|---|
| SELECT | JSON (SPARQL Results JSON) |
| ASK | XML |
| CONSTRUCT, DESCRIBE | Turtle |

W skryptach zawsze podawaj `-f` jawnie. Dostępne wartości: `json`, `csv`, `tsv`, `xml`, `turtle`, `nt` i inne
formaty serializacji grafów. Dla SELECT do tabeli użyj `csv` lub `tsv`, dla integracji z `jq` użyj `json`.

## Rodzaje zapytań

### SELECT

Zwraca tabelę powiązań zmiennych. Przykład z filtrem i sortowaniem:

```sparql
PREFIX ex: <http://przyklad.pl/>
SELECT ?kto ?imie ?wiek WHERE { ?kto ex:imie ?imie ; ex:wiek ?wiek FILTER(?wiek > 40) } ORDER BY ?imie
```

### ASK

Zwraca wartość logiczną: czy wzorzec ma dopasowanie. Przydatne w warunkach skryptów. Dla formatu `json` wynik
zawiera `"boolean": true` lub `"boolean": false`.

### CONSTRUCT

Buduje nowy graf z wyniku zapytania. Prefiksy zapytania nie przechodzą do wyniku: w Turtle pojawi się
`ns1:jan ns1:nazwa "Jan"`. Graf jest poprawny, ale nieczytelny. Poprawia to `rdfpipe -i turtle -o turtle
--ns=ex=http://przyklad.pl/ plik.ttl`.

### DESCRIBE

Zwraca wszystko, co graf mówi o zasobie: `DESCRIBE <http://przyklad.pl/anna>`.

### Agregaty i grupowanie

```sparql
PREFIX ex: <http://przyklad.pl/>
SELECT ?klasa (COUNT(?s) AS ?ile) (AVG(?w) AS ?srednia)
WHERE { ?s a ?klasa . OPTIONAL { ?s ex:wiek ?w } }
GROUP BY ?klasa ORDER BY DESC(?ile)
```

### Proste wnioskowanie jako CONSTRUCT

Brak biblioteki wnioskowania OWL na serwerze zastępuje się regułą w `CONSTRUCT`. Przykład: każdy podtyp jest
też nadtypem klasy.

```sparql
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
CONSTRUCT { ?s a ?nad } WHERE { ?s a ?pod . ?pod rdfs:subClassOf+ ?nad }
```

### Reguły jakości danych jako zapytania

Brak walidatora SHACL zastępują zapytania szukające naruszeń. Pusta tabela (sam nagłówek) oznacza brak
naruszeń:

```sparql
PREFIX ex: <http://przyklad.pl/>
SELECT ?s WHERE { ?s a ex:Pracownik FILTER NOT EXISTS { ?s ex:imie ?i } }
```

Zbiór takich zapytań w katalogu `reguly/*.rq` i pętla w skrypcie dają powtarzalną walidację.

## Prefiksy

Prefiksy zadeklarowane w wczytanym pliku Turtle działają w zapytaniu. Przy kilku plikach lub zdalnym punkcie
końcowym deklaruj je jawnie w zapytaniu (`PREFIX ex: <http://przyklad.pl/>`), żeby wynik nie zależał od tego, który
plik wczytano.

## Typy literałów

Porównania liczbowe w `FILTER` działają na literałach z typem `xsd:`. Literał bez typu (`"34"`) jest napisem,
więc `?w > 40` porówna napisy. Dane powinny mieć `^^xsd:integer` albo zapytanie musi rzutować:
`xsd:integer(?w) > 40`. Literał z językiem (`"Anna"@pl`) nie jest równy `"Anna"`; porównuj przez
`str(?i) = "Anna"`.

## Grafy nazwane

`sparqlquery` wczytuje pliki do zwykłego grafu. Zapytanie z `GRAPH ?g { ... }` na pliku TriG zwraca pusty wynik.
Grafy nazwane odpytuje się w Pythonie przez klasę `Dataset` biblioteki rdflib.

## Zdalny punkt końcowy

Zdalne punkty końcowe działają tylko przez proxy serwera. Duże zapytania bez `LIMIT` mogą trwać długo.
Niektóre usługi (na przykład Wikidata) wymagają własnego nagłówka User-Agent, którego program nie wysyła;
zapytanie kończy się wtedy błędem `ValueError: You did something wrong formulating either the URI or your SPARQL
query`. Dla takich usług użyj `curl` z nagłówkiem `Accept` (`text/csv`, `application/sparql-results+json`) i
parametrem `query`, a wynik zapisz do pliku i dalej pracuj lokalnie. Szanuj limity publicznych punktów
końcowych: rozsądne `LIMIT` i zapytania do 60 s.

## Puste wyniki: lista kontrolna

1. Czy IRI w zapytaniu są dokładnie takie jak w danych (`http` kontra `https`, ukośnik na końcu)?
2. Czy literał ma język lub typ, których zapytanie nie uwzględnia?
3. Czy zapytanie nie używa `GRAPH` na zwykłym pliku?
4. Czy prefiks jest zadeklarowany?
5. Czy format pliku został rozpoznany (rozszerzenie)?

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sparqlquery` · danaco-id-0216 · plik `references/syntax-and-formats.md`
