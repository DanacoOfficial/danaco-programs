---
name: depcruise-fmt
description: "depcruise-fmt (dependency-cruiser 18.3.1): przerabia zapisany wynik JSON z depcruise -T json na raport err, err-html, graf dot, mermaid, archi albo d2, z filtrami --focus, --collapse i --exclude, bez ponownej analizy kodu; opcja -e daje kod błędu przy naruszeniach, a -f zapisuje wynik do pliku. Sięgaj po depcruise-fmt przy „raport HTML albo graf z zapisanego wyniku depcruise”, „różne widoki zależności (focus, collapse) bez ponownego skanu”, „kod wyjścia CI z gotowego pliku wyników”. Wejściem jest wyłącznie JSON z depcruise -T json, bez -e program zawsze zwraca 0, a duże grafy wymagają --collapse lub --focus. Gdy potrzebny jest jeden format, podaj -T od razu w depcruise; obrazy z grafów dot tworzy Graphviz."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dependency-cruiser: MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0686
  program: depcruise-fmt
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "18.3.1"
---

# depcruise-fmt — raporty i grafy z zapisanego wyniku

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`depcruise-fmt` przerabia zapisany wynik JSON (`depcruise -T json`) na raport lub graf.
Obsługuje formaty `err`, `err-html`, `dot`, `mermaid`, `archi` i `d2`.
Ma filtry `--focus`, `--collapse` i `--exclude`.
Nie analizuje kodu ponownie, więc z jednego pliku wyniku zrobisz wiele widoków.
Opcja `-e` daje kod błędu przy naruszeniach.

Program należy do pakietu `depcruise`.
Pozostałe polecenia pakietu to `depcruise` i `depcruise-baseline`.

### Kiedy użyć `depcruise-fmt`

- raport HTML albo graf z zapisanego wyniku `depcruise`;
- różne widoki zależności (focus, collapse) bez ponownego skanu;
- kod wyjścia CI z gotowego pliku wyników;
- duży projekt, w którym jedna analiza ma obsłużyć kilka raportów.

### Kiedy nie używać

