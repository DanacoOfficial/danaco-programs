---
name: pmd
description: "PMD 7.28.0 analizuje źródła Javy, Apex i innych języków regułami dobrych praktyk (polecenie pmd check z zestawem reguł, na przykład rulesets/java/quickstart.xml) oraz wykrywa skopiowany kod w wielu językach (pmd cpd). Sięgaj po ten skill przy zleceniach: przegląd jakości kodu Java, znajdź skopiowany kod, reguły Apex Salesforce, PMD w CI, wyłącz regułę lub zgłoszenie komentarzem NOPMD, ustaw pamięć podręczną analizy, odczytaj kod wyjścia 4. Błędy bajtkodu i podatności to spotbugs i findsecbugs, styl Kotlina to detekt lub ktlint, automatyczne poprawki to openrewrite."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program pmd: BSD (styl BSD-4-Clause)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0817
  program: pmd
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "7.28.0"
---

# pmd

Skill programu `pmd`: analiza statyczna źródeł i wykrywanie skopiowanego kodu. Ten plik jest rdzeniem i mapą
paczki; szczegóły tematyczne leżą w plikach `references/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `pmd`

`pmd` 7.28.0 czyta źródła, bez kompilacji, i stosuje do nich zestawy reguł. Polecenie `pmd check` raportuje
naruszenia reguł, a `pmd cpd` (copy-paste detector) znajduje powielone fragmenty kodu w wielu językach.

Co robi `pmd`:

- sprawdza dobre praktyki Javy: projekt klasy, zasoby, `equals`, nieużywane zmienne,
- stosuje reguły Apex (Salesforce),
- obsługuje wiele języków poleceniem `pmd cpd`,
- działa na samych źródłach, więc nie wymaga budowy projektu,
- zapisuje raport w formacie tekstowym i do pliku,
- obsługuje analizę przyrostową z pamięcią podręczną.

Czego `pmd` nie robi:

- nie widzi bajtkodu (do tego `spotbugs`),
- nie wykrywa podatności OWASP w skompilowanym kodzie (do tego `findsecbugs`),
- nie analizuje Kotlina w tym skillu: styl Kotlina to `detekt` i `ktlint`,
- nie poprawia kodu automatycznie (do tego `openrewrite`).

## 2. Kiedy użyć `pmd`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| przegląd jakości kodu Java na źródłach | `pmd check` |
| znajdź skopiowany kod | `pmd cpd` |
| reguły Apex Salesforce | `pmd check` z zestawem Apex |
| błędy w skompilowanych klasach lub JAR | `spotbugs` |
| podatności OWASP | `findsecbugs` |
| formatowanie Javy | `checkstyle` |
| styl i zapachy Kotlina | `detekt`, `ktlint` |
| automatyczne poprawki | `openrewrite` |
| powielony kod w wielu językach naraz | `jscpd` |

Reguła: przegląd pełny to `spotbugs` i `findsecbugs` na klasach oraz `pmd` na źródłach. Porównanie narzędzi:
`references/porownanie-narzedzi-jvm.md`.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `pmd` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/pmd` |
| wersja | 7.28.0 |
| dziedzina w rejestrze | kod |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `pmd --version` |
| powiązane programy | `spotbugs`, `checkstyle`, `detekt`, `openrewrite` |

Gdzie działa:

- na `danaco-nexus` polecenie `pmd` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

## 4. Składnia

```bash
pmd check -d src -R rulesets/java/quickstart.xml
pmd cpd --minimum-tokens 50 -d src --language java
pmd --version
```

### Opcje `pmd check`

| Opcja | Znaczenie |
|---|---|
| `-d ścieżka` | plik albo katalog ze źródłami |
| `-R zestaw` | zestaw reguł, obowiązkowy; przykład `rulesets/java/quickstart.xml` |
| `-f text` | format raportu tekstowy |
| `-r plik` | zapis raportu do pliku |
| `--no-cache` | wyłącza analizę przyrostową |
| `--cache plik` | pamięć podręczna analizy przyrostowej |

