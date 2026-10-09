---
name: rdf2dot
description: "rdf2dot (rdflib 7.6) rysuje graf RDF (Turtle, N-Triples, RDF/XML, JSON-LD) jako diagram w języku DOT, który renderuje Graphviz (dot) do SVG, PNG lub PDF; czyta pliki albo standardowe wejście, format wejścia podaje opcja -f. Sięgaj po ten skill przy zleceniach: zrób wizualizację grafu RDF, narysuj graf wiedzy z pliku Turtle do PNG, pokaż dane strukturalne jako diagram, zawęź duży graf do czytelnego fragmentu, napraw błąd składni w pliku dot. Diagram samego schematu klas i właściwości to rdfs2dot, konwersja formatów RDF to rdfpipe, zapytania SPARQL i wycinanie fragmentów to sparqlquery."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rdf2dot (rdflib): BSD-3-Clause; Graphviz: EPL-1.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0205
  program: rdf2dot
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6"
---

# rdf2dot

Skill programu `rdf2dot`: rysunki grafów RDF przez Graphviz. Ten plik jest rdzeniem i mapą paczki; szczegóły
tematyczne leżą w plikach `references/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `rdf2dot`

`rdf2dot` (część rdflib 7.6, w środowisku głosu) czyta graf RDF i wypisuje diagram w języku DOT na standardowe
wyjście. Węzły to zasoby i literały, a krawędzie to właściwości z etykietą. Rysunek powstaje po renderze
programem `dot` z pakietu Graphviz.

Co robi `rdf2dot`:

- zamienia graf RDF (plik albo standardowe wejście) na diagram DOT,
- czyta Turtle, N-Triples, RDF/XML i JSON-LD,
- współpracuje z `dot` (SVG, PNG, PDF).

Czego `rdf2dot` nie robi:

- nie rysuje samego schematu klas i właściwości (to `rdfs2dot`),
- nie konwertuje formatów RDF (to `rdfpipe`),
- nie wybiera fragmentu grafu (to zapytanie `CONSTRUCT` w `sparqlquery`),
- nie renderuje obrazu: bez `dot` powstaje tylko tekst DOT.

## 2. Kiedy użyć `rdf2dot`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| wizualizacja grafu RDF jako diagram | `rdf2dot` i `dot` |
| graf wiedzy z pliku Turtle do PNG | `rdf2dot -f turtle graf.ttl \| dot -Tpng -o graf.png` |
| diagram schematu klas i właściwości | `rdfs2dot` |
| konwersja formatów RDF | `rdfpipe` |
| zapytania SPARQL, wycinanie fragmentów grafu | `sparqlquery` |
| graf ogólny bez semantyki RDF | `dot` bezpośrednio, `networkx` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `rdf2dot` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/rdf2dot` |
| środowisko | `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/` (rdflib przyszedł tam jako zależność) |
| wersja | rdflib 7.6 |
| render | `dot` (Graphviz) w `PATH` |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `dot`, `rdfs2dot`, `rdfpipe`, `sparqlquery` |

Gdzie działa:

- na `danaco-nexus` polecenie `rdf2dot` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Uwaga katalogowa: polecenie przyszło jako zależność środowiska głosu. Działa, ale może zniknąć albo zmienić
wersję przy przebudowie tego środowiska. Rdflib w środowisku `python-web` obsługuje własne skrypty.

## 4. Składnia

