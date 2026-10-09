---
name: joern-parse
description: "joern-parse: buduje z kodu źródłowego graf własności kodu CPG (plik cpg.bin) dla konsoli joern, Joern 4.0.640 na JDK 21. Frontendy C/C++, Java, Kotlin, JS/TS, Python, Go, PHP, C#, Ruby, Swift, Rust, LLVM oraz binariów przez Ghidrę, lista przez --list-languages. Sięgaj po ten skill przy zleceniach: zbuduj graf kodu CPG przed zapytaniami w joern, jednorazowa analiza dużego repozytorium a potem wiele zapytań, wymuś frontend języka (--language pythonsrc), przygotuj cpg.bin w skrypcie lub CI bez interaktywnej powłoki. Szybki skan wzorcami to zadanie dla semgrep, gotowe reguły dla joern-scan."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program joern-parse (Joern): Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie joern-parse; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0067
  program: joern-parse
  dziedzina: bezpieczenstwo
  plik: SKILL.md
  wersja-programu: "4.0.640"
---

# joern-parse — budowa grafu własności kodu (CPG)

Polecenie `joern-parse` jest samodzielnym krokiem budowy grafu własności kodu (Code Property
Graph, CPG) w rodzinie Joern. Z kodu źródłowego tworzy plik binarny `cpg.bin`, który potem
otwiera konsola `joern` (zapytania CPGQL), czytają `joern-scan` i serwer REST. Graf łączy drzewo
składniowe, graf przepływu sterowania, graf zależności danych i graf wywołań.

Warto użyć `joern-parse`, gdy graf ma powstać w skrypcie lub CI bez uruchamiania interaktywnej
powłoki, gdy jest wiele zapytań do jednego kodu albo gdy trzeba wymusić język źródła.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `joern-parse`, jak go wywoływać, jak sprawdzić
wynik i jakie są pułapki. Pliki tematyczne, skrypt i dane przykładowe są wymienione w sekcji
„Pliki paczki” na końcu.

## 1. Do czego służy `joern-parse`

- Graf kodu CPG przed zapytaniami w `joern`.
- Jednorazowa analiza dużego repozytorium, potem wiele zapytań na tym samym grafie.
- Wymuszenie frontendu języka (`--language pythonsrc`), gdy automatyczny wybór zawodzi.
- Budowa grafu w skrypcie lub CI bez interaktywnej powłoki.
- Osobne grafy dla poszczególnych języków w projekcie wielojęzycznym.

Frontendy obejmują C/C++, Java, Kotlin, JS/TS, Python, Go, PHP, C#, Ruby, Swift, Rust, kod
pośredni LLVM oraz binaria przez Ghidrę. Pełna lista: `joern-parse --list-languages`.

## 2. Kiedy inny program zamiast `joern-parse`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Szybki skan wzorcami | `semgrep` | nie wymaga budowy grafu |
| Zapytania o przepływ danych | `joern` | `joern-parse` tylko buduje graf |
| Gotowe reguły podatności | `joern-scan` | buduje graf i skanuje w jednym kroku |
| Szeroki skan SAST | `semgrep`, `codeql` | więcej reguł |
| Graf budowany wewnątrz skryptu | `importCode` w skrypcie `joern` | bez osobnego pliku |

Wybierz `joern-parse`, gdy potrzebujesz pliku grafu do ponownego użycia.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `joern-parse`, plik `/danaco-nexus/danaco-programs/bin/joern-parse` |
| Wersja | Joern 4.0.640 |
| Środowisko | JDK 21 |
| Dział | bezpieczeństwo |
| Wywołanie | `joern-parse src/ --language pythonsrc -o cpg.bin` |
| Sprawdzenie działania | `joern-parse --list-languages` |
| Powiązane | `joern`, `joern-scan` |
| Serwer | tylko danaco-nexus |