Zestaw reguł jest obowiązkowy. Bez `-R` polecenie kończy się błędem.

### Opcje `pmd cpd`

| Opcja | Znaczenie |
|---|---|
| `--minimum-tokens n` | minimalna długość powielonego fragmentu w tokenach |
| `-d ścieżka` | katalog ze źródłami |
| `--language język` | język źródeł, na przykład `java` |

### Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | brak naruszeń |
| 1 | błąd narzędzia |
| 4 | znaleziono naruszenia |

Kod 4 w CI oznacza, że bramka nie przeszła. Pełny opis zestawów reguł, wyjątków i CPD:
`references/zestawy-regul-wyjatki-i-cpd.md`.

## 5. Zestaw reguł `quickstart`

`rulesets/java/quickstart.xml` jest zestawem szybkiego startu. Zawiera także reguły stylu, dlatego kod
poprawny funkcjonalnie może mimo to dawać kod wyjścia 4.

Zasady doboru zestawu:

1. Do pierwszego przeglądu użyj `quickstart`.
2. Gdy zgłoszeń jest za dużo, przygotuj własny zestaw XML: kopię `quickstart.xml` bez reguł, których zespół
   nie stosuje.
3. Własny zestaw trzymaj w repozytorium projektu i przekazuj opcją `-R`.
4. Nie wyłączaj reguł komentarzami `NOPMD` zamiast decyzji o zestawie.

Przykład z rejestru: `pmd check -d A.java -R rulesets/java/quickstart.xml --no-cache` zgłosił `NoPackage` i
`UnusedLocalVariable` („Found 2 violations”).

## 6. Pamięć podręczna i raport

- Bez `--no-cache` i bez `--cache plik` `pmd` wypisuje ostrzeżenie o braku analizy przyrostowej.
- W CI podaj `--cache $TMPDIR/pmd.cache`, żeby kolejne uruchomienia analizowały tylko zmienione pliki.
- Raport na standardowe wyjście wyłącza pasek postępu z ostrzeżeniem. Do pliku zapisuj `-r raport.txt`.

```bash
pmd check -d src -R rulesets/java/quickstart.xml -f text --cache pmd.cache -r raport.txt
```

## 7. Wyjątki

| Sposób | Użycie |
|---|---|
| komentarz `// NOPMD - powód` w wierszu | pojedyncze uzasadnione naruszenie |
| własny zestaw reguł XML | reguły, których zespół nie stosuje |

Zasady:

- zawsze podawaj powód po `NOPMD`,
- wyjątek obejmuje jeden wiersz, nie cały plik,
- reguły, których zespół nie stosuje w ogóle, usuń z własnego zestawu.

## 8. Duplikaty kodu: `pmd cpd`

```bash
pmd cpd --minimum-tokens 50 -d src --language java
```

Progi: 50 do 100 tokenów dla przeglądu, w CI raczej 100, bo daje mniej szumu. Dla wielu języków naraz w
jednym przebiegu użyj `jscpd`. `pmd cpd` raportuje powielone fragmenty z lokalizacją; decyzja, czy
wydzielić wspólną funkcję, należy do właściciela kodu.

## 9. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja programu

```bash przepis
pmd --version
# oczekiwane: 7.28.0
```

### Przepis 2: klasa bez deklaracji pakietu

```bash przepis
mkdir src
cp $SKILL_DIR/assets/Przyklad.java src/
pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache; echo kod=$?
# oczekiwane: NoPackage
# oczekiwane: kod=4
```

### Przepis 3: klasa z wieloma wadami, liczba naruszeń

```bash przepis
mkdir src
cp $SKILL_DIR/assets/Faktury.java src/
pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache > wynik.txt; echo kod=$?
for regula in CloseResource UseEqualsToCompareStrings NoPackage; do
  grep -q "$regula" wynik.txt && echo "znaleziono-$regula"
done
# oczekiwane: kod=4
# oczekiwane: znaleziono-CloseResource
# oczekiwane: znaleziono-UseEqualsToCompareStrings
# oczekiwane: znaleziono-NoPackage
```