```bash
rdf2dot [-f FORMAT] [PLIK | -]
rdf2dot -f turtle graf.ttl | dot -Tpng -o graf.png
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `-f FORMAT` | format wejścia: `turtle`, `nt`, `xml`, `json-ld` i inne |
| `-h` | pomoc (długie `--help` kończy się błędem `GetoptError`) |
| `-` | standardowe wejście |

Rysowanie, formaty, render i wydajność: `references/rysowanie-grafow.md`. Zawężanie dużych grafów:
`references/zawezanie-grafu.md`.

## 5. Zasady działania

1. Bez `-f` format jest zgadywany z rozszerzenia pliku; dla standardowego wejścia zakładany jest Turtle.
2. JSON-LD lub RDF/XML z potoku wymaga `-f json-ld` albo `-f xml`, inaczej `ParserError`.
3. Komunikaty „Loading ... as turtle” idą na stderr. Przekierowanie `2>&1` do pliku `.dot` psuje go (błąd
   składni w `dot`). Do pliku kieruj tylko stdout.
4. Duże grafy dają nieczytelny diagram. Najpierw zawęź graf zapytaniem `CONSTRUCT` w `sparqlquery`.
5. Czas rysowania rośnie z liczbą węzłów: setki węzłów to minuty pracy `dot`.
6. Rysunek dołączaj do dokumentacji razem z zapytaniem, które wybrało fragment.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Plik
`assets/g.ttl` zawiera małą ontologię (22 trójki): klasy `Osoba` i `Pracownik`, osoby `anna` i `jan`, firmę
`danaco` z adresem w węźle pustym.

### Przepis 1: DOT z JSON-LD z potoku

```bash przepis
printf '{"@id":"urn:a","urn:b":{"@id":"urn:c"}}' | rdf2dot -f json-ld 2>/dev/null | grep -o digraph | head -1
# oczekiwane: digraph
```

### Przepis 2: rysunek SVG

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdf2dot g.ttl 2>/dev/null | dot -Tsvg > graf.svg
test -s graf.svg && echo svg-utworzony
# oczekiwane: svg-utworzony
```

### Przepis 3: rysunek PNG z jawnym formatem

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdf2dot -f turtle g.ttl 2>/dev/null | dot -Tpng -o graf.png
test -s graf.png && echo png-utworzony
# oczekiwane: png-utworzony
```

### Przepis 4: format wejścia przy mylącym rozszerzeniu

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe -o nt g.ttl 2>/dev/null > g.dane
rdf2dot -f nt g.dane 2>/dev/null | grep -o digraph | head -1
# oczekiwane: digraph
```

### Przepis 5: stderr w pliku DOT psuje plik

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdf2dot g.ttl > zle.dot 2>&1
dot -Tsvg zle.dot > /dev/null 2>&1 || echo dot-odrzucil-zepsuty-plik
rdf2dot g.ttl 2>/dev/null > dobre.dot
dot -Tsvg dobre.dot > /dev/null 2>&1 && echo dot-przyjal-poprawny-plik
# oczekiwane: dot-odrzucil-zepsuty-plik
# oczekiwane: dot-przyjal-poprawny-plik
```

### Przepis 6: rysunek fragmentu grafu

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
sparqlquery -f turtle -q 'PREFIX ex: <http://przyklad.pl/>
CONSTRUCT { ?k ex:imie ?i } WHERE { ?k ex:imie ?i }' g.ttl 2>/dev/null > fragment.ttl
rdf2dot fragment.ttl 2>/dev/null | dot -Tsvg > fragment.svg
test -s fragment.svg && echo fragment-narysowany
# oczekiwane: fragment-narysowany
```

### Przepis 7: graf z adresu URL

