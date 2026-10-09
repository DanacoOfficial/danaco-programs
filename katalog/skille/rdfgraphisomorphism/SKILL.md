---
name: rdfgraphisomorphism
description: "rdfgraphisomorphism (nakładka na rdflib.compare.isomorphic, rdflib 7.6) sprawdza, czy pliki RDF (xml, n3, nt, trix) opisują ten sam graf niezależnie od kolejności trójek i nazw węzłów pustych; kod wyjścia 0 oznacza takie same grafy, 1 różne. Sięgaj po ten skill przy zleceniach: czy dwa pliki RDF to ten sam graf, czy po konwersji nic nie zginęło, porównaj dwie wersje grafu niezależnie od kolejności trójek, wpięcie kontroli konwersji w skrypt lub CI, napraw kod 1 dla identycznych plików Turtle. Różnice trójka po trójce to graph_diff lub comm, konwersja formatów to rdfpipe, zapytania to sparqlquery."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program rdfgraphisomorphism (nakładka na rdflib): BSD-3-Clause"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0206
  program: rdfgraphisomorphism
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "rdflib 7.6"
---

# rdfgraphisomorphism

Skill programu `rdfgraphisomorphism`: porównanie grafów RDF przez izomorfizm. Ten plik jest rdzeniem i mapą
paczki; szczegóły tematyczne leżą w plikach `references/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `rdfgraphisomorphism`

Dwa pliki RDF mogą mieć inną kolejność trójek, inne prefiksy, inny format i inne nazwy węzłów pustych, a
opisywać ten sam graf. `rdfgraphisomorphism` wczytuje pliki i sprawdza, czy są izomorficzne. Wynik daje
wyłącznie kod wyjścia: 0 oznacza takie same grafy, 1 różne.

Co robi `rdfgraphisomorphism`:

- porównuje dwa lub więcej plików RDF (każdą parę),
- ignoruje kolejność trójek i nazwy węzłów pustych,
- czyta formaty: `xml` (domyślny), `n3`, `nt`, `trix`, `rdfa`,
- wypisuje różniące się pary na stderr.

Czego `rdfgraphisomorphism` nie robi:

- nie pokazuje, co dokładnie się różni (do tego `graph_diff` w Pythonie albo `comm` na posortowanym `nt`),
- nie czyta Turtle jako osobnego formatu (użyj `--format=n3` albo konwersji `rdfpipe`),
- nie konwertuje formatów (to `rdfpipe`).

Nakładka istnieje, bo polecenie z rdflib 7.6 kończyło się `TypeError`; nakładka wywołuje
`rdflib.compare.isomorphic`.

## 2. Kiedy użyć `rdfgraphisomorphism`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| czy dwa pliki RDF to ten sam graf | `rdfgraphisomorphism` |
| porównanie grafów niezależnie od kolejności trójek | `rdfgraphisomorphism` |
| czy po konwersji nic nie zginęło | `rdfpipe` i `rdfgraphisomorphism --format=nt` |
| co dokładnie się różni | `graph_diff` w Pythonie albo `comm` na posortowanym `nt` |
| konwersja formatów RDF | `rdfpipe` |
| zapytania SPARQL | `sparqlquery` |
| diagram grafu | `rdf2dot` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `rdfgraphisomorphism` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/rdfgraphisomorphism` |
| implementacja | nakładka Pythona na `rdflib.compare.isomorphic` |
| wersja | rdflib 7.6 |
| dziedzina w rejestrze | dane |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| powiązane programy | `rdfpipe`, `sparqlquery`, `comm` |

Gdzie działa:

