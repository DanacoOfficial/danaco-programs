---
name: rdfpipe
description: "rdfpipe (rdflib 7.6) parsuje dane RDF i zapisuje je w innym formacie: Turtle, N-Triples, N-Quads, RDF/XML, JSON-LD, TriG, TriX, HexT; opcja --no-out tylko sprawdza poprawność pliku. Sięgaj po ten skill przy zleceniach: przekonwertuj Turtle na JSON-LD, zamień RDF/XML na N-Triples, sprawdź poprawność pliku Turtle, przygotuj dane strukturalne schema.org, zapisz graf w formacie do diff i grep, przejdź z grafów nazwanych do N-Quads. Zapytania SPARQL i wycinanie fragmentów to sparqlquery, rysunek grafu to rdf2dot, porównanie grafów skrypt ten-sam-graf.py tej paczki, zwykły JSON bez semantyki RDF to jq."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0207
  program: rdfpipe
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6"
---

# rdfpipe

Skill programu `rdfpipe`: konwersja formatów RDF. Ten plik jest rdzeniem i mapą paczki; szczegóły tematyczne
leżą w plikach `references/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `rdfpipe`

RDF zapisuje wiedzę jako trójki podmiot, orzeczenie, obiekt (na przykład `ex:anna ex:pracujeW ex:danaco`).
Ten sam graf ma wiele zapisów. `rdfpipe` (część rdflib 7.6) wczytuje graf z pliku, adresu URL lub standardowego
wejścia i zapisuje go w innym formacie na standardowe wyjście.

Co robi `rdfpipe`:

- zamienia format: Turtle, N-Triples, N-Quads, RDF/XML, JSON-LD, TriG, TriX, HexT,
- zapisuje Turtle z wybranymi prefiksami (`--ns`),
- sprawdza poprawność pliku bez zapisu (`--no-out`),
- obsługuje grafy nazwane (TriG i N-Quads).

Czego `rdfpipe` nie robi:

- nie wykonuje zapytań SPARQL (to `sparqlquery`),
- nie rysuje grafu (to `rdf2dot`),
- nie porównuje grafów (to `scripts/ten-sam-graf.py` tej paczki),
- nie obsługuje zwykłego JSON bez semantyki RDF (to `jq`),
- nie jest bazą trójek: graf trzyma w pamięci.

## 2. Kiedy użyć `rdfpipe`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| konwersja RDF między formatami (Turtle, JSON-LD, RDF/XML) | `rdfpipe` |
| sprawdź poprawność pliku Turtle | `rdfpipe --no-out` |
| zapytania i wycinanie fragmentów grafu | `sparqlquery` |
| diagram grafu | `rdf2dot` |
| diagram schematu klas i właściwości | `rdfs2dot` |
| czy dwa pliki RDF to ten sam graf | `$SKILL_DIR/scripts/ten-sam-graf.py` |
| zwykły JSON bez semantyki RDF | `jq` |
| CSV na RDF | `csv2rdf` |
| dziesiątki milionów trójek | silnik grafowy, nie `rdflib` w pamięci |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `rdfpipe` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/rdfpipe` |
| środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/` (rdflib przyszedł tam jako zależność) |
| wersja | `rdfpipe --version` → `rdfpipe (using rdflib 7.6.0)` |
| dziedzina w rejestrze | dane |
| test działania | `rdfpipe --version` |
| powiązane programy | `sparqlquery`, `rdf2dot`, `jq` |

Gdzie działa:

- na `danaco-nexus` polecenie `rdfpipe` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Uwaga katalogowa: polecenie przyszło jako zależność środowiska głosu. Działa, ale może zniknąć albo zmienić
wersję przy przebudowie tego środowiska. W skryptach Pythona importuj `rdflib` interpreterem `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python`. Programy `rdf2dot` i `rdfs2dot` leżą tylko w `bin/` tego środowiska, bez nakładek w `PATH`; `rdfgraphisomorphism` z rdflib 7.6.0 kończy się wyjątkiem `TypeError: unhashable type` (sprawdzone 10.10.2026) — porównuj grafy skryptem `scripts/ten-sam-graf.py`.

## 4. Składnia

```bash
rdfpipe [-i FORMAT] [-o FORMAT] [--ns=PREFIKS=IRI] [--no-out] PLIK...
rdfpipe -i turtle -o json-ld dane.ttl
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-i FORMAT` | format wejścia |
| `-o FORMAT` | format wyjścia |
| `--ns=ex=http://przyklad.pl/` | prefiks w wyniku |
| `--no-out` | tylko sprawdź poprawność, bez zapisu |
| `-` | standardowe wejście zamiast pliku |
| `--version` | wersja |