- Potrzebny jest jeden format: podaj od razu `-T` w `depcruise`.
- Wejściem ma być kod źródłowy: do analizy służy `depcruise`.
- Obraz z grafu: potrzebny jest Graphviz (`dot -T svg`).
- Zapis znanych naruszeń: `depcruise-baseline`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| analiza kodu i wynik JSON | `depcruise` | źródło pliku wejściowego |
| zapis znanych naruszeń | `depcruise-baseline` | linia bazowa |
| obraz z grafu `dot` | `dot` | Graphviz |
| graf w języku D2 | `d2` | renderowanie obrazu |
| opakowanie strumienia w HTML | `depcruise-wrap-stream-in-html` | alias pakietu |
| nieużywane pliki i eksporty | `knip` | inny cel |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/depcruise-fmt` |
| Wersja | dependency-cruiser 18.3.1 |
| Wejście | plik JSON z `depcruise -T json` |
| Opis w rejestrze | `danaco-id-0686`, dział `kod` |
| Projekt próbny paczki | `/danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny` |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Czyta plik JSON i wypisuje wynik na standardowe wyjście albo do pliku z `-f`.
- Wyniki zapisuj w katalogu projektu lub w `$TMPDIR`, nie w katalogu domowym.
- Projekt próbny paczki jest tylko do odczytu; analizuj go z katalogu roboczego.

## 4. Opcje i wzorce wywołań

```
depcruise-fmt WYNIK.json -T FORMAT [--focus WZORZEC] [--collapse WZORZEC|LICZBA] [--exclude WZORZEC] [-f PLIK] [-e]
```

| Opcja | Znaczenie |
|---|---|
| `WYNIK.json` | plik z `depcruise -T json` |
| `-T FORMAT` | `err`, `err-html`, `dot`, `mermaid`, `archi`, `d2` |
| `--focus WZORZEC` | pokazuje wskazane moduły z sąsiadami |
| `--collapse WZORZEC\|LICZBA` | zwija moduły do katalogów |
| `--exclude WZORZEC` | pomija pasujące moduły |
| `-f PLIK` | zapis do pliku zamiast na standardowe wyjście |
| `-e` | kod błędu przy naruszeniach |
| `--version` | wersja programu |

Formaty i filtry: `references/formaty-i-filtry.md`.
Wynik JSON, CI i błędy: `references/wynik-json-ci-i-pulapki.md`.

### Wzorce wywołań

Zapis wyniku JSON:

```
depcruise src --config .dependency-cruiser.js -T json > wynik.json
```

Graf mermaid zwinięty do dwóch poziomów:

```
depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd
```

Raport HTML:

```
depcruise-fmt wynik.json -T err-html -f raport.html
```

Kod błędu w CI:

```
depcruise-fmt wynik.json -T err -e
```

## 5. Zasady pracy

- **Wejście to JSON z `depcruise -T json`.** Kod źródłowy lub inny format kończy się błędem parsowania.
- **Bez `-e` kod wyjścia to zawsze 0.** Do bramki CI dodaj `-e`.
- **Do pliku z `-f`.** Bez niego wynik idzie na standardowe wyjście.
- **Duże grafy ograniczaj.** `--collapse` lub `--focus`.
- **Obrazy rysuje Graphviz.** Wynik `dot` przekaż do `dot -T svg`.
- **Jeden format: od razu `-T` w `depcruise`.** Filtry nad zapisanym JSON opłacają się przy dużych projektach.
- **Zapisuj JSON raz, widoki generuj wiele razy.** Oszczędza to czas analizy.
- **Wyniki zapisuj w projekcie.** Katalog domowy jest zamknięty do zapisu.

### Jak działa program

1. Program wczytuje plik JSON z wynikiem analizy.
2. Stosuje filtry `--focus`, `--collapse` i `--exclude`.
3. Formatuje wynik do wybranego formatu.
4. Zapisuje go do pliku lub wypisuje na standardowe wyjście.
5. Przy `-e` zwraca kod błędu, jeśli wynik zawiera naruszenia.

### Dobór formatu

| Potrzeba | Format |
|---|---|
| lista naruszeń w terminalu | `err` |
| raport do przeglądu w przeglądarce | `err-html` |
| graf dla Graphviz | `dot` |
| graf do dokumentacji w Markdown | `mermaid` |
| graf warstw | `archi` |
| graf w języku D2 | `d2` |

## 6. Przepisy

Przepisy kopiują projekt próbny do katalogu roboczego, zapisują wynik `depcruise -T json` i przetwarzają go programem `depcruise-fmt`.
Projekt próbny zawiera jedno naruszenie warstwy, jeden cykl i jedną sierotę.

### 6.1. Próba działania z rejestru

```bash przepis
depcruise-fmt --version > /dev/null 2>&1 && echo fmt-dziala
# oczekiwane: fmt-dziala
```

### 6.2. Graf mermaid

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T mermaid 2>&1 | awk '/flowchart/ {print "graf-mermaid"; exit}'
# oczekiwane: graf-mermaid
```

### 6.3. Graf dot

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T dot 2>&1 | awk '/digraph/ {print "graf-dot"; exit}'
# oczekiwane: graf-dot
```

### 6.4. Naruszenia w formacie err

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T err 2>&1 | awk '/ui-nie-do-danych/ {print "naruszenie-warstwy"; exit}'
# oczekiwane: naruszenie-warstwy
```

### 6.5. Raport HTML do pliku

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T err-html -f raport.html > /dev/null 2>&1
test -s raport.html && echo raport-gotowy
# oczekiwane: raport-gotowy
```

### 6.6. Graf zwinięty do dwóch poziomów

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd > /dev/null 2>&1
test -s zaleznosci.mmd && echo graf-zapisany
# oczekiwane: graf-zapisany
```

### 6.7. Graf warstw archi

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T archi -f warstwy.dot > /dev/null 2>&1
test -s warstwy.dot && echo warstwy-zapisane
# oczekiwane: warstwy-zapisane
```

### 6.8. Bez opcji -e kod wyjścia wynosi 0

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T err > /dev/null 2>&1
echo "kod: $?"
# oczekiwane: kod: 0
```