```bash przepis-bez-uruchomienia
# powód: wymaga dostępu do sieci i adresu źródłowego; w piaskownicy sieć idzie przez pośrednika
rdf2dot -f turtle https://przyklad.pl/graf.ttl 2>/dev/null | dot -Tsvg > graf.svg
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `dot` zgłasza błąd składni | `2>&1` do pliku `.dot` | kieruj do pliku tylko stdout |
| `ParserError` | JSON-LD lub RDF/XML z potoku bez `-f` | `-f json-ld` albo `-f xml` |
| `GetoptError` przy `--help` | brak długiej opcji | `rdf2dot -h` |
| nieczytelny rysunek | zbyt duży graf | zawęź `CONSTRUCT`-em |
| `Could not guess RDF format` | nietypowe rozszerzenie | `-f FORMAT` |
| `dot` liczy minuty | setki węzłów | zawęź graf |
| brak instancji na rysunku schematu | `rdfs2dot` pomija instancje | `rdf2dot` dla danych |
| polecenie zniknęło po przebudowie środowiska | zależność środowiska głosu | środowisko `python-web` |

## 8. Weryfikacja wyniku

1. `rdf2dot` zwraca tekst zaczynający się od `digraph`.
2. Plik DOT jest przyjmowany przez `dot` bez błędu.
3. Plik rysunku niepusty: `test -s graf.svg`.
4. Rysunek czytelny: liczba węzłów rzędu kilkudziesięciu.
5. Rysunek zawiera oczekiwane węzły i etykiety krawędzi (oględziny SVG lub PNG).
6. Zapytanie wybierające fragment zapisane razem z rysunkiem.

## 9. Scenariusze zleceń

### Scenariusz A: graf wiedzy z Turtle do PNG

1. `rdf2dot -f turtle graf.ttl 2>/dev/null | dot -Tpng -o graf.png`.
2. Sprawdź liczbę trójek (`rdfpipe -o nt graf.ttl | wc -l`); przy większej liczbie zawęź graf.

### Scenariusz B: fragment dużego grafu

1. Napisz zapytanie `CONSTRUCT` albo `DESCRIBE` dla interesującego fragmentu.
2. `sparqlquery -f turtle -q ... plik > fragment.ttl`.
3. Narysuj fragment i dołącz zapytanie do dokumentacji.

### Scenariusz C: dane z potoku

1. Podaj format: `-f json-ld` albo `-f xml`.
2. Stderr osobno: `2>/dev/null`.

### Scenariusz D: schemat zamiast danych

1. Użyj `rdfs2dot`.
2. Rysunek pokaże klasy, podklasy i właściwości z dziedziną.

## 10. Lista kontrolna

Przed rysunkiem:

- [ ] format wejścia znany (rozszerzenie lub `-f`),
- [ ] liczba trójek sprawdzona, graf zawężony, jeśli duży,
- [ ] stderr oddzielony od pliku DOT,
- [ ] format rysunku dobrany (SVG, PNG, PDF).

Po rysunku:

- [ ] plik rysunku niepusty,
- [ ] rysunek czytelny,
- [ ] zapytanie wybierające fragment zapisane.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| DOT | język opisu grafów używany przez Graphviz |
| `dot` | program Graphviz renderujący DOT do obrazu |
| trójka | podmiot, orzeczenie, obiekt |
| węzeł pusty | zasób bez własnego IRI |
| `CONSTRUCT` | zapytanie SPARQL zwracające nowy graf |
| `DESCRIBE` | zapytanie SPARQL zwracające opis zasobu |
| schemat | klasy i właściwości, rysowane przez `rdfs2dot` |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| tekst DOT z pliku | `rdf2dot g.ttl 2>/dev/null` |
| SVG | `rdf2dot g.ttl 2>/dev/null \| dot -Tsvg > graf.svg` |
| PNG | `rdf2dot g.ttl 2>/dev/null \| dot -Tpng -o graf.png` |
| format jawny | `rdf2dot -f nt plik` |
| z potoku | `... \| rdf2dot -f json-ld -` |
| fragment grafu | `sparqlquery -f turtle -q 'CONSTRUCT ...' plik > fragment.ttl` |
| pomoc | `rdf2dot -h` |

## 13. Wzorce wywołań

Graf z pliku do SVG:

```bash
rdf2dot graf.ttl 2>/dev/null | dot -Tsvg > graf.svg
```

Graf z N-Triples o nietypowym rozszerzeniu do PNG:

```bash
rdf2dot -f nt duzy.dane 2>/dev/null | dot -Tpng -o duzy.png
```

DOT z JSON-LD z potoku:

```bash
cat produkt.jsonld | rdf2dot -f json-ld - 2>/dev/null > produkt.dot
```

Render zapisanego DOT do PDF:

```bash
dot -Tpdf produkt.dot -o produkt.pdf
```

Fragment po klasie:

```bash
sparqlquery -f turtle -qf osoby.rq graf.ttl 2>/dev/null > osoby.ttl
rdf2dot osoby.ttl 2>/dev/null | dot -Tsvg > osoby.svg
```

Nazwy plików i formaty zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **`ParserError`.** Podaj `-f FORMAT`, zwłaszcza dla danych z potoku.
2. **Błąd składni w `dot`.** Sprawdź, czy do pliku nie trafił stderr; powtórz z `2>/dev/null`.
3. **Pusty rysunek.** Sprawdź, czy plik wejściowy ma trójki (`rdfpipe -o nt plik | wc -l`).
4. **Rysunek nieczytelny.** Zawęź graf.
5. **`dot` trwa bardzo długo.** Zawęź graf do kilkudziesięciu węzłów.
6. **Brak polecenia po przebudowie środowiska.** Użyj środowiska `python-web` z własnym skryptem.

## 15. Szablon notatki z rysunku

Dla każdego rysunku zapisz w tej samej kolejności:

1. Plik źródłowy i jego format.
2. Liczba trójek przed zawężeniem i po nim.
3. Zapytanie wybierające fragment.
4. Polecenie renderu i format rysunku.
5. Plik wynikowy i jego przeznaczenie.
6. Uwagi o czytelności.

Zasady notatki: liczby podawaj z poleceń kontrolnych, polecenie zapisz dosłownie.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| rysunek do dokumentacji | SVG |
| rysunek do narzędzia, które nie czyta SVG | PNG |
| graf liczy setki węzłów | zawęź `CONSTRUCT`-em |
| ma być pokazany schemat | `rdfs2dot` |
| dane w nietypowym formacie | `-f FORMAT` albo konwersja `rdfpipe` |
| potrzebny podgląd wielu fragmentów | osobne zapytania i osobne rysunki |

## 17. Czego nie robić

- Nie kieruj stderr do pliku DOT.
- Nie rysuj grafów z tysięcy węzłów.
- Nie wywołuj `rdf2dot --help`; użyj `-h`.
- Nie zakładaj, że wejście z potoku jest Turtle, jeśli nie jest.
- Nie zostawiaj plików pośrednich DOT w katalogach poza zadaniem.

## 18. Pomiary

Sprawdzone 01.10.2026:

| Element | Wynik |
|---|---|
| `rdf2dot -f turtle a.ttl 2>/dev/null \| dot -Tpng -o r.png` | PNG grafu utworzony |
| `rdf2dot g.ttl 2>/dev/null \| dot -Tsvg` dla 22 trójek | SVG około 21 KB |
| test z JSON-LD z potoku | wynik zawiera `digraph` |

## 19. Łączenie z innymi programami

- `dot` (Graphviz): render DOT do SVG, PNG, PDF.
- `rdfs2dot`: diagram schematu klas i właściwości.
- `rdfpipe`: konwersja formatów i liczba trójek.
- `sparqlquery`: `CONSTRUCT` i `DESCRIBE` do zawężania grafu.
- `rdfgraphisomorphism`: porównanie grafów.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Narysuj graf z pliku Turtle” | `rdf2dot ... \| dot -Tpng`, kontrola liczby trójek |
| „Pokaż dane strukturalne strony jako diagram” | `rdf2dot -f json-ld`, render SVG |
| „Duży graf jest nieczytelny” | `CONSTRUCT` fragmentu, rysunek fragmentu |
| „Narysuj ontologię” | `rdfs2dot`, render |
| „Dot zgłasza błąd” | sprawdź stderr w pliku DOT, powtórz z `2>/dev/null` |

Po każdym zleceniu zapisz w raporcie: pliki, liczbę trójek, polecenie renderu i uwagi o czytelności.

## 21. Kolejność pracy od początku

1. Ustal format wejścia i liczbę trójek.
2. Zawęź graf do kilkudziesięciu węzłów, jeśli trzeba.
3. `rdf2dot ... 2>/dev/null > plik.dot`.
4. `dot -Tsvg plik.dot > rysunek.svg`.
5. Obejrzyj rysunek i zapisz zapytanie z rysunkiem.

## 21a. Polecenie dot: najważniejsze elementy

| Element | Znaczenie |
|---|---|
| `dot -Tsvg` | wynik SVG na standardowe wyjście |
| `dot -Tpng -o plik.png` | wynik PNG do pliku |
| `dot -Tpdf -o plik.pdf` | wynik PDF do pliku |
| `dot plik.dot` | wejście z pliku DOT |
| kod wyjścia 0 | plik DOT poprawny |
| kod wyjścia niezerowy | błąd składni DOT, najczęściej przez stderr w pliku |

`dot` jest osobnym programem (Graphviz, licencja EPL-1.0). Jego szczegóły opisuje skill programu `dot`.

## 21b. Kontrola jakości rysunku

1. Liczba węzłów rzędu kilkudziesięciu.
2. Etykiety krawędzi są czytelne i nie zlewają się.
3. Wszystkie oczekiwane zasoby są na rysunku.
4. Węzły puste są rozpoznawalne po połączeniach, nie po etykiecie.
5. Rysunek da się odtworzyć: zapisano plik źródłowy, zapytanie i polecenie renderu.
6. Plik rysunku ma rozsądny rozmiar (SVG dla 22 trójek ma około 21 KB).

## 21c. Dokumentowanie rysunku

- Do każdego rysunku dołącz plik źródłowy RDF albo zapytanie, które wybrało fragment.
- Zapisz polecenia `rdf2dot` i `dot` dosłownie.
- Nazwij plik rysunku treścią, a nie numerem wersji (`pracownicy.svg`, nie `graf2.svg`).
- Przy rysunkach do publikacji dodaj podpis i źródło danych oraz licencję danych.

## 21d. Pytania do zleceniodawcy przed rysunkiem

1. Czy rysunek ma pokazać dane czy schemat? (`rdf2dot` czy `rdfs2dot`)
2. Jakiego formatu rysunku potrzeba? (SVG, PNG, PDF)
3. Czy graf jest mały czy trzeba go zawęzić? Który fragment jest ważny?
4. W jakim formacie jest źródło? Czy plik ma typowe rozszerzenie?
5. Gdzie rysunek zostanie użyty, na stronie, w dokumencie czy w prezentacji?

Odpowiedzi przesądzają o formacie, zapytaniu i sposobie opisu rysunku.

## 21e. Rola pliku próbnego

Plik `assets/g.ttl` służy tylko do ćwiczeń i prób poleceń. Zawiera wymyślone dane: ontologię osób i firmy.
Nie zastępuje danych zlecenia i nie jest wzorem struktury danych produkcyjnych. Po próbach nie dołączaj
rysunków z niego do dokumentów klienta.

## 21f. Co zawiera diagram DOT z rdf2dot

- Każdy zasób i literał z grafu jest węzłem.
- Każda trójka jest krawędzią z etykietą właściwości.
- Węzły puste są rysowane jako zwykłe węzły z nazwą wewnętrzną.
- Klasy i instancje rysowane są razem z tym samym wyglądem; typ widać po krawędzi `rdf:type`.
- Duże literały skracane są w etykietach przez Graphviz; pełną treść czytaj w źródle RDF.
- Układ węzłów ustala `dot`; ta sama dana wejściowa daje ten sam układ.

## 21g. Zakres odpowiedzialności

- Poprawność rysunku zależy od poprawności grafu źródłowego; sprawdź go `rdfpipe --no-out`.
- Zawężenie grafu zmienia treść rysunku; opisz je w podpisie i dokumentacji.
- Rysunek jest ilustracją, nie dowodem: pełna treść grafu pozostaje w pliku RDF.
- Zbiory z danymi osób rysuj tylko wtedy, gdy zlecenie i podstawa prawna na to pozwalają.
- Pliki pośrednie i rysunki trzymaj w katalogu zadania, nie w katalogach współdzielonych.
- Po zakończeniu pracy usuń zbędne pliki DOT, jeśli zlecenie ich nie wymaga.

## 21h. Skrócona procedura awaryjna

1. Rysunek się nie tworzy: uruchom `rdf2dot plik 2>&1 | head -5` i przeczytaj komunikat.
2. Komunikat o formacie: dodaj `-f FORMAT`.
3. Komunikat o składni w `dot`: oddziel stderr od pliku DOT.
4. Komunikat o braku `dot`: sprawdź `PATH` i polecenie `dot -V`.
5. Rysunek pusty: sprawdź liczbę trójek w pliku.
6. Rysunek nieczytelny: zawęź graf.

## 22. Licencja programu

`rdf2dot` jako część rdflib: BSD-3-Clause, bez ograniczeń użycia komercyjnego. Graphviz (`dot`): EPL-1.0.
Dane RDF mają własne licencje; sprawdź je przed publikacją rysunków z nich powstałych.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/rysowanie-grafow.md` | gdy zamieniasz graf na rysunek, `dot` zgłasza błąd albo trzeba dobrać format rysunku |
| `references/zawezanie-grafu.md` | gdy rysunek jest nieczytelny i trzeba zawęzić graf zapytaniem |
| `assets/g.ttl` | gdy potrzebujesz małego pliku RDF do próby (przepisy 2 do 6) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdf2dot` · danaco-id-0205 · plik `SKILL.md`