Pliki wynikowe zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty
do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
joern-parse --list-languages
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-parse kod_c -o cpg.bin < /dev/null
```

Pierwszy wiersz sprawdza polecenie i pokazuje dostępne frontendy. Dwa kolejne budują graf z
przykładowego pliku C. Po sukcesie `joern-parse` wypisuje `Successfully wrote graph to: ...`, a
plik `cpg.bin` ma rozmiar rzędu dziesiątek kilobajtów.

## 5. Opcje

| Opcja | Znaczenie |
|---|---|
| `[input]` | plik albo katalog ze źródłami; język jest zgadywany z rozszerzeń |
| `-o`, `--output` | nazwa pliku wynikowego; bez tej opcji `cpg.bin` w katalogu bieżącym |
| `--language` | wymuszony język źródła; dozwolone wartości w `--list-languages` |
| `--namespaces` | tylko wskazane przestrzenie nazw (lista rozdzielona przecinkami) |
| `--list-languages` | wypisuje obsługiwane frontendy i kończy działanie |

Przykłady wywołań:

```bash
joern-parse kod_c                                  # cpg.bin w katalogu bieżącym
joern-parse kod_c -o cpg-projekt.bin               # własna nazwa pliku
joern-parse src --language pythonsrc -o cpg.bin    # wymuszony frontend
```

Opcji `--namespaces` nie sprawdzono na serwerze w tej paczce. Po jej użyciu porównaj rozmiar grafu
z grafem bez ograniczenia.

## 6. Skrypt `scripts/zbuduj-cpg.sh`

Opakowanie `joern-parse`, które sprawdza wynik i podaje rozmiar pliku:

```bash
bash $SKILL_DIR/scripts/zbuduj-cpg.sh kod_c cpg.bin c
```

| Argument | Domyślnie | Działanie |
|---|---|---|
| 1. katalog | wymagany | katalog ze źródłami |
| 2. plik wyjściowy | `cpg.bin` | ścieżka grafu |
| 3. język | brak | wartość `--language`; bez niej wybór automatyczny |

Wynik poprawny: wiersz `cpg-zapisany: cpg.bin (<rozmiar> B)`. Gdy plik nie powstał lub jest pusty,
skrypt kończy się kodem 1 i komunikatem `BŁĄD: plik ... nie powstał albo jest pusty`.

## 7. Wybór języka

Bez opcji `--language` frontend jest wybierany po rozszerzeniach plików. Podaj `--language`, gdy:

1. projekt miesza kilka języków (zbuduj osobny graf dla każdego);
2. automatyczny wybór daje graf pusty albo niepełny;
3. są dwa warianty frontendu dla języka (`python` i `pythonsrc`, `csharp` i `csharpsrc`).

Lista 18 wpisów (Joern 4.0.640): `swiftsrc`, `csharpsrc`, `golang`, `csharp`, `java`,
`pythonsrc`, `php`, `rubysrc`, `c`, `kotlin`, `javascript`, `python`, `rust`, `jssrc`, `abap`,
`ghidra`, `llvm`, `newc`. Przypisanie wpisów do języków i postępowanie przy mieszanych projektach:
`references/frontendy-i-jezyki.md`.

## 8. Typowy przebieg

1. Ustal katalogi z kodem do analizy (tylko potrzebne; sekcja 10).
2. Sprawdź listę frontendów: `joern-parse --list-languages`.
3. Zbuduj graf: `joern-parse katalog -o cpg-projekt.bin < /dev/null`.
4. Potwierdź wynik: komunikat `Successfully wrote graph to` i niepusty plik.
5. Użyj grafu: `joern cpg-projekt.bin` (praca człowieka), skrypt `.sc` albo serwer REST (skill `joern`).
6. Po zmianie źródeł zbuduj graf od nowa.
7. Usuń grafy, które nie są częścią wyniku.

Opis dalszych kroków i porównanie z `importCode`: `references/po-budowie-grafu.md`.

## 9. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR`
wskazuje katalog tej paczki. Każde uruchomienie JVM trwa kilkanaście sekund, dlatego przepisy
mają limit czasu 600 s.