- na `danaco-nexus` polecenie `rdfgraphisomorphism` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
rdfgraphisomorphism [--format=FORMAT] PLIK1 PLIK2 [PLIK3 ...]
rdfgraphisomorphism --format=nt stary.nt nowy.nt
```

### Opcje

| Opcja | Znaczenie |
|---|---|
| `--format=FORMAT` | format plików: `xml` (domyślny), `n3`, `nt`, `trix`, `rdfa` |
| `-s` | dokłada graf ze standardowego wejścia |

### Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | grafy są takie same |
| 1 | grafy są różne; różniące się pary na stderr |

Izomorfizm, formaty i różnice wersji: `references/izomorfizm-i-roznice.md`. Bramki w skryptach i raport:
`references/kontrola-konwersji-w-skryptach.md`.

## 5. Zasady działania

1. Domyślny format to `xml`. Dla N-Triples, N3 i TriX podaj `--format=nt`, `--format=n3` albo `--format=trix`.
2. Turtle (`.ttl`) nie jest na liście formatów. Wczytuj go jako `n3` albo najpierw zamień:
   `rdfpipe -i turtle -o nt`.
3. Wynik jest tylko w kodzie wyjścia. W skryptach sprawdzaj `$?`; różne pary są na stderr.
4. Przy kilku plikach porównywana jest każda para.
5. Przy dużych grafach z wieloma węzłami pustymi porównanie (kanonizacja) może trwać bardzo długo.
6. Porównanie nie wskazuje różnic. Do tego użyj `graph_diff` w Pythonie.
7. Nazwy węzłów pustych i kolejność trójek nie mają znaczenia; zmiana choćby jednego literału zmienia wynik.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Plik
`assets/g.ttl` zawiera małą ontologię osób i firmy z węzłem pustym (adres).

### Przepis 1: węzły puste o różnych nazwach

```bash przepis
printf '_:a <http://x/p> "1" .\n' > a.nt
printf '_:b <http://x/p> "1" .\n' > b.nt
rdfgraphisomorphism --format=nt a.nt b.nt && echo ten-sam-graf
# oczekiwane: ten-sam-graf
```

### Przepis 2: różny literał

```bash przepis
printf '_:a <http://x/p> "1" .\n' > a.nt
printf '_:c <http://x/p> "2" .\n' > c.nt
rdfgraphisomorphism --format=nt a.nt c.nt 2>/dev/null || echo rozne-grafy
# oczekiwane: rozne-grafy
```

### Przepis 3: inna kolejność trójek

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe -o nt g.ttl 2>/dev/null > a.nt
sort -r a.nt > b.nt
rdfgraphisomorphism --format=nt a.nt b.nt && echo ten-sam-graf-inna-kolejnosc
# oczekiwane: ten-sam-graf-inna-kolejnosc
```

### Przepis 4: dwa pliki Turtle z formatem n3

```bash przepis
cat > a.ttl <<'EOF'
@prefix ex: <http://przyklad.pl/> .
ex:anna ex:wiek 34 ; ex:adres [ ex:miasto "Kraków" ] .
EOF
cat > b.ttl <<'EOF'
@prefix p: <http://przyklad.pl/> .
p:anna p:adres [ p:miasto "Kraków" ] ; p:wiek 34 .
EOF
rdfgraphisomorphism --format=n3 a.ttl b.ttl && echo ten-sam-graf-n3
# oczekiwane: ten-sam-graf-n3
```

### Przepis 5: domyślny format xml daje kod 1 dla Turtle

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
cp g.ttl h.ttl
rdfgraphisomorphism g.ttl h.ttl > /dev/null 2>&1; echo kod=$?
# oczekiwane: kod=1
```

### Przepis 6: konwersja bez straty

```bash przepis
cp $SKILL_DIR/assets/g.ttl .
rdfpipe -o nt g.ttl 2>/dev/null > a.nt
rdfpipe -o json-ld g.ttl 2>/dev/null > g.jsonld
rdfpipe -o nt g.jsonld 2>/dev/null > b.nt
rdfgraphisomorphism --format=nt a.nt b.nt && echo konwersja-bez-straty
# oczekiwane: konwersja-bez-straty
```

### Przepis 7: trzy pliki naraz

```bash przepis
printf '_:a <http://x/p> "1" .\n' > a.nt
printf '_:b <http://x/p> "1" .\n' > b.nt
printf '_:c <http://x/p> "1" .\n' > c.nt
rdfgraphisomorphism --format=nt a.nt b.nt c.nt && echo trzy-takie-same
# oczekiwane: trzy-takie-same
```

### Przepis 8: duży graf z wieloma węzłami pustymi

```bash przepis-bez-uruchomienia
# powód: porównanie dużych grafów z wieloma węzłami pustymi może trwać bardzo długo
rdfgraphisomorphism --format=nt duzy-a.nt duzy-b.nt
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 1 dla identycznych Turtle | domyślny `--format=xml` | `--format=n3` albo konwersja do `nt` |
| brak informacji, co się różni | wynik tylko w kodzie | `graph_diff` w Pythonie |
| porównanie trwa bardzo długo | wiele węzłów pustych w dużym grafie | dziel dane, porównuj podzbiory |
| `diff` pokazuje różnice, a graf ten sam | inne etykiety węzłów pustych | używaj izomorfizmu |
| sukces przypisany bez sprawdzenia | brak odczytu `$?` | `if rdfgraphisomorphism ...; then` |
| kod 1 po konwersji | utrata danych albo zmiana typu literału | porównaj `graph_diff` |
| różnica w `"34"` i `"34"^^xsd:integer` | zmiana typu literału | sprawdź typy w źródle i wyniku |