### 6.9. Z opcją -e naruszenia dają kod błędu

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T err -e > /dev/null 2>&1 && echo kod-zero || echo kod-niezerowy
# oczekiwane: kod-niezerowy
```

### 6.10. Filtr exclude pomija moduł

```bash przepis
(cd /danaco-nexus/danaco-programs/katalog/skille/depcruise-fmt/assets/projekt-probny && depcruise src --config .dependency-cruiser.cjs -T json) 2>/dev/null > wynik.json
depcruise-fmt wynik.json -T mermaid --exclude '^src/sierota' 2>&1 | awk '/sierota/ {n++} END {print (n > 0) ? "sierota-w-grafie" : "sierota-wykluczona"}'
# oczekiwane: sierota-wykluczona
```

### 6.11. Wejście inne niż JSON kończy się błędem

```bash przepis
echo "to nie jest json" > zly.json
depcruise-fmt zly.json -T mermaid > /dev/null 2>&1 || echo blad-oczekiwany
# oczekiwane: blad-oczekiwany
```

### 6.12. Graf dla projektu klienta

```bash przepis-bez-uruchomienia
# powód: wymaga pliku wynik.json z analizy projektu klienta
depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| błąd parsowania wejścia | plik nie jest JSON z `depcruise -T json` | zapisz wynik poleceniem `depcruise … -T json` |
| kod wyjścia 0 mimo naruszeń | brak opcji `-e` | dodaj `-e` |
| wynik na ekranie zamiast w pliku | brak `-f` | dodaj `-f PLIK` |
| graf nieczytelny | za dużo modułów | `--collapse` albo `--focus` |
| brak obrazu | program nie rysuje | potok do `dot -T svg` |
| pusty graf po filtrze | wzorzec nie pasuje do ścieżek | sprawdź wzorzec względem ścieżek w JSON |
| nieaktualny raport | JSON z dawnej analizy | wygeneruj JSON ponownie |
| `Permission denied` przy zapisie | zapis w katalogu domowym | `-f` w katalogu projektu |

## 8. Weryfikacja wyniku

- Plik JSON pochodzi z bieżącej analizy kodu.
- Raport lub graf powstał i nie jest pusty.
- Graf przeznaczony do dokumentacji jest czytelny.
- Kod wyjścia z `-e` zatrzymuje proces przy naruszeniach.
- Filtry dają oczekiwany zakres modułów.
- Obraz z grafu `dot` powstał w Graphviz.
- Wyniki leżą w katalogu projektu lub w `$TMPDIR`.
- Artefakty CI zawierają JSON, raport i graf.

## 9. Licencja programu

`dependency-cruiser` jest udostępniany na licencji MIT.
Licencja zezwala na dowolne użycie, w tym komercyjne.

Program nie zawiera modeli ani danych z osobną licencją.
Raporty i grafy opisują kod projektu, więc dziedziczą jego poufność.

## 10. Procedury krok po kroku

### 10.1. Raport HTML po analizie w CI

1. Zapisz wynik: `depcruise src -T json > wynik.json`.
2. Uruchom `depcruise-fmt wynik.json -T err-html -f raport.html`.
3. Dołącz raport do artefaktów budowania.
4. Sprawdź, że plik nie jest pusty.

### 10.2. Graf do dokumentacji

1. Zapisz wynik JSON.
2. Uruchom `depcruise-fmt wynik.json -T mermaid --collapse 2 -f zaleznosci.mmd`.
3. Wklej graf do dokumentacji w Markdown.
4. Regeneruj graf przy każdym wydaniu.

### 10.3. Widok jednej warstwy

1. Zapisz wynik JSON.
2. Uruchom `depcruise-fmt wynik.json -T mermaid --focus '^src/ui' -f ui.mmd`.
3. Obejrzyj graf: widać warstwę wraz z sąsiadami.
4. Powtórz dla pozostałych warstw.

### 10.4. Kod błędu z gotowego pliku

1. Pobierz `wynik.json` z poprzedniego kroku CI.
2. Uruchom `depcruise-fmt wynik.json -T err -e`.
3. Przerwij proces przy kodzie innym niż 0.
4. Zapisz raport `err` w logu.

### 10.5. Obraz grafu

1. Wygeneruj graf `dot`: `depcruise-fmt wynik.json -T dot -f graf.dot`.
2. Narysuj obraz: `dot -T svg graf.dot -o graf.svg`.
3. Dla dużego projektu dodaj `--collapse` przed rysowaniem.

### 10.6. Graf warstw

1. Uruchom `depcruise-fmt wynik.json -T archi -f warstwy.dot`.
2. Narysuj obraz poleceniem `dot`.
3. Dołącz obraz do dokumentacji architektury.

### 10.7. Pominięcie modułów w grafie

1. Wskaż moduły do pominięcia wyrażeniem regularnym.
2. Uruchom z `--exclude`.
3. Sprawdź, że graf nie zawiera pominiętych modułów.

### 10.8. Graf w języku D2

1. Uruchom `depcruise-fmt wynik.json -T d2 -f graf.d2`.
2. Narysuj obraz programem `d2`.
3. Dołącz obraz do dokumentacji.

### 10.9. Błąd parsowania wejścia

