---
name: rdfs2dot
description: "rdfs2dot (rdflib 7.6): rysuje schemat RDFS lub OWL, czyli klasy, podklasy oraz właściwości z dziedziną i zakresem, jako diagram w języku DOT dla Graphviza; czyta pliki albo standardowe wejście, format wejścia wskazuje opcja f. OBOWIĄZKOWO użyj, gdy trzeba narysować diagram klas ontologii RDFS lub OWL albo pokazać schemat słownika RDF jako obrazek, zwykle w potoku z poleceniem dot. Program pomija instancje; do diagramu wszystkich trójek służy rdf2dot, do diagramów pisanych ręcznie d2 lub mermaid. Komunikaty wczytywania idą na stderr, więc do pliku DOT kieruj tylko standardowe wyjście."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rdfs2dot (rdflib): BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0208
  program: rdfs2dot
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6"
---

# rdfs2dot

Skill opisuje polecenie `rdfs2dot` z biblioteki rdflib 7.6, dostępne na serwerze danaco-nexus. Program zamienia
schemat zapisany w RDFS lub OWL na diagram w języku DOT, który Graphviz (`dot`) rysuje jako obraz.

## Do czego służy

`rdfs2dot` czyta graf RDF i przedstawia jego warstwę schematu: klasy, hierarchię podklas oraz właściwości z ich
dziedziną i zakresem. Wynikiem jest tekst w języku DOT na standardowym wyjściu. Zamiana na obraz (SVG, PNG, PDF)
odbywa się poleceniem `dot`.

Najważniejsze cechy:

- czyta pliki RDF albo standardowe wejście,
- format wejścia wskazuje opcja `-f` (na przykład `turtle`, `json-ld`),
- rysuje klasy `rdfs:Class` i `owl:Class`, podklasy, dziedziny i zakresy właściwości,
- pomija instancje (egzemplarze klas),
- działa na CPU, bez sieci, i niczego nie zapisuje poza wynikiem na standardowym wyjściu.

Pomiar: `rdfs2dot -f turtle a.ttl 2>/dev/null > s.dot && dot -Tsvg s.dot` dał SVG schematu klas `Krzeslo` i
`Mebel`.

## Kiedy użyć, a kiedy innego programu

| Zadanie | Program | Uwaga |
|---|---|---|
| diagram klas ontologii RDFS lub OWL | `rdfs2dot` | z poleceniem `dot` |
| schemat słownika RDF jako obrazek | `rdfs2dot` | |
| diagram wszystkich trójek, także instancji | `rdf2dot` | cały graf |
| diagram pisany ręcznie | `d2` lub `mermaid` | |
| zapytanie o klasy i właściwości | `sparqlquery` | tabela zamiast obrazu |
| zamiana formatu pliku RDF | `rdfpipe` | |
| sprawdzenie, że dwa pliki to ten sam graf | `rdfgraphisomorphism` | |

Zasada rozstrzygania: jeśli ma powstać obraz schematu (klasy i właściwości), użyj `rdfs2dot`. Jeśli ma powstać
obraz danych z instancjami, użyj `rdf2dot`.

### Czego rdfs2dot nie robi