## 8. Weryfikacja wyniku

1. Podano `--format` zgodny z plikami.
2. Kod wyjścia odczytany (0 takie same, 1 różne).
3. Dla konwersji: oba pliki jako `nt`, porównanie daje kod 0.
4. Liczba trójek obu plików zgodna: `rdfpipe -o nt plik | wc -l`.
5. Przy kodzie 1: różnice wskazane przez `graph_diff` i zapisane w raporcie.

## 9. Scenariusze zleceń

### Scenariusz A: czy dwa pliki RDF to ten sam graf

1. Ustal format każdego pliku; Turtle zamień na `nt` albo użyj `--format=n3`.
2. `rdfgraphisomorphism --format=nt plik1 plik2`.
3. Odczytaj kod wyjścia.

### Scenariusz B: kontrola konwersji

1. `rdfpipe` konwertuje oryginał do nowego formatu.
2. Oryginał i wynik zamień na `nt`.
3. `rdfgraphisomorphism --format=nt` musi zwrócić 0.

### Scenariusz C: różnice wersji

1. `rdfgraphisomorphism` odpowiada, czy są różnice.
2. Przy kodzie 1 użyj `graph_diff` do listy zmian.
3. Zapisz listę zmian w raporcie.

### Scenariusz D: bramka w CI

1. `if rdfgraphisomorphism --format=nt oryginal.nt wynik.nt 2>porownanie.log; then ...`.
2. Dołącz `porownanie.log` do artefaktów przy błędzie.

## 10. Lista kontrolna

Przed porównaniem:

- [ ] format każdego pliku znany,
- [ ] Turtle zamieniony na `nt` albo użyty `--format=n3`,
- [ ] wiadomo, czy graf ma węzły puste (czas porównania),
- [ ] stderr osobno, jeśli potrzebny jest dziennik różnic.

Po porównaniu:

- [ ] kod wyjścia odczytany,
- [ ] wynik zapisany w raporcie z nazwami plików i formatem,
- [ ] przy różnicach: lista z `graph_diff`.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| izomorfizm grafów | ten sam graf mimo innej kolejności trójek i nazw węzłów pustych |
| węzeł pusty | zasób bez własnego IRI |
| kanonizacja | nadanie węzłom pustym stałych nazw na potrzeby porównania |
| N-Triples | format z jedną trójką w wierszu |
| N3 | nadzbiór Turtle |
| kod wyjścia | liczba zwracana przez polecenie: 0 sukces, niezerowy porażka |
| `graph_diff` | funkcja rdflib wskazująca różnice grafów |

## 12. Mapa: cel i polecenie

| Cel | Polecenie |
|---|---|
| porównać dwa pliki N-Triples | `rdfgraphisomorphism --format=nt a.nt b.nt` |
| porównać dwa pliki Turtle | `rdfgraphisomorphism --format=n3 a.ttl b.ttl` |
| porównać dwa pliki RDF/XML | `rdfgraphisomorphism a.rdf b.rdf` (format domyślny) |
| porównać wiele plików | `rdfgraphisomorphism --format=nt a.nt b.nt c.nt` |
| dołożyć graf ze stdin | `-s` |
| zamienić Turtle na N-Triples | `rdfpipe -i turtle -o nt plik.ttl` |
| odczytać wynik | `echo $?` |

## 13. Wzorce wywołań

Bramka w skrypcie:

```bash
if rdfgraphisomorphism --format=nt oryginal.nt wynik.nt 2>porownanie.log; then
  echo "konwersja bez straty"
else
  echo "grafy różne" >&2
  exit 1
fi
```