### Przepis 1: lista obsługiwanych frontendów

```bash przepis
joern-parse --list-languages < /dev/null 2>&1
# oczekiwane: pythonsrc
# oczekiwane: golang
# oczekiwane: kotlin
# limit: 600
```

### Przepis 2: graf z kodu C

Graf z jednego pliku C. Po sukcesie `joern-parse` wypisuje komunikat o zapisie, a plik jest niepusty.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-parse kod_c -o cpg.bin < /dev/null 2>&1
test -s cpg.bin && echo cpg-niepusty
# oczekiwane: Successfully wrote graph to
# oczekiwane: cpg-niepusty
# limit: 600
```

### Przepis 3: skrypt opakowujący

Skrypt sprawdza wynik i podaje rozmiar pliku.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
bash $SKILL_DIR/scripts/zbuduj-cpg.sh kod_c cpg-c.bin c 2>&1
# oczekiwane: cpg-zapisany: cpg-c.bin
# limit: 600
```

### Przepis 4: nazwa domyślna cpg.bin

Bez opcji `-o` wynik trafia do pliku `cpg.bin` w katalogu bieżącym.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-parse kod_c < /dev/null >/dev/null 2>&1
test -s cpg.bin && echo domyslny-cpg-bin
# oczekiwane: domyslny-cpg-bin
# limit: 600
```

### Przepis 5: wymuszony frontend Pythona

Mały program w Pythonie i graf z frontendem `pythonsrc`. Rejestr programów podaje tę formę
wywołania jako przykład.

```bash przepis
mkdir src
cat > src/przyklad.py <<'PYTHON'
import os


def uruchom(polecenie):
    os.system(polecenie)


uruchom(input())
PYTHON
joern-parse src --language pythonsrc -o cpg-py.bin < /dev/null >/dev/null 2>&1
test -s cpg-py.bin && echo cpg-pythona-niepusty
# oczekiwane: cpg-pythona-niepusty
# limit: 600
```

### Przepis 6: rozmiar grafu

Graf z kilkuwierszowego programu ma rzędu dziesiątek kilobajtów. Próg 1000 bajtów odróżnia graf
poprawny od pliku pustego lub uciętego.

```bash przepis
mkdir kod_c && cp $SKILL_DIR/assets/podatny.c kod_c/
joern-parse kod_c -o cpg.bin < /dev/null >/dev/null 2>&1
test "$(stat -c %s cpg.bin)" -gt 1000 && echo rozmiar-grafu-wiekszy-niz-1000-B
# oczekiwane: rozmiar-grafu-wiekszy-niz-1000-B
# limit: 600
```

### Przepis 7: graf w kolejce dla dużego repozytorium

```bash przepis-bez-uruchomienia
# powód: ilustruje kolejkowanie dużych analiz, wynik zależy od wielkości repozytorium
flock "$TMPDIR/joern-parse.blokada" nice -n 19 ionice -c3 timeout 3600 \
  joern-parse katalog -o cpg-projekt.bin < /dev/null