Formaty, ich nazwy i rozszerzenia oraz parametry: `references/formaty-i-parametry.md`.

## 5. Zasady działania

1. Bez `-i` `rdfpipe` zgaduje format po rozszerzeniu pliku. Dla standardowego wejścia (`-`) zakłada Turtle:
   JSON-LD lub RDF/XML z potoku wymaga `-i json-ld` albo `-i xml`.
2. Komunikaty o wczytywaniu idą na stderr. W potokach używaj `2>/dev/null`; nie kieruj stderr do pliku
   wynikowego.
3. Przy `-o nt` pojawia się ostrzeżenie `UserWarning` o kodowaniu UTF-8 na stderr; jest nieszkodliwe.
4. Kolejność trójek na wyjściu nie jest stała. Do porównań użyj `scripts/ten-sam-graf.py` albo posortowanego
   N-Triples (`LC_ALL=C sort`).
5. `-o nt` daje jedną trójkę w wierszu, co pozwala używać `sort`, `diff`, `grep`, `comm`.
6. Po konwersji sprawdź, czy niczego nie zgubiono: `$SKILL_DIR/scripts/ten-sam-graf.py źródło wynik`
   (izomorfizm z węzłami pustymi, format z rozszerzenia).
7. Graf trzyma się w pamięci (około 2 do 3 KB na trójkę): dla bardzo dużych plików dziel dane.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Plik
`assets/g.ttl` zawiera małą ontologię: klasy `Osoba` i `Pracownik`, osoby `anna` i `jan`, firmę `danaco` z
adresem w węźle pustym. Po zamianie na N-Triples ma 22 trójki.

### Przepis 1: test działania

```bash przepis
rdfpipe --version > /dev/null 2>&1 && echo dziala
# oczekiwane: dziala
```

### Przepis 2: Turtle na N-Triples

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe -o nt g.ttl 2>/dev/null | wc -l
# oczekiwane: 22
```

### Przepis 3: Turtle na JSON-LD

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe -o json-ld g.ttl 2>/dev/null > g.jsonld
grep -q '"@id"' g.jsonld && echo jsonld-ma-id
# oczekiwane: jsonld-ma-id
```

### Przepis 4: konwersja bez straty

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe -o json-ld g.ttl 2>/dev/null > g.jsonld
$SKILL_DIR/scripts/ten-sam-graf.py g.ttl g.jsonld
# oczekiwane: ten-sam-graf 22
```

### Przepis 5: JSON-LD z potoku wymaga jawnego formatu

```bash przepis
printf '{"@id":"urn:a","urn:b":{"@id":"urn:c"}}' | rdfpipe -i json-ld -o nt - 2>/dev/null
# oczekiwane: urn:b
```

### Przepis 6: prefiksy w wyniku

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe -o nt g.ttl 2>/dev/null > g.nt
rdfpipe -i nt -o turtle --ns=ex=http://przyklad.pl/ g.nt 2>/dev/null
# oczekiwane: @prefix ex:
```