Pomiar z 02.10.2026: 6 zgłoszeń w 1,3 s, w tym `CloseResource` trzy razy.

### Przepis 4: klasa z deklaracją pakietu

```bash przepis
mkdir src
cp $SKILL_DIR/assets/Pakiet.java src/
n=$(pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache | grep -c NoPackage || true)
echo nopackage=$n
# oczekiwane: nopackage=0
```

### Przepis 5: raport zapisany do pliku

```bash przepis
mkdir src
cp $SKILL_DIR/assets/Faktury.java src/
pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache -r raport.txt; echo kod=$?
test -s raport.txt && echo raport-zapisany
# oczekiwane: raport-zapisany
```

### Przepis 6: pamięć podręczna analizy przyrostowej

```bash przepis
mkdir src
cp $SKILL_DIR/assets/Faktury.java src/
pmd check -d src -R rulesets/java/quickstart.xml -f text --cache pmd.cache > /dev/null; echo kod=$?
test -f pmd.cache && echo cache-zapisany
# oczekiwane: cache-zapisany
```

### Przepis 7: wykrywanie duplikatów

```bash przepis-bez-uruchomienia
# powód: wynik pmd cpd dla przykładowych źródeł nie jest potwierdzony w źródłach skilla
pmd cpd --minimum-tokens 50 -d src --language java
```

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `pmd check` kończy się błędem | brak opcji `-R` | podaj zestaw reguł |
| kod wyjścia 4 przy „czystym” kodzie | zestaw zawiera reguły stylu | własny zestaw reguł |
| ostrzeżenie o braku analizy przyrostowej | brak `--no-cache` i `--cache` | `--no-cache` albo `--cache plik` |
| brak paska postępu przy raporcie na ekran | raport na stdout wyłącza pasek | `-r raport.txt` |
| `NoPackage` w próbkach | plik bez deklaracji pakietu | dodaj `package` w kodzie produkcyjnym |
| `pmd` nie widzi błędu w Kotlinie | analiza dotyczy źródeł Javy | `detekt`, `ktlint` |
| `pmd` nie widzi niezamkniętego zasobu w wywołaniu | brak analizy przepływu bajtkodu | `spotbugs` |
| za dużo duplikatów w CI | niski próg tokenów | `--minimum-tokens 100` |
| `NOPMD` bez powodu | brak uzasadnienia | dopisz `- powód` |

## 11. Weryfikacja wyniku

1. `pmd --version` wypisuje 7.28.0.
2. Polecenie `pmd check` podaje zestaw `-R`.
3. Kod wyjścia jest zgodny z oczekiwaniem: 0 brak naruszeń, 4 naruszenia, 1 błąd narzędzia.
4. Raport zawiera nazwy reguł i lokalizacje (plik, wiersz).
5. Każdy wyjątek `NOPMD` ma powód.
6. Po naprawie powtórz analizę i sprawdź, że zgłoszenie zniknęło.

## 12. Scenariusze zleceń

### Scenariusz A: przegląd jakości kodu Javy

1. Wskaż katalog źródeł.
2. Uruchom `pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache`.
3. Pogrupuj zgłoszenia według reguły i pliku.
4. Dopisz `spotbugs` na klasach, jeśli przegląd ma obejmować błędy bajtkodu.

### Scenariusz B: PMD w CI

1. Zapisz własny zestaw reguł w repozytorium.
2. Uruchom `pmd check -d src -R zestaw.xml -f text --cache $TMPDIR/pmd.cache -r raport.txt`.
3. Bramka: kod 4 oznacza naruszenia, kod 1 oznacza błąd uruchomienia.
4. Zapisz `raport.txt` jako artefakt budowy.

### Scenariusz C: skopiowany kod

1. Uruchom `pmd cpd --minimum-tokens 50 -d src --language java`.
2. W CI podnieś próg do 100 tokenów.
3. Dla wielu języków naraz użyj `jscpd`.

### Scenariusz D: wyjątek od reguły