```

### Przepis 8: zawężenie do przestrzeni nazw

```bash przepis-bez-uruchomienia
# powód: opcja --namespaces nie została sprawdzona na serwerze w tej paczce
joern-parse src --language java --namespaces pl.przyklad.modul -o cpg-modul.bin < /dev/null
```

## 10. Czas i pamięć

| Zasada | Powód |
|---|---|
| Podawaj tylko potrzebne katalogi | czas i pamięć rosną szybko z rozmiarem źródeł |
| Najpierw próba na jednym katalogu | pomiar czasu przed rozszerzeniem zakresu |
| Limit czasu przez `timeout` | zawieszony proces JVM nie zostaje na serwerze |
| Kolejka przez `flock` i niski priorytet | serwer jest współdzielony |
| Przy braku pamięci zawęź zakres | konsola `joern` potrzebuje kilku GB RAM na duże projekty |

Narzut startowy JVM to kilkanaście sekund niezależnie od rozmiaru kodu. Szczegóły, nazwy plików
wynikowych i porządek po pracy: `references/duze-repozytoria.md`.

## 11. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Graf pusty albo bardzo mały | frontend nie rozpoznał plików | `--language` z listy `--list-languages` |
| Graf obejmuje tylko część projektu | mieszane języki | osobny graf dla każdego języka |
| Brak pamięci albo bardzo długa budowa | zbyt duży zakres | tylko potrzebne katalogi; osobne grafy modułów |
| Nowy graf nadpisał stary | domyślna nazwa `cpg.bin` | `-o cpg-projekt.bin` |
| Stary graf po zmianie kodu | graf nie śledzi zmian | zbuduj od nowa |
| Skrypt powłoki wisi | polecenie czeka na wejście | `< /dev/null` |
| Zapis do `~` odrzucony | katalog domowy zamknięty | pliki w projekcie albo `$TMPDIR` |
| Nieznana wartość `--language` | pomyłka w nazwie | `joern-parse --list-languages` |
| Wersje frontendu dają różne grafy | `python` i `pythonsrc` to różne frontendy | porównaj liczbę metod w obu grafach |
| Proces JVM został po przerwaniu | brak limitu czasu | zatrzymaj po PID; w przyszłości `timeout` |

## 12. Weryfikacja wyniku

1. Komunikat `Successfully wrote graph to: ...` w wyjściu.
2. Plik wynikowy istnieje i nie jest pusty (`test -s`); kilkuwierszowy program daje plik rzędu
   70 kB.
3. Graf zawiera znane funkcje z kodu: zapytanie kontrolne `cpg.method.name.l` w skrypcie `joern`.
4. Liczba metod w grafie jest zgodna z oczekiwaniem; graf znacznie mniejszy oznacza zwykle złą
   rozpoznaną część projektu.
5. Nazwa pliku mówi, czego dotyczy graf; w katalogu nie ma nadpisanych grafów.
6. Wejście do polecenia było przekierowane (`< /dev/null`), a limit czasu ustawiony dla dużych
   zakresów.
7. Nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.

## 13. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Zbuduj graf kodu tego projektu” | `joern-parse katalog -o cpg-projekt.bin`, potem weryfikacja z sekcji 12 |
| „Zrób analizę dużego repozytorium, potem kilka zapytań” | graf raz, zapytania w skillu `joern` |
| „Projekt jest w Pythonie i JavaScripcie” | dwa grafy: `--language pythonsrc` i `--language jssrc` |
| „Graf wyszedł pusty” | sprawdź `--list-languages` i wskaż `--language` |
| „Jakie języki obsługuje Joern?” | `joern-parse --list-languages` |
| „Zbuduj graf w CI” | `joern-parse` z `< /dev/null`, limit czasu, kod wyjścia kroku |
| „Przeskanuj kod gotowymi regułami” | `joern-scan`, nie `joern-parse` |

## 14. Lista kontrolna

1. Zakres kodu zawężony do potrzebnych katalogów.
2. Język wskazany, jeśli projekt jest mieszany albo wybór automatyczny zawodzi.
3. Plik grafu ma nazwę od projektu.
4. Graf sprawdzony (komunikat, niepusty plik, znane funkcje).
5. Uruchomienie z `< /dev/null` i limitem czasu dla dużych zakresów.
6. Grafy zbędne po pracy usunięte przez `rm`.
7. Wynik opisany w raporcie: katalogi, język, polecenie, rozmiar grafu.

## 15. Jak czytać wyjście polecenia

| Fragment wyjścia | Znaczenie |
|---|---|
| wiersze `[INFO] Start of pass ...` | kolejne przebiegi budowy grafu; ich obecność oznacza, że graf powstaje |
| `Successfully wrote graph to: ...` | graf zapisano w podanym pliku; jedyny wiersz, który potwierdza sukces |
| ostrzeżenia o nieobsługiwanych konstrukcjach | część kodu mogła nie trafić do grafu; sprawdź pokrycie |
| brak wiersza o zapisie i kod wyjścia różny od 0 | budowa zakończyła się błędem; graf nie istnieje |

Nie zakładaj sukcesu na podstawie samego kodu wyjścia. Sprawdź komunikat o zapisie i obecność
niepustego pliku. Skrypt `zbuduj-cpg.sh` robi drugie sprawdzenie automatycznie.

## 16. Układ katalogów roboczych

Przykładowy układ dla projektu z jednym językiem:

```
projekt/
  src/                  kod źródłowy do analizy (tylko do odczytu)
  analiza/
    cpg-projekt.bin     graf zbudowany przez joern-parse
    zapytania/          skrypty .sc z pytaniami (skill joern)
    wyniki/             wyniki zapytań do raportu
