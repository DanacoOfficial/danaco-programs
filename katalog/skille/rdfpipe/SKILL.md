---
name: rdfpipe
description: "rdfpipe (rdflib 7.6) parsuje dane RDF i zapisuje je w innym formacie: Turtle, N-Triples, N-Quads, RDF/XML, JSON-LD, TriG, TriX, HexT; opcja --no-out tylko sprawdza poprawność pliku. Sięgaj po ten skill przy zleceniach: przekonwertuj Turtle na JSON-LD, zamień RDF/XML na N-Triples, sprawdź poprawność pliku Turtle, przygotuj dane strukturalne schema.org, zapisz graf w formacie do diff i grep, przejdź z grafów nazwanych do N-Quads. Zapytania SPARQL i wycinanie fragmentów to sparqlquery, rysunek grafu to rdf2dot, porównanie grafów to rdfgraphisomorphism, zwykły JSON bez semantyki RDF to jq."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rdfpipe (rdflib): BSD-3-Clause"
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
- nie porównuje grafów (to `rdfgraphisomorphism`),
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
| czy dwa pliki RDF to ten sam graf | `rdfgraphisomorphism` |
| zwykły JSON bez semantyki RDF | `jq` |
| CSV na RDF | `csv2rdf` |
| dziesiątki milionów trójek | silnik grafowy, nie `rdflib` w pamięci |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `rdfpipe` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/rdfpipe` |
| środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/` (rdflib przyszedł tam jako zależność) |
| wersja | rdflib 7.6 |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `rdfpipe --version` |
| powiązane programy | `sparqlquery`, `rdf2dot`, `rdfgraphisomorphism`, `jq` |

Gdzie działa:

- na `danaco-nexus` polecenie `rdfpipe` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Uwaga katalogowa: polecenie przyszło jako zależność środowiska głosu. Działa, ale może zniknąć albo zmienić
wersję przy przebudowie tego środowiska. Do własnych skryptów Pythona używaj środowiska `python-web`.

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
4. Kolejność trójek na wyjściu nie jest stała. Do porównań użyj `rdfgraphisomorphism` albo posortowanego
   N-Triples (`LC_ALL=C sort`).
5. `-o nt` daje jedną trójkę w wierszu, co pozwala używać `sort`, `diff`, `grep`, `comm`.
6. Po konwersji sprawdź, czy niczego nie zgubiono: oba pliki zamień na N-Triples i porównaj programem
   `rdfgraphisomorphism --format=nt`.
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
rdfpipe -o nt g.ttl 2>/dev/null > a.nt
rdfpipe -o json-ld g.ttl 2>/dev/null > g.jsonld
rdfpipe -o nt g.jsonld 2>/dev/null > b.nt
rdfgraphisomorphism --format=nt a.nt b.nt && echo ten-sam-graf
# oczekiwane: ten-sam-graf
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
rdfpipe -o nquads zb.trig 2>/dev/null | wc -l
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
| kolejność trójek się zmienia | wyjście nie jest uporządkowane | `LC_ALL=C sort` albo `rdfgraphisomorphism` |
| `comm`: „file 1 is not in sorted order” | sortowanie w lokalizacji polskiej | `LC_ALL=C sort` i `LC_ALL=C comm` |
| proces zjada kilka GB | graf wielomilionowy w pamięci | dziel plik, filtruj, baza trójek |
| zapytanie `GRAPH ?g` na TriG daje pusty wynik | `sparqlquery` łączy wszystko w jeden graf | `Dataset` w Pythonie |
| polecenie zniknęło po przebudowie środowiska | zależność środowiska głosu | środowisko `python-web` |

## 8. Weryfikacja wyniku

1. `rdfpipe --version` kończy się bez błędu.
2. Liczba trójek zgodna ze źródłem: `rdfpipe -o nt plik 2>/dev/null | wc -l`.
3. Konwersja bez straty: oba pliki jako `nt` i `rdfgraphisomorphism --format=nt` zwraca kod 0.
4. Poprawność składni: `rdfpipe --no-out plik` kończy się kodem 0.
5. Wynik w potoku bez komunikatów w danych (stderr osobno).
6. Format wyjścia dobrany do odbiorcy (rozdział 9).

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