### Przepis 7: sprawdzanie poprawności pliku

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe --no-out g.ttl 2>/dev/null; echo poprawny-kod=$?
echo 'to nie jest turtle' > zly.ttl
rdfpipe --no-out zly.ttl > /dev/null 2>&1 || echo blad-parsowania
# oczekiwane: poprawny-kod=0
# oczekiwane: blad-parsowania
```

### Przepis 8: grafy nazwane na N-Quads

```bash przepis
cat > zb.trig <<'EOF'
@prefix ex: <http://przyklad.pl/> .
ex:g2025 { ex:anna ex:stanowisko "analityk" . }
ex:g2026 { ex:anna ex:stanowisko "kierownik" . ex:jan ex:stanowisko "analityk" . }
EOF
rdfpipe -o nquads zb.trig 2>/dev/null | grep -c .
# oczekiwane: 3
```

### Przepis 9: konwersja z adresu URL

```bash przepis-bez-uruchomienia
# powód: wymaga dostępu do sieci i adresu źródłowego; w piaskownicy sieć idzie przez pośrednika
rdfpipe -i json-ld -o turtle https://przyklad.pl/produkt.jsonld
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `ParserError` przy danych z potoku | standardowe wejście traktowane jako Turtle | `-i json-ld` albo `-i xml` |
| `Could not guess RDF format` | nietypowe rozszerzenie | `-i FORMAT` |
| `ns1:`, `ns2:` w wyniku | brak zadeklarowanych prefiksów | `--ns=ex=http://przyklad.pl/` |
| komunikaty „Loading” w pliku wynikowym | stderr przekierowany do pliku | `2>/dev/null` albo osobny dziennik |
| ostrzeżenie o UTF-8 przy `-o nt` | zachowanie biblioteki | nieszkodliwe; nie kieruj stderr do wyniku |
| kolejność trójek się zmienia | wyjście nie jest uporządkowane | `LC_ALL=C sort` albo `scripts/ten-sam-graf.py` |
| `comm`: „file 1 is not in sorted order” | sortowanie w lokalizacji polskiej | `LC_ALL=C sort` i `LC_ALL=C comm` |
| proces zjada kilka GB | graf wielomilionowy w pamięci | dziel plik, filtruj, baza trójek |
| zapytanie `GRAPH ?g` na TriG daje pusty wynik | `sparqlquery` łączy wszystko w jeden graf | `Dataset` w Pythonie |
| polecenie zniknęło po przebudowie środowiska | zależność środowiska głosu | zgłoś właścicielowi przeniesienie rdflib |

## 8. Weryfikacja wyniku

1. `rdfpipe --version` kończy się bez błędu.
2. Liczba trójek zgodna ze źródłem: `rdfpipe -o nt plik 2>/dev/null | wc -l`.
3. Konwersja bez straty: `scripts/ten-sam-graf.py źródło wynik` zwraca kod 0.
4. Poprawność składni: `rdfpipe --no-out plik` kończy się kodem 0.
5. Wynik w potoku bez komunikatów w danych (stderr osobno).
6. Format wyjścia dobrany do odbiorcy (rozdział „Dobór formatu do zadania”).

## 9. Dobór formatu do zadania

| Zadanie | Format wyjścia |
|---|---|
| przegląd przez człowieka | `turtle`, `longturtle` |
| `grep`, `sort`, `diff`, `cat` | `nt` |
| dane strukturalne strony | `json-ld` |
| wymiana ze starszym systemem | `xml` |
| kilka grafów w jednym pliku | `trig`, `nquads` |
| strumieniowanie wierszami | `hext` |

## 10. Scenariusze zleceń

### Scenariusz A: Turtle na JSON-LD dla strony

1. `rdfpipe -i turtle -o json-ld dane.ttl 2>/dev/null > dane.jsonld`.
2. Sprawdź bez straty (przepis 4).
3. Zwróć uwagę na `http://schema.org/` i `https://schema.org/`: od niego zależą IRI.

### Scenariusz B: plik dla diff w git

1. `rdfpipe -o longturtle dane.ttl 2>/dev/null > dane.long.ttl` albo `-o nt` z `LC_ALL=C sort`.
2. Zmiany w git widać wierszami.

### Scenariusz C: kontrola składni

1. `rdfpipe --no-out plik`.
2. Kod 0 oznacza poprawny plik; błąd składni daje komunikat i niezerowy kod.

### Scenariusz D: dane z potoku

1. Podaj format wejścia jawnie: `-i json-ld` albo `-i xml`.
2. Przekieruj stderr: `2>/dev/null`.