Turtle po konwersji do N-Triples:

```bash
rdfpipe -i turtle -o nt a.ttl 2>/dev/null > a.nt
rdfpipe -i turtle -o nt b.ttl 2>/dev/null > b.nt
rdfgraphisomorphism --format=nt a.nt b.nt
```

Pętla po parach plików:

```bash
for plik in oryginal/*.nt; do
  rdfgraphisomorphism --format=nt "$plik" "wynik/$(basename "$plik")" 2>/dev/null || echo "różnica: $plik"
done
```

Sprawdzenie liczby trójek obu plików:

```bash
rdfpipe -o nt a.ttl 2>/dev/null | wc -l
rdfpipe -o nt b.ttl 2>/dev/null | wc -l
```

Nazwy plików i formaty zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Kod 1 dla plików, które powinny być takie same.** Sprawdź `--format`; domyślny `xml` nie wczytuje Turtle.
2. **Nadal kod 1.** Zamień oba pliki na `nt` i porównaj ponownie.
3. **Kod 1 mimo `nt`.** Użyj `graph_diff`, żeby zobaczyć różnice (typy literałów, język, IRI).
4. **Porównanie trwa bardzo długo.** Graf ma wiele węzłów pustych; podziel dane.
5. **Brak komunikatu.** Wynik jest tylko w kodzie wyjścia; dziennik różnic idzie na stderr.

## 15. Szablon notatki z porównania

Dla każdego porównania zapisz w tej samej kolejności:

1. Pliki i ich formaty.
2. Wywołanie `rdfgraphisomorphism` z `--format`.
3. Kod wyjścia.
4. Liczba trójek każdego pliku.
5. Przy różnicach: lista z `graph_diff`.
6. Wniosek: konwersja bez straty albo wskazanie różnic.

Zasady notatki: wniosek opieraj na kodzie wyjścia, polecenie zapisz dosłownie.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| pliki Turtle | `--format=n3` albo konwersja do `nt` |
| pliki mają węzły puste | izomorfizm zamiast `diff` |
| trzeba listy różnic | `graph_diff` |
| pliki bardzo duże | dziel dane, porównuj podzbiory |
| tylko RDF/XML | format domyślny |
| kontrola w CI | bramka z `if` i dziennikiem różnic |

## 17. Czego nie robić

- Nie porównuj grafów z węzłami pustymi programem `diff`.
- Nie zakładaj, że Turtle wczyta się domyślnym formatem.
- Nie przypisuj sukcesu bez odczytu kodu wyjścia.
- Nie uruchamiaj porównania wielkich grafów bez ograniczenia czasu.
- Nie traktuj kodu 0 jako dowodu, że pliki są identyczne bajt w bajt: dowodzi tylko izomorfizmu grafów.

## 18. Pomiary

Sprawdzone 01.10.2026:

| Element | Wynik |
|---|---|
| test z rejestru: dwa pliki z węzłami `_:a` i `_:b` | kod 0 |
| test z rejestru: plik z innym literałem | kod 1 |
| plik i jego odwrotnie posortowana kopia | kod 0 |
| dwa pliki po 200 000 trójek N-Triples | 13,4 s, 528 MB |

## 19. Łączenie z innymi programami

- `rdfpipe`: konwersja i liczba trójek.
- `sparqlquery`: zapytania, porównanie wyników.
- `comm`, `sort`: różnice na posortowanym N-Triples bez węzłów pustych (`LC_ALL=C`).
- Python (`python-web`): `graph_diff` do listy różnic.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Czy po konwersji nic nie zginęło” | oba pliki jako `nt`, `rdfgraphisomorphism --format=nt` |
| „Porównaj dwie wersje grafu” | izomorfizm, przy kodzie 1 `graph_diff` |
| „Skrypt ma sprawdzać konwersję” | bramka z `if` i dziennikiem różnic |
| „Dlaczego kod 1 dla identycznych plików Turtle” | `--format=n3` |
| „Porównaj kilka plików” | jedno wywołanie z wieloma plikami |

Po każdym zleceniu zapisz w raporcie: pliki, format, kod wyjścia i wniosek.

## 21. Kolejność pracy od początku