1. Zdecyduj, czy reguła ma być wyłączona w całym projekcie (własny zestaw) czy dla jednego wiersza.
2. Dla jednego wiersza dopisz `// NOPMD - powód`.
3. Uruchom ponownie i sprawdź, że znikło tylko to zgłoszenie.

### Scenariusz E: reguły Apex

1. Wybierz zestaw reguł Apex z instalacji `pmd`.
2. Uruchom `pmd check -d katalog-apex -R zestaw-apex.xml -f text --no-cache`.
3. Nazwę zestawu sprawdź w instalacji, zanim ją przekażesz.

## 13. Lista kontrolna

Przed analizą:

- [ ] wskazano źródła opcją `-d`,
- [ ] podano zestaw reguł opcją `-R`,
- [ ] wybrano `--no-cache` albo `--cache plik`,
- [ ] raport trafia do pliku opcją `-r`, jeśli jest dłuższy niż ekran.

Po analizie:

- [ ] kod wyjścia odczytany (0, 1 albo 4),
- [ ] zgłoszenia pogrupowane według reguł,
- [ ] wyjątki `NOPMD` mają powód,
- [ ] analiza powtórzona po naprawach.

## 14. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| zestaw reguł | plik XML z listą reguł, który `pmd` stosuje |
| `quickstart` | zestaw szybkiego startu dla Javy |
| naruszenie | zgłoszenie reguły dla konkretnego wiersza |
| `NOPMD` | komentarz wyłączający zgłoszenie w wierszu |
| CPD | wykrywanie skopiowanego kodu |
| token | jednostka leksykalna kodu, miara długości powielenia |
| analiza przyrostowa | pomijanie plików niezmienionych od poprzedniej analizy |
| `NoPackage` | reguła zgłaszana dla pliku bez deklaracji pakietu |

## 15. Łączenie z innymi programami

- `spotbugs`: błędy w skompilowanym kodzie.
- `findsecbugs`: podatności OWASP w bajtkodzie.
- `checkstyle`: formatowanie Javy.
- `detekt`, `ktlint`: styl Kotlina.
- `openrewrite`: automatyczne poprawki części zgłoszeń.
- `jscpd`: duplikaty w wielu językach naraz.

## 16. Mapa: czego chcesz i której opcji użyć

| Cel | Opcja lub polecenie | Uwaga |
|---|---|---|
| sprawdzić wersję | `pmd --version` | test działania z rejestru |
| przeanalizować źródła Javy | `pmd check -d src -R zestaw` | zestaw reguł obowiązkowy |
| zapisać raport do pliku | `-r raport.txt` | wyłącza ostrzeżenie o pasku postępu |
| uniknąć ostrzeżenia o cache | `--no-cache` | jednorazowe uruchomienie |
| przyspieszyć kolejne uruchomienia w CI | `--cache plik` | analiza przyrostowa |
| format tekstowy | `-f text` | |
| znaleźć duplikaty | `pmd cpd --minimum-tokens n -d src --language java` | 50 do 100 tokenów |
| ograniczyć szum duplikatów | `--minimum-tokens 100` | zalecane w CI |
| wyłączyć jedno naruszenie | `// NOPMD - powód` | jeden wiersz |
| wyłączyć regułę w projekcie | własny zestaw XML | kopia `quickstart.xml` bez reguły |

## 17. Pomiary czasu

Pomiar z 02.10.2026 na klasie `Faktury`:

| Wywołanie | Czas | Wynik |
|---|---|---|
| `pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache` | 1,3 s | 6 zgłoszeń, kod 4 |
| `spotbugs -textui -effort:max -low klasy` | 2,5 s | 9 zgłoszeń |
| `findsecbugs -low -quiet klasy` | 1,4 s | 12 zgłoszeń |

Wnioski:

1. `pmd` na małej klasie kończy się w ułamku czasu potrzebnego na kompilację projektu.
2. `pmd` nie wymaga budowy, więc nadaje się do szybkiej kontroli przed kompilacją.
3. Wszystkie trzy narzędzia można uruchomić pod rząd w jednym przeglądzie.