### Scenariusz E: grafy nazwane

1. `rdfpipe -o nquads zbior.trig` daje czwórki.
2. Zapytania do grafów nazwanych wykonuj w Pythonie przez `rdflib.Dataset`.

## 11. Lista kontrolna

Przed konwersją:

- [ ] format wejścia znany (rozszerzenie lub `-i`),
- [ ] dla potoku podany `-i`,
- [ ] prefiksy ustawione (`--ns`), jeśli wynik ma być czytelny,
- [ ] stderr osobno od wyniku.

Po konwersji:

- [ ] liczba trójek zgodna,
- [ ] konwersja bez straty sprawdzona izomorfizmem,
- [ ] wynik w formacie dobranym do odbiorcy.

## 12. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| trójka | podmiot, orzeczenie, obiekt |
| graf | zbiór trójek |
| serializacja | zapis grafu w konkretnym formacie |
| węzeł pusty | zasób bez własnego IRI, na przykład adres w `g.ttl` |
| graf nazwany | graf z własną nazwą w zbiorze (TriG, N-Quads) |
| JSON-LD | zapis RDF w JSON, używany w danych strukturalnych stron |
| IRI | identyfikator zasobu |
| izomorfizm grafów | ten sam graf mimo innej kolejności trójek i nazw węzłów pustych |

## 13. Pomiary

Sprawdzone 01.10.2026 i wcześniej:

| Element | Wynik |
|---|---|
| `rdfpipe -i turtle -o json-ld` i `-o nt` ontologii testowej | poprawna zamiana 8 trójek |
| `rdfpipe -o nt g.ttl` | 22 trójki |
| 200 000 trójek, N-Triples na Turtle | 6,1 s, 329 MB |

## 14. Łączenie z innymi programami

- `sparqlquery`: zapytania SPARQL do plików RDF.
- `rdf2dot`, `rdfs2dot`: rysunki grafów i schematów (z Graphviz `dot`).
- `scripts/ten-sam-graf.py`: kontrola konwersji bez straty (zamiast niedziałającego `rdfgraphisomorphism`).
- `jq`: obróbka JSON-LD i wyników SPARQL w JSON.
- `extruct`: dane strukturalne ze stron WWW.
- `csv2rdf`: CSV na RDF według CSVW.

## 15. Zasady pracy z IRI i literałami

- `http://schema.org/` i `https://schema.org/` to dwa różne zbiory IRI. W danych strukturalnych stron dobierz
  taki, jaki wskazuje kontekst JSON-LD, i używaj go w zapytaniach.
- Literał z językiem (`"Anna"@pl`) i bez (`"Anna"`) to różne wartości. Porównania w zapytaniach wykonuj na
  `str(?x)`, jeśli język nie ma znaczenia.
- Liczby zapisuj z typem (`"34"^^xsd:integer`), żeby filtry porównywały je jako liczby.
- Węzły puste nie mają stałych nazw: nie polegaj na etykietach `_:b0` między plikami.

## 16. Dane osobowe w zbiorach RDF

Zbiory RDF z danymi osób (imiona, wiek, adresy) są danymi osobowymi. Przed publikacją lub przekazaniem dalej
sprawdź podstawę prawną i zakres. Plik próbny `assets/g.ttl` zawiera wyłącznie dane wymyślone do ćwiczeń.

## 17. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/formaty-i-parametry.md` | gdy dobierasz format, `rdfpipe` zgłasza błąd formatu, dane przychodzą z potoku albo plik ma być tylko sprawdzony |
| `references/potoki-json-ld-i-duze-pliki.md` | gdy analizujesz graf narzędziami tekstowymi, pracujesz z JSON-LD lub grafami nazwanymi albo plik jest duży |
| `assets/g.ttl` | gdy potrzebujesz małego pliku RDF do próby (przepisy 2 do 7) |
| `scripts/ten-sam-graf.py` | gdy trzeba potwierdzić, że konwersja nie zgubiła trójek albo dwa pliki to ten sam graf |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfpipe` · danaco-id-0207 · plik `SKILL.md`