1. Ustal format każdego pliku.
2. Zamień Turtle na `nt` albo przygotuj `--format=n3`.
3. Uruchom porównanie i odczytaj kod.
4. Przy kodzie 1 uruchom `graph_diff`.
5. Zapisz wniosek i dowody.

## 21a. Co uznaje się za różnicę

| Zmiana między plikami | Wynik porównania |
|---|---|
| inna kolejność trójek | takie same |
| inne prefiksy, te same IRI | takie same |
| inne nazwy węzłów pustych, ta sama struktura | takie same |
| inny format zapisu, ten sam graf | takie same (po wczytaniu właściwym `--format`) |
| zmieniony literał | różne |
| literał z innym typem (`"34"` a `"34"^^xsd:integer`) | różne |
| literał z językiem a bez (`"Anna"@pl` a `"Anna"`) | różne |
| `http` zamiast `https` w IRI | różne |
| dodana lub usunięta trójka | różne |

Różnica typu lub języka literału bywa niezamierzonym skutkiem konwersji; przy kodzie 1 sprawdź ją w pierwszej
kolejności.

## 21b. Dobór formatu do porównania

| Plik | Co zrobić |
|---|---|
| N-Triples | `--format=nt` |
| Turtle | `--format=n3` albo `rdfpipe -i turtle -o nt` |
| RDF/XML | domyślny `--format=xml` |
| JSON-LD | `rdfpipe -i json-ld -o nt` |
| TriX | `--format=trix` |
| RDFa | `--format=rdfa` |
| TriG, N-Quads (grafy nazwane) | porównanie osobno dla każdego grafu w Pythonie |

Najbezpieczniej sprowadzić oba pliki do N-Triples i podawać `--format=nt`: jeden format, brak zgadywania.

## 21c. Węzły puste w praktyce

- Węzeł pusty to zasób bez własnego IRI, na przykład adres w `ex:danaco ex:adres [ ex:miasto "Kraków" ]`.
- Każdy zapis nadaje mu własną etykietę (`_:b0`, `_:a`, `_:zz`); etykiety nie przenoszą się między plikami.
- Izomorfizm dopasowuje węzły puste po strukturze grafu, więc różne etykiety nie wpływają na wynik.
- Im więcej węzłów pustych o podobnej strukturze, tym kosztowniejsze porównanie.
- Gdy graf nie ma węzłów pustych, wystarczy porównanie tekstowe posortowanych N-Triples (`LC_ALL=C`).

## 21d. Wskazówki dla CI

1. Ustaw limit czasu na porównanie dużych grafów.
2. Zapisuj stderr do pliku i dołączaj do artefaktów.
3. Porównuj pliki w jednym formacie (`nt`), żeby uniknąć pomyłek z formatem domyślnym.
4. Przy kodzie 1 uruchom `graph_diff` i dołącz listę zmian do raportu.
5. Nie ukrywaj kodu 1 przez `|| true` bez zapisania wyniku.

## 21e. Procedura awaryjna

1. Kod 1 i niejasna przyczyna: zamień oba pliki na `nt` i porównaj ponownie.
2. Nadal kod 1: `graph_diff` pokaże różnicę trójek.
3. Komunikat o nieznanym formacie: sprawdź listę formatów (`xml`, `n3`, `nt`, `trix`, `rdfa`).
4. Brak odpowiedzi przez długi czas: graf duży z wieloma węzłami pustymi; przerwij i dziel dane.
5. Brak polecenia: sprawdź ścieżkę `/danaco-nexus/danaco-programs/bin/rdfgraphisomorphism` i środowisko rdflib.

## 22. Licencja programu

`rdfgraphisomorphism` (nakładka na rdflib): BSD-3-Clause, bez ograniczeń użycia komercyjnego. Dane RDF mają
własne licencje; sprawdź je przed publikacją.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/izomorfizm-i-roznice.md` | gdy wynik jest nieoczekiwany, trzeba wskazać różnice albo grafy mają węzły puste |
| `references/kontrola-konwersji-w-skryptach.md` | gdy wpinasz porównanie w skrypt lub CI albo raportujesz kontrolę konwersji |
| `assets/g.ttl` | gdy potrzebujesz małego pliku RDF do próby (przepisy 3, 5 i 6) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rdfgraphisomorphism` · danaco-id-0206 · plik `SKILL.md`