```

Zasady:

- grafy i wyniki leżą w katalogu projektu albo w `$TMPDIR`, nie w `~`;
- katalog `src/` pozostaje nietknięty: `joern-parse` tylko czyta źródła;
- skrypty zapytań trzymaj obok grafu, z opisem pytania w pierwszym wierszu.

## 17. Nazwy plików grafów

| Sytuacja | Nazwa |
|---|---|
| jeden projekt, jeden język | `cpg-projekt.bin` |
| projekt wielojęzyczny | `cpg-projekt-py.bin`, `cpg-projekt-js.bin` |
| moduł dużego repozytorium | `cpg-modul.bin` |
| próba lub wersja z innej gałęzi | nazwa projektu i krótkie oznaczenie gałęzi |

Nie używaj nazw `cpg.bin`, gdy w katalogu może powstać więcej niż jeden graf, bo domyślna nazwa
łatwo nadpisuje poprzedni wynik.

## 18. Kiedy odświeżyć graf

Graf jest zapisem kodu z chwili budowy. Zbuduj go od nowa, gdy:

1. zmieniono pliki źródłowe objęte analizą;
2. zmieniono zakres katalogów albo wartość `--language`;
3. analiza ma dotyczyć innej gałęzi lub rewizji;
4. poprzednia budowa zakończyła się błędem albo została przerwana;
5. wynik zapytań nie zgadza się z kodem, który widzisz w pliku.

Nie odświeżaj grafu, gdy kod się nie zmienił: budowa jest najdroższym krokiem rodziny Joern.

## 19. Projekt wielojęzyczny: przykład

Projekt ma część serwerową w Pythonie (`serwer/`) i część przeglądarkową w JavaScripcie
(`klient/`). Dwa grafy budujesz osobno (ilustracja, bez uruchomienia):

```bash
joern-parse serwer --language pythonsrc -o analiza/cpg-projekt-py.bin < /dev/null
joern-parse klient --language jssrc -o analiza/cpg-projekt-js.bin < /dev/null
```

Zapytania o przepływ danych wykonujesz osobno na każdym grafie. Przepływ przez granicę języków
(żądanie z klienta do serwera) nie jest widoczny w żadnym z nich: opisz to ograniczenie w raporcie.

## 20. Raport z budowy grafu

Raport dla właściciela zawiera:

1. katalogi objęte grafem i te pominięte, z powodem;
2. język albo frontend (wartość `--language` lub informację o wyborze automatycznym);
3. polecenie, którym zbudowano graf (do powtórzenia);
4. wersję Joern (4.0.640);
5. czas budowy i rozmiar pliku;
6. wynik sprawdzenia grafu (komunikat o zapisie, niepusty plik, znane funkcje);
7. zastrzeżenia: pominięte typy plików, ostrzeżenia parsera, kod generowany;
8. następny krok (zapytania w `joern`, skan w `joern-scan`).

## 21. Drzewo diagnostyczne

Gdy budowa grafu się nie udaje, przejdź pytania po kolei:

1. Czy `joern-parse --list-languages` działa? Jeśli nie, polecenie jest niedostępne: zgłoś brak.
2. Czy katalog wejściowy istnieje i zawiera pliki źródłowe? Jeśli nie, popraw ścieżkę.
3. Czy rozszerzenia plików odpowiadają jednemu frontendowi? Jeśli nie, wskaż `--language`.
4. Czy wartość `--language` jest na liście z punktu 1? Jeśli nie, popraw nazwę.
5. Czy budowa kończy się brakiem pamięci albo przekroczeniem limitu? Zawęź zakres katalogów.
6. Czy plik wynikowy powstał, ale jest mały? Sprawdź pokrycie zapytaniem kontrolnym w `joern`.
7. Czy proces wisi? Dodaj `< /dev/null` i `timeout`.

## 22. Pytania i odpowiedzi

**Czy `joern-parse` uruchamia kod, który analizuje?** Nie. Czyta pliki źródłowe i buduje z nich graf;
analiza jest statyczna.

**Czy trzeba kompilować projekt przed budową grafu?** Nie. Graf powstaje ze źródeł, nie z
programu skompilowanego (wyjątek to frontendy `ghidra` i `llvm`, które czytają binaria i kod pośredni).

**Czy jeden graf może obejmować kilka projektów?** Technicznie tak, jeśli podasz wspólny katalog
nadrzędny, ale wyniki zapytań mieszają wtedy kod różnych projektów. Dla czytelnych wyników
buduj osobny graf dla każdego projektu.

**Co z plikami, których frontend nie zna?** Są pomijane. Dlatego po budowie sprawdź, czy graf
zawiera znane funkcje z kodu, a w raporcie wymień typy plików, których nie objęto.

**Ile kosztuje budowa w porównaniu z zapytaniami?** Budowa jest najdroższym krokiem rodziny
Joern. Zapytania na gotowym grafie są tańsze, ale każde uruchomienie `joern` ma narzut startu JVM.

**Czy graf można przenieść na inny serwer?** Plik jest zwykłym plikiem binarnym, ale wersja
Joern, która go czyta, powinna być zgodna z wersją, która go zbudowała (4.0.640). Przy
niepewności zbuduj graf od nowa na docelowym serwerze.

**Czy można budować graf równolegle dla kilku katalogów?** Można, ale każdy proces to ciężka
JVM. Na serwerze współdzielonym uruchamiaj budowy kolejno przez `flock`, nie równolegle.

## 23. Zasady bezpieczeństwa

- Kod klienta jest poufny: grafy i wyniki zostają na serwerze, w katalogu projektu.
- Graf zawiera strukturę i fragmenty kodu; traktuj plik `cpg-*.bin` jak kod źródłowy.
- Nie wysyłaj grafów ani wyników poza serwer bez decyzji właściciela.
- Nie zapisuj grafów w `~`, w `/danaco-nexus/danaco-programs` ani w katalogach współdzielonych.
- Grafy zbędne po pracy usuń przez `rm`.

## 24. Licencja programu

- Joern (w tym `joern-parse`): Apache License 2.0.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 25. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/frontendy-i-jezyki.md](references/frontendy-i-jezyki.md) | gdy budujesz graf dla innego języka niż C, mieszanego projektu albo wybierasz `--language` |
| [references/duze-repozytoria.md](references/duze-repozytoria.md) | gdy graf dużego repozytorium trwa długo, brakuje pamięci albo planujesz wiele zapytań |
| [references/po-budowie-grafu.md](references/po-budowie-grafu.md) | gdy graf już jest i wybierasz konsolę, skan, serwer lub porównujesz z `importCode` |
| [scripts/zbuduj-cpg.sh](scripts/zbuduj-cpg.sh) | gdy chcesz zbudować graf i od razu sprawdzić wynik |
| [assets/podatny.c](assets/podatny.c) | gdy potrzebujesz małego kodu C do próby budowy grafu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-parse` · danaco-id-0067 · plik `SKILL.md`