## 18. Wzorce wywołań

Pojedynczy plik, bez cache:

```bash
pmd check -d Klasa.java -R rulesets/java/quickstart.xml -f text --no-cache
```

Katalog źródeł z raportem w pliku:

```bash
pmd check -d src -R rulesets/java/quickstart.xml -f text --no-cache -r raport.txt
```

Katalog źródeł w CI, z pamięcią podręczną:

```bash
pmd check -d src -R rulesets/java/quickstart.xml -f text --cache $TMPDIR/pmd.cache -r raport.txt
```

Własny zestaw reguł:

```bash
pmd check -d src -R zestaw-zespolu.xml -f text --no-cache
```

Duplikaty w przeglądzie i w CI:

```bash
pmd cpd --minimum-tokens 50 -d src --language java
pmd cpd --minimum-tokens 100 -d src --language java
```

## 19. Szablon wpisu raportu o naruszeniu

Dla każdego naruszenia zapisz wpis w tej samej kolejności pól:

1. Nazwa reguły (na przykład `CloseResource`).
2. Plik i numer wiersza.
3. Opis naruszenia z raportu.
4. Decyzja: naprawa, wyjątek `NOPMD` z powodem albo zmiana zestawu reguł.
5. Sprawdzenie po naprawie: powtórna analiza bez tego zgłoszenia.

Zasady raportu:

- grupuj zgłoszenia według reguły, żeby jedna naprawa zamykała całą grupę,
- opisuj tylko to, co potwierdza raport,
- nie traktuj reguł stylu jako błędów funkcjonalnych,
- jedno naruszenie to jeden wpis.

## 20. Przeglądy cykliczne

Gdy analiza ma wejść do stałego procesu:

1. Ustal własny zestaw reguł zespołu i trzymaj go w repozytorium.
2. Uruchamiaj `pmd check` z `--cache` po każdej zmianie źródeł.
3. Zapisz stan wyjściowy zgłoszeń i blokuj tylko nowe względem niego.
4. Raz na jakiś czas przejrzyj wyjątki `NOPMD`; wyjątek bez powodu usuń.
5. Uruchamiaj `pmd cpd` z progiem 100 tokenów i przeglądaj nowe duplikaty.

## 21. Decyzje przy niejednoznacznym zgłoszeniu

| Sytuacja | Decyzja |
|---|---|
| reguła stylu, której zespół nie stosuje | usuń z własnego zestawu |
| uzasadnione pojedyncze naruszenie | `// NOPMD - powód` |
| zgłoszenie w kodzie wygenerowanym | wyłącz katalog z analizy albo zestaw reguł |
| duplikat w testach | oceń, czy wydzielenie pomocnika poprawia czytelność |
| duplikat w kodzie produkcyjnym | wydziel wspólną funkcję |
| wątpliwość co do reguły | przeczytaj opis reguły w dokumentacji `pmd` |

Zasada: decyzję podejmuje człowiek znający kod, a ustalenie zapisujesz razem z powodem.

## 22. Licencja programu

`pmd`: licencja BSD (styl BSD-4-Clause). Licencja dotyczy programu, nie raportów z jego użycia.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/zestawy-regul-wyjatki-i-cpd.md` | gdy trzeba ustawić zestaw reguł, wyjątki, pamięć podręczną, odczytać kod wyjścia albo użyć `pmd cpd` |
| `references/porownanie-narzedzi-jvm.md` | gdy wybierasz narzędzie analizy JVM albo ustalasz, czy dany problem wykryje `pmd` |
| `assets/Faktury.java` | gdy potrzebujesz klasy z wieloma wadami do próby analizy (przepisy 3, 5 i 6) |
| `assets/Przyklad.java` | gdy potrzebujesz małej klasy bez pakietu (przepis 2) |
| `assets/Pakiet.java` | gdy potrzebujesz klasy z deklaracją pakietu (przepis 4) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pmd` · danaco-id-0817 · plik `SKILL.md`