- Nie rysuje instancji ani wartości literałów.
- Nie wnioskuje brakujących relacji.
- Nie tworzy obrazu; wynik to DOT, a obraz powstaje w `dot`.
- Nie rozpoznaje długich opcji: `--help` kończy się wyjątkiem `GetoptError`, pomoc wywołuje `-h`.

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `rdfs2dot` |
| Ścieżka | `/danaco-nexus/danaco-programs/bin/rdfs2dot` |
| Środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko` (rdflib 7.6 jako zależność) |
| Rysowanie | `dot` (Graphviz) w PATH |
| Serwer | danaco-nexus (programy Danaco działają wyłącznie tu) |
| Test działania | schemat z JSON-LD ze standardowego wejścia |

Polecenie pochodzi z zależności środowiska głosu: działa, ale może zniknąć albo zmienić wersję przy przebudowie
tego środowiska. `/danaco-nexus/danaco-programs` jest szafką tylko do odczytu; wyniki zapisuj w katalogu projektu lub w
`$TMPDIR`.

## Zasady uruchamiania

1. **Tylko stdout do pliku DOT.** Komunikaty wczytywania idą na stderr i psują plik, jeśli trafią do niego.
2. **Format jawnie.** Podawaj `-f`, zwłaszcza dla danych ze standardowego wejścia (domyślnie zakładany jest Turtle).
3. **Pomoc przez `-h`.** `--help` kończy się błędem.
4. **Schemat, nie dane.** Instancje nie pojawią się na diagramie.
5. **Zawężaj duże ontologie.** Setki klas dają nieczytelny rysunek i wolne liczenie `dot`.
6. **Obraz przez dot.** SVG do dokumentacji, PNG do prezentacji, PDF do druku.

## Wywołanie wzorcowe

```bash
rdfs2dot -f turtle ontologia.ttl 2>/dev/null | dot -Tsvg -o ontologia.svg
```

## Opcje

| Element | Znaczenie |
|---|---|
| plik | wejście RDF; bez pliku program czyta standardowe wejście |
| `-f FORMAT` | format wejścia |
| `-h` | pomoc |

Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy programu (`rdfs2dot -h`). Zakres diagramu:
`references/zakres-diagramu.md`. Wywołania, stderr i rysowanie: `references/dot-i-wywolania.md`.

## Przepisy

Przepisy uruchamiane używają pliku `assets/g.ttl` (schemat z klasami `Osoba` i `Pracownik`, właściwością
`pracujeW` oraz instancjami `anna`, `jan`, `danaco`) albo tworzą dane same.

### Przepis 1: schemat z JSON-LD ze standardowego wejścia

```bash przepis
printf '{"@id":"urn:a","urn:b":{"@id":"urn:c"}}' | rdfs2dot -f json-ld 2>/dev/null | grep -o 'digraph' | sort -u
# oczekiwane: digraph
```

### Przepis 2: klasy w diagramie schematu

```bash przepis
rdfs2dot -f turtle "$SKILL_DIR/assets/g.ttl" 2>/dev/null | grep -o 'Osoba' | sort -u
# oczekiwane: Osoba
```

### Przepis 3: podklasa w diagramie

```bash przepis
rdfs2dot -f turtle "$SKILL_DIR/assets/g.ttl" 2>/dev/null | grep -o 'Pracownik' | sort -u
# oczekiwane: Pracownik
```

### Przepis 4: instancje są pomijane

Instancja `anna` nie jest klasą ani właściwością, więc nie trafia do diagramu schematu. Liczba wystąpień to 0.

```bash przepis
rdfs2dot -f turtle "$SKILL_DIR/assets/g.ttl" 2>/dev/null | grep -c 'anna' || true
# oczekiwane: 0
```

### Przepis 5: obraz SVG z diagramu

```bash przepis
rdfs2dot -f turtle "$SKILL_DIR/assets/g.ttl" 2>/dev/null > schemat.dot
dot -Tsvg schemat.dot -o schemat.svg
test -s schemat.svg && echo svg-utworzony
# oczekiwane: svg-utworzony
```

### Przepis 6: uszkodzony plik DOT, gdy stderr trafia do pliku

Przekierowanie obu strumieni do pliku dopisuje komunikaty wczytywania na początku pliku DOT.

```bash przepis
rdfs2dot -f turtle "$SKILL_DIR/assets/g.ttl" > zepsuty.dot 2>&1
dot -Tsvg zepsuty.dot 2>&1 | grep -o 'syntax error' | sort -u
# oczekiwane: syntax error
```

### Przepis 7: obraz PNG ontologii klienta

```bash przepis-bez-uruchomienia
# powód: wymaga pliku ontologia-klienta.ttl z ontologią klienta w katalogu projektu
rdfs2dot -f turtle ontologia-klienta.ttl 2>/dev/null | dot -Tpng -o ontologia-klienta.png
```

### Przepis 8: schemat z pliku RDF/XML

```bash przepis-bez-uruchomienia
# powód: wymaga pliku ontologia.owl w formacie RDF/XML w katalogu projektu
rdfs2dot -f xml ontologia.owl 2>/dev/null | dot -Tsvg -o ontologia.svg
```

## Scenariusze zleceń

### A. Diagram klas ontologii do dokumentacji

1. Ustal format pliku ontologii (`.ttl`, `.owl`, `.jsonld`).
2. Uruchom `rdfs2dot -f FORMAT plik 2>/dev/null > schemat.dot`.
3. Wyrenderuj `dot -Tsvg schemat.dot -o schemat.svg`.
4. Obejrzyj obraz: klasy, hierarchia podklas, właściwości z dziedziną i zakresem.
5. Dołącz SVG do dokumentacji projektu.

### B. Brakuje elementów na diagramie

1. Sprawdź, czy klasy są zadeklarowane jawnie (`a owl:Class` lub `a rdfs:Class`).
2. Sprawdź, czy właściwości mają `rdfs:domain` i `rdfs:range`.
3. Instancji nie szukaj; użyj `rdf2dot`, jeśli mają być widoczne.

### C. Duża ontologia

1. Wybierz fragment zapytaniem CONSTRUCT (`sparqlquery -f turtle ...`).
2. Zapisz fragment do pliku i narysuj osobno.
3. Powtórz dla pozostałych gałęzi.

### D. Plik DOT jest uszkodzony

1. Sprawdź, czy stderr nie trafił do pliku.
2. Uruchom ponownie z `2>/dev/null` i zapisem samego stdout.
3. Potwierdź, że plik zaczyna się od `digraph`.

### E. Dane w JSON-LD

1. Podaj `-f json-ld` także dla danych ze standardowego wejścia.
2. Sprawdź, czy kontekst JSON-LD nadaje klasom i właściwościom poprawne IRI.

## Najczęstsze pułapki

1. **Stderr w pliku DOT.** Komunikaty „Loading ...” psują składnię.
2. **Brak instancji.** To zachowanie programu; użyj `rdf2dot`.
3. **`--help`.** Kończy się wyjątkiem `GetoptError`; używaj `-h`.
4. **Format ze standardowego wejścia.** Domyślnie Turtle; dla innych podaj `-f`.
5. **Klasy bez deklaracji.** Zasób niezadeklarowany jako klasa nie trafi na diagram.
6. **Właściwości bez dziedziny i zakresu.** Nie mają krawędzi.
7. **Duże ontologie.** Nieczytelny obraz i długie liczenie `dot`.
8. **Zależność od środowiska głosu.** Polecenie może zniknąć przy jego przebudowie.
9. **Zapis w złym miejscu.** Wyniki w katalogu projektu lub `$TMPDIR`.
10. **Brak kontroli obrazu.** Zawsze obejrzyj wynik, zanim trafi do dokumentacji.

## Tablica objawów i napraw

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `dot: syntax error in line 1 near 'Loading'` | stderr w pliku DOT | zapis samego stdout, `2>/dev/null` |
| `GetoptError` | użyto `--help` | użyj `-h` |
| diagram pusty lub bez klas | brak deklaracji klas w grafie | zadeklaruj `a owl:Class` lub `a rdfs:Class` |
| brak instancji na diagramie | program rysuje tylko schemat | `rdf2dot` |
| błąd formatu wejścia | zły lub nierozpoznany format | podaj `-f` |
| `dot` liczy bardzo długo | zbyt duży graf | zawęź ontologię |
| polecenie nie istnieje | środowisko głosu przebudowane | zgłoś brak, użyj `rdfpipe` i `sparqlquery` |
| obraz nieczytelny | zbyt wiele węzłów | podziel diagram |

## Weryfikacja wyniku

1. Plik DOT zaczyna się od `digraph`.
2. Plik DOT zawiera oczekiwane klasy (wyszukaj nazwy poleceniem `grep`).
3. `dot` kończy się kodem 0 i tworzy niepusty plik.
4. Obraz pokazuje hierarchię podklas i właściwości z dziedziną i zakresem.
5. Brak instancji jest zgodny z zakresem programu.
6. Plik DOT i obraz zapisano w katalogu projektu.

## Łączenie z innymi programami

1. `rdfpipe` zamienia plik na format rozpoznawany przez `rdfs2dot`.
2. `sparqlquery` wybiera fragment ontologii i sprawdza kompletność schematu.
3. `dot` zamienia DOT na SVG, PNG lub PDF.
4. `rdf2dot` rysuje cały graf z instancjami.
5. `rdfgraphisomorphism` potwierdza, że konwersja formatu nie zmieniła grafu.

## Listy kontrolne

### Przed uruchomieniem

- [ ] Format pliku znany; podano `-f`, jeśli potrzeba.
- [ ] Klasy zadeklarowane jawnie, właściwości mają dziedzinę i zakres.
- [ ] Do pliku DOT trafi tylko stdout.
- [ ] Ontologia nie jest zbyt duża do jednego rysunku.

### Po uruchomieniu

- [ ] Plik DOT zaczyna się od `digraph`.
- [ ] Obraz powstał i jest niepusty.
- [ ] Klasy i podklasy widoczne na obrazie.
- [ ] Wynik zapisany w katalogu projektu.

## Wzór raportu

| Pole | Treść |
|---|---|
| Plik wejściowy | nazwa, format, liczba klas |
| Polecenie | `rdfs2dot` z opcjami i `dot` z formatem obrazu |
| Wynik | pliki DOT i obrazu |
| Weryfikacja | początek pliku DOT, obecność klas, rozmiar obrazu |
| Ograniczenia | pominięte instancje, pominięte elementy OWL |

## Odczyt diagramu dla przykładowego schematu

Dla pliku `assets/g.ttl` diagram przedstawia dwie klasy i jedną właściwość między nimi:

1. Klasa `Osoba` jest korzeniem hierarchii.
2. Klasa `Pracownik` jest podklasą klasy `Osoba` (krawędź podklasy).
3. Właściwość `pracujeW` ma dziedzinę `Pracownik` i zakres `Firma`, więc łączy te klasy krawędzią z etykietą
   `pracujeW`.
4. Właściwość `imie` ma dziedzinę `Osoba`, ale nie ma zakresu, więc nie ma dokąd poprowadzić krawędzi.
5. Instancje `anna`, `jan` i `danaco` nie występują.

Odczyt diagramu zawsze zestawiaj z deklaracjami w pliku: elementu, którego nie zadeklarowano, na diagramie nie ma.

## Anatomia pliku DOT

Wynik programu jest tekstem w języku DOT. Podstawowe elementy:

| Element | Znaczenie |
|---|---|
| `digraph` | graf skierowany; nagłówek pliku |
| węzeł | klasa, z etykietą nazwy |
| krawędź `->` | relacja podklasy albo właściwość między klasami |
| atrybuty w nawiasach kwadratowych | etykiety, kształty, kolory |

Plik DOT można czytać i porównywać jak zwykły tekst, więc nadaje się do przechowywania w repozytorium projektu
obok obrazu. Zmiana schematu pokaże się jako zmiana w pliku DOT.

## Układ i czytelność

Układem steruje `dot`, nie `rdfs2dot`. Najczęściej używane ustawienia:

| Cel | Ustawienie |
|---|---|
| układ poziomy zamiast pionowego | opcja `dot -Grankdir=LR` |
| obraz wektorowy do dokumentacji | `dot -Tsvg` |
| obraz rastrowy do prezentacji | `dot -Tpng` |
| plik do druku | `dot -Tpdf` |

Zasady czytelności:

1. Do kilkunastu klas jeden diagram w zupełności wystarcza.
2. Przy kilkudziesięciu klasach rozdziel ontologię na gałęzie i narysuj osobne diagramy.
3. Przy setkach klas diagram nie nadaje się do czytania; użyj zapytań `sparqlquery` i tabel.
4. Po wyrenderowaniu obejrzyj obraz w docelowym rozmiarze, nie tylko w oknie podglądu.

## Przygotowanie ontologii pod diagram

Aby diagram był kompletny, schemat powinien deklarować:

```turtle
@prefix ex: <http://przyklad.pl/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
ex:Osoba a owl:Class .
ex:Pracownik a owl:Class ; rdfs:subClassOf ex:Osoba .
ex:pracujeW a owl:ObjectProperty ; rdfs:domain ex:Pracownik ; rdfs:range ex:Firma .
```

Zasady:

- każda klasa ma jawną deklarację typu (`owl:Class` lub `rdfs:Class`),
- relacje dziedziczenia zapisuj przez `rdfs:subClassOf`,
- właściwości obiektowe mają `rdfs:domain` i `rdfs:range`,
- klasy używane tylko jako zakres warto zadeklarować, żeby były węzłami,
- etykiety `rdfs:label` w kilku językach pomagają w dokumentacji, ale nie zmieniają struktury diagramu.

## Typowe wzorce modelowania na diagramie

| Wzorzec | Zapis | Jak wygląda |
|---|---|---|
| hierarchia klas | `rdfs:subClassOf` | krawędź podklasy do nadklasy |
| właściwość obiektowa | domena i zakres | krawędź z etykietą między dwiema klasami |
| właściwość danych | domena bez klasy zakresu | zwykle bez krawędzi |
| klasa osamotniona | tylko deklaracja typu | pojedynczy węzeł |

Jeśli diagram wygląda inaczej niż oczekiwano, najczęstszą przyczyną jest brak deklaracji domeny lub zakresu albo
zapis typu klasy innym słownikiem, którego program nie rozpoznaje.

## Praca z dokumentacją

1. Zapisz plik DOT i obraz w katalogu dokumentacji projektu i dopisz je do wykazu `README.md` katalogu.
2. Podpisz obraz w dokumentacji: jaki plik ontologii go wygenerował i kiedy.
3. Po każdej zmianie ontologii wygeneruj diagram ponownie, żeby dokumentacja nie rozjechała się ze schematem.
4. SVG osadzaj w stronach internetowych, a PNG w prezentacjach; PDF dołączaj do dokumentów drukowanych.

## Ilustracja skryptu do odświeżania diagramów

Poniższy blok jest ilustracją i nie jest uruchamiany przez test paczki. Pokazuje odświeżenie diagramu po zmianie
ontologii:

```bash
for plik in ontologie/*.ttl; do
  nazwa=$(basename "$plik" .ttl)
  rdfs2dot -f turtle "$plik" 2>/dev/null > "diagramy/$nazwa.dot"
  dot -Tsvg "diagramy/$nazwa.dot" -o "diagramy/$nazwa.svg"
done
```

Katalogi `ontologie` i `diagramy` ustaw zgodnie ze strukturą projektu. Skrypt zapisuje tylko stdout programu do
pliku DOT, więc stderr nie psuje składni.

## Kontrola kompletności schematu zapytaniami

Przed rysowaniem warto sprawdzić, czy schemat nie ma luk, które odbiją się na diagramie. Zapytania wykonuje
`sparqlquery`:

| Pytanie | Zapytanie |
|---|---|
| właściwości obiektowe bez dziedziny | `SELECT ?p WHERE { ?p a owl:ObjectProperty FILTER NOT EXISTS { ?p rdfs:domain ?d } }` |
| właściwości obiektowe bez zakresu | `SELECT ?p WHERE { ?p a owl:ObjectProperty FILTER NOT EXISTS { ?p rdfs:range ?r } }` |
| klasy bez etykiety | `SELECT ?k WHERE { ?k a owl:Class FILTER NOT EXISTS { ?k rdfs:label ?l } }` |
| liczba klas | `SELECT (COUNT(?k) AS ?n) WHERE { ?k a owl:Class }` |
| klasy bez nadklasy | `SELECT ?k WHERE { ?k a owl:Class FILTER NOT EXISTS { ?k rdfs:subClassOf ?n } }` |

Zapytania wymagają deklaracji prefiksów `owl:` i `rdfs:` albo ich obecności w pliku Turtle. Wyniki traktuj jako
listę do uzupełnienia w ontologii, nie jako błędy programu.

## Kolejność działań w skrócie

1. Ustal plik ontologii i jego format.
2. Sprawdź, czy klasy i właściwości mają potrzebne deklaracje.
3. Uruchom `rdfs2dot -f FORMAT plik 2>/dev/null > schemat.dot`.
4. Sprawdź początek pliku DOT i obecność oczekiwanych klas.
5. Wyrenderuj obraz poleceniem `dot` i obejrzyj go.
6. Zapisz pliki w katalogu projektu i opisz je w raporcie.

## Rozstrzyganie niejasności w zleceniu

- „Narysuj ontologię”: ustal, czy chodzi o schemat (klasy i właściwości, `rdfs2dot`), czy o dane z instancjami
  (`rdf2dot`).
- „Pokaż strukturę danych”: zwykle schemat klas; zapytaj, jeśli ma zawierać instancje.
- „Zrób diagram do dokumentacji”: SVG; sprawdź czytelność przy rozmiarze docelowym.
- „Ontologia jest ogromna”: podziel na gałęzie i narysuj osobne diagramy.
- „Plik w nietypowym formacie”: zamień przez `rdfpipe` lub podaj `-f`.

## Najczęstsze pytania

**Dlaczego nie widzę osób, tylko klasy?**
`rdfs2dot` rysuje schemat. Instancje (na przykład osoby) pokazuje `rdf2dot`.

**Czy mogę podać plik JSON-LD?**
Tak, z opcją `-f json-ld`.

**Dlaczego dot zgłasza błąd składni?**
Do pliku DOT trafił stderr. Zapisz tylko stdout.

**Czy program zapisuje coś na dysku?**
Nie, poza wynikiem na standardowym wyjściu.

**Czym narysować diagram ręcznie?**
`d2` albo `mermaid`.

## Słownik pojęć

- **RDFS:** słownik schematu RDF (klasy, podklasy, dziedziny, zakresy).
- **OWL:** język ontologii oparty na RDF.
- **Klasa:** zbiór zasobów tego samego rodzaju.
- **Dziedzina i zakres:** klasy, między którymi łączy właściwość.
- **Instancja:** egzemplarz klasy.
- **DOT:** język opisu grafów używany przez Graphviz.
- **Graphviz:** pakiet rysujący grafy; polecenie `dot`.

## Granice zastosowania

`rdfs2dot` przedstawia to, co jest zadeklarowane w grafie, i nie ocenia poprawności ontologii. Diagram jest
tak kompletny, jak deklaracje klas, dziedzin i zakresów. Jeżeli zlecenie wymaga weryfikacji spójności ontologii,
zgłoś zamawiającemu, że ten program jej nie wykonuje, a zapytania `sparqlquery` pozwalają jedynie sprawdzić
kompletność deklaracji.

## Pliki paczki

- `references/zakres-diagramu.md`: sięgnij po nią, gdy na diagramie czegoś brakuje, wybierasz między `rdfs2dot` i
  `rdf2dot` albo tłumaczysz zamawiającemu, co przedstawia schemat.
- `references/dot-i-wywolania.md`: sięgnij po nią, gdy układasz wywołanie, plik DOT jest uszkodzony, potrzebny
  jest obraz SVG, PNG lub PDF albo ontologia jest zbyt duża.
- `assets/g.ttl`: użyj go jako przykładowego schematu (klasy `Osoba` i `Pracownik`, właściwość `pracujeW`) do
  prób i przepisów.

## Licencja programu

rdflib jest wydawany na licencji BSD-3-Clause, bez ograniczeń użycia komercyjnego. Graphviz (`dot`), używany do
rysunków, jest na licencji EPL-1.0.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfs2dot` · danaco-id-0208 · plik `SKILL.md`