1. Sprawdź, czy plik powstał z `depcruise -T json`.
2. Sprawdź, czy plik nie jest pusty.
3. Wygeneruj plik ponownie i powtórz polecenie.

### 10.10. Kontrola przed oddaniem

1. Sprawdź, czy JSON jest aktualny.
2. Sprawdź, czy raporty i grafy powstały.
3. Zapisz parametry w raporcie dostawy.

### 10.11. Sprzątanie

1. Usuń pliki pośrednie z katalogu roboczego poleceniem `rm`.
2. Zostaw artefakty potrzebne w dokumentacji projektu.

### 10.12. Porównanie dwóch analiz

1. Zapisz wynik JSON przed zmianą i po zmianie.
2. Wygeneruj raport `err` z obu plików.
3. Porównaj liczbę i treść naruszeń.
4. Zapisz wnioski w opisie zmiany.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| wynik JSON | zapisany wynik analizy `depcruise -T json` |
| `err` | format tekstowy z naruszeniami |
| `err-html` | raport HTML |
| `dot` | format grafu dla Graphviz |
| `mermaid` | format grafu w Markdown |
| `archi` | graf zwinięty do katalogów |
| `d2` | format grafu języka D2 |
| `--focus` | filtr pokazujący wskazane moduły z sąsiadami |
| `--collapse` | filtr zwijający moduły do katalogów |
| `-e` | opcja zwracająca kod błędu przy naruszeniach |

## 12. Najczęstsze pytania

**Czym różni się od `depcruise`?**
`depcruise` analizuje kod; `depcruise-fmt` formatuje zapisany wynik.

**Jakie wejście przyjmuje?**
Plik JSON z `depcruise -T json`.

**Jakie formaty obsługuje?**
`err`, `err-html`, `dot`, `mermaid`, `archi`, `d2`.

**Dlaczego kod wyjścia to 0 mimo naruszeń?**
Brakuje opcji `-e`.

**Jak zapisać wynik do pliku?**
Opcją `-f PLIK`.

**Jak ograniczyć duży graf?**
`--collapse` lub `--focus`.

**Czy program rysuje obrazy?**
Nie. Obrazy rysuje Graphviz (`dot -T svg`).

**Czy analizuje kod ponownie?**
Nie. Korzysta z zapisanego wyniku.

**Kiedy użyć `depcruise-fmt`?**
Gdy potrzebujesz kilku widoków z jednej analizy lub raportu z gotowego pliku wyników.

**Kiedy nie używać?**
Gdy potrzebujesz jednego formatu: podaj wtedy od razu `-T` w `depcruise`.

**Gdzie zapisać wyniki?**
W katalogu projektu lub w `$TMPDIR`.

**Czy program wymaga sieci?**
Nie.

## 13. Lista kontrolna przed oddaniem

- [ ] Plik JSON pochodzi z bieżącej analizy.
- [ ] Wybrano właściwy format.
- [ ] Duże grafy ograniczono filtrami.
- [ ] Bramka CI używa `-e`.
- [ ] Raporty i grafy nie są puste.
- [ ] Obrazy grafów utworzył Graphviz.
- [ ] Wyniki zapisano w katalogu projektu.
- [ ] Parametry zapisano w raporcie dostawy.
- [ ] Pliki pośrednie usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/formaty-i-filtry.md](references/formaty-i-filtry.md) | gdy dobierasz format, filtry albo kod wyjścia |
| [references/wynik-json-ci-i-pulapki.md](references/wynik-json-ci-i-pulapki.md) | gdy zapisujesz JSON, budujesz raport w CI lub diagnozujesz błąd parsowania |
| [assets/projekt-probny/.dependency-cruiser.cjs](assets/projekt-probny/.dependency-cruiser.cjs) | reguły projektu próbnego: warstwy, cykle, sieroty |
| [assets/projekt-probny/src/ui/widok.js](assets/projekt-probny/src/ui/widok.js) | moduł UI importujący warstwę danych na skróty |
| [assets/projekt-probny/src/domena/faktura.js](assets/projekt-probny/src/domena/faktura.js) | moduł domeny, część cyklu z warstwą danych |
| [assets/projekt-probny/src/dane/repo.js](assets/projekt-probny/src/dane/repo.js) | moduł danych, część cyklu z domeną |
| [assets/projekt-probny/src/sierota.js](assets/projekt-probny/src/sierota.js) | moduł osierocony bez importów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `depcruise-fmt` · danaco-id-0686 · plik `SKILL.md`