## 13. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| Turtle na N-Triples | `rdfpipe -o nt g.ttl` |
| Turtle na JSON-LD | `rdfpipe -o json-ld g.ttl` |
| JSON-LD na Turtle | `rdfpipe -i json-ld -o turtle g.jsonld` |
| RDF/XML na Turtle | `rdfpipe -i xml -o turtle g.rdf` |
| z potoku | `... \| rdfpipe -i FORMAT -o nt -` |
| z prefiksami | `rdfpipe -i nt -o turtle --ns=ex=IRI g.nt` |
| tylko sprawdzenie | `rdfpipe --no-out g.ttl` |
| grafy nazwane na czwórki | `rdfpipe -o nquads zb.trig` |

## 14. Wzorce wywołań

Konwersja pliku do N-Triples z posortowaniem:

```bash
rdfpipe -o nt g.ttl 2>/dev/null | LC_ALL=C sort > g.nt
```

Konwersja JSON-LD ze strony na Turtle:

```bash
rdfpipe -i json-ld -o turtle produkt.jsonld 2>/dev/null
```

Konwersja z potoku:

```bash
cat dane.rdf | rdfpipe -i xml -o turtle - 2>/dev/null
```

Kontrola składni wielu plików:

```bash
for plik in *.ttl; do rdfpipe --no-out "$plik" > /dev/null 2>&1 || echo "błąd: $plik"; done
```

Liczba trójek:

```bash
rdfpipe -o nt g.ttl 2>/dev/null | wc -l
```

Nazwy plików i formaty zastąp wartościami ze zlecenia.

## 15. Diagnoza problemów w kolejności kontroli

1. **Błąd formatu.** Podaj `-i FORMAT`; dla potoku to obowiązek.
2. **Błąd składni.** `rdfpipe --no-out plik`, przeczytaj komunikat z numerem wiersza.
3. **Pusty wynik.** Sprawdź, czy plik nie jest pusty i czy format wejścia jest właściwy.
4. **Wynik z komunikatami.** Przekieruj stderr osobno.
5. **Różnice po konwersji.** Porównaj izomorfizmem, nie `diff`.
6. **Brak pamięci.** Dziel plik, filtruj, rozważ bazę trójek.

## 16. Szablon notatki z konwersji

Dla każdej konwersji zapisz w tej samej kolejności:

1. Plik źródłowy i jego format.
2. Plik wynikowy i jego format.
3. Liczba trójek przed i po.
4. Wynik sprawdzenia izomorfizmu.
5. Prefiksy użyte w wyniku.
6. Uwagi o danych (węzły puste, literały bez typu).

Zasady notatki: liczby podawaj z poleceń kontrolnych, polecenie zapisz dosłownie.

## 17. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| wynik ma być analizowany `grep` i `sort` | N-Triples |
| wynik ma wejść do git | `longturtle` lub N-Triples posortowany |
| dane z potoku | jawne `-i` |
| podejrzenie utraty danych | izomorfizm przez `rdfgraphisomorphism` |
| plik wielomilionowy | dzielenie, filtr, baza |
| grafy nazwane | N-Quads lub TriG, zapytania w Pythonie |

## 18. Czego nie robić

- Nie kieruj stderr do pliku z wynikiem konwersji.
- Nie porównuj grafów z węzłami pustymi `diff`.
- Nie zakładaj, że wejście z potoku jest Turtle, jeśli nie jest.
- Nie ładuj wielomilionowych grafów bez pomiaru pamięci.
- Nie polegaj na `rdfpipe` jako bazie trójek.

## 19. Pomiary

Sprawdzone 01.10.2026 i wcześniej:

| Element | Wynik |
|---|---|
| `rdfpipe -i turtle -o json-ld` i `-o nt` ontologii testowej | poprawna zamiana 8 trójek |
| `rdfpipe -o nt g.ttl` | 22 trójki |
| 200 000 trójek, N-Triples na Turtle | 6,1 s, 329 MB |
| `rdfgraphisomorphism` dwóch plików po 200 000 trójek | 13,4 s, 528 MB |

## 20. Łączenie z innymi programami

- `sparqlquery`: zapytania SPARQL do plików RDF.
- `rdf2dot`, `rdfs2dot`: rysunki grafów i schematów (z Graphviz `dot`).
- `rdfgraphisomorphism`: kontrola konwersji bez straty.
- `jq`: obróbka JSON-LD i wyników SPARQL w JSON.
- `extruct`: dane strukturalne ze stron WWW.
- `csv2rdf`: CSV na RDF według CSVW.

## 20a. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Przekonwertuj Turtle na JSON-LD” | `rdfpipe -i turtle -o json-ld dane.ttl`, kontrola izomorfizmem |
| „Sprawdź, czy plik RDF jest poprawny” | `rdfpipe --no-out plik`, kod wyjścia |
| „Zamień RDF/XML na Turtle z czytelnymi prefiksami” | `rdfpipe -i xml -o turtle --ns=ex=IRI plik.rdf` |
| „Przygotuj plik do porównania w git” | `-o nt` i `LC_ALL=C sort` albo `-o longturtle` |
| „Wyciągnij z grafów nazwanych czwórki” | `rdfpipe -o nquads zb.trig` |
| „Czy po konwersji nic nie zginęło” | oba pliki jako `nt`, `rdfgraphisomorphism --format=nt` |

Po każdym zleceniu zapisz w raporcie: pliki, formaty, liczbę trójek i wynik kontroli bez straty.

## 20b. Kontrola jakości zbioru RDF

1. Składnia: `rdfpipe --no-out` dla każdego pliku.
2. Liczba trójek: `rdfpipe -o nt plik | wc -l`.
3. Konwersja bez straty: izomorfizm oryginału i wyniku.
4. Typy literałów: liczby i daty z typami `xsd:`, inaczej filtry porównują napisy.
5. Język literałów: `"Anna"@pl` to nie to samo co `"Anna"`.
6. IRI: spójnie `http` albo `https`, ukośnik na końcu zgodny w całym zbiorze.
7. Węzły puste: obecność nie jest błędem, ale utrudnia porównania tekstowe.

## 20c. Zasady pracy z IRI i literałami

- `http://schema.org/` i `https://schema.org/` to dwa różne zbiory IRI. W danych strukturalnych stron dobierz
  taki, jaki wskazuje kontekst JSON-LD, i używaj go w zapytaniach.
- Literał z językiem (`"Anna"@pl`) i bez (`"Anna"`) to różne wartości. Porównania w zapytaniach wykonuj na
  `str(?x)`, jeśli język nie ma znaczenia.
- Liczby zapisuj z typem (`"34"^^xsd:integer`), żeby filtry porównywały je jako liczby.
- Węzły puste nie mają stałych nazw: nie polegaj na etykietach `_:b0` między plikami.

## 20d. Dane osobowe w zbiorach RDF

Zbiory RDF z danymi osób (imiona, wiek, adresy) są danymi osobowymi. Przed publikacją lub przekazaniem dalej
sprawdź podstawę prawną i zakres. Plik próbny `assets/g.ttl` zawiera wyłącznie dane wymyślone do ćwiczeń.

## 20e. Kolejność pracy ze zbiorem RDF od początku

1. Ustal format źródłowy i docelowy.
2. Sprawdź składnię źródła (`--no-out`).
3. Skonwertuj do formatu docelowego, stderr osobno.
4. Porównaj izomorfizmem z oryginałem.
5. Zapisz liczby trójek przed i po.
6. Przekaż plik razem z krótką notatką o formacie i prefiksach.

## 21. Licencja programu

`rdfpipe` jako część rdflib: BSD-3-Clause, bez ograniczeń użycia komercyjnego. Dane RDF mają własne licencje
(Wikidata CC0, DBpedia CC BY-SA); sprawdź je przed publikacją połączonych zbiorów.

## 22. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/formaty-i-parametry.md` | gdy dobierasz format, `rdfpipe` zgłasza błąd formatu, dane przychodzą z potoku albo plik ma być tylko sprawdzony |
| `references/potoki-json-ld-i-duze-pliki.md` | gdy analizujesz graf narzędziami tekstowymi, pracujesz z JSON-LD lub grafami nazwanymi albo plik jest duży |
| `assets/g.ttl` | gdy potrzebujesz małego pliku RDF do próby (przepisy 2 do 7) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfpipe` · danaco-id-0207 · plik `SKILL.md`
