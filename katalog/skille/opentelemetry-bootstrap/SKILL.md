---
name: opentelemetry-bootstrap
description: "Wykrywa biblioteki Pythona zainstalowane we własnym środowisku i wypisuje pasujące pakiety instrumentacji OpenTelemetry (opentelemetry-bootstrap 0.58b0 ze środowiska semgrep, opcja -a requirements). Sięgaj po opentelemetry-bootstrap przy „lista pakietów opentelemetry-instrumentation do requirements”, „które biblioteki Pythona mają gotową instrumentację OpenTelemetry”, „czego brakuje, by aplikacja miała ślady”. Zależności projektu nie widzi, a -a install pisze do katalogu root: dla projektu zainstaluj opentelemetry-distro i opentelemetry-exporter-otlp w jego venv i uruchom polecenie stamtąd."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program opentelemetry-bootstrap: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0314
  program: opentelemetry-bootstrap
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.58b0"
---

# opentelemetry-bootstrap — pakiety instrumentacji OpenTelemetry

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Składnia i tryby
5. Interpretacja wyniku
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

Polecenie `opentelemetry-bootstrap` w wersji 0.58b0 sprawdza, jakie biblioteki Pythona są zainstalowane w jego własnym środowisku.
Dla każdej biblioteki, która ma gotową instrumentację OpenTelemetry, wypisuje pasujący pakiet `opentelemetry-instrumentation-<biblioteka>`.

Opcja `-a requirements` wypisuje listę w postaci nadającej się do pliku wymagań.
Opcja `-a install` instaluje te pakiety do środowiska.

To polecenie jest skryptem z zależności środowiska `semgrep` (pakiet `opentelemetry-instrumentation`), a nie celowo zainstalowanym programem.
Widzi wyłącznie pakiety tego środowiska.
Może zniknąć przy jego przebudowie.

### Kiedy użyć `opentelemetry-bootstrap`

- potrzebujesz listy pakietów `opentelemetry-instrumentation-*` do pliku wymagań;
- chcesz wiedzieć, które biblioteki Pythona mają gotową instrumentację OpenTelemetry;
- sprawdzasz, czego brakuje, by aplikacja miała ślady (z venv projektu).

### Kiedy nie używać wersji z `PATH`

- Lista dotyczy środowiska `semgrep`, a nie zależności aplikacji.
- Tryb `-a install` z `PATH` próbuje instalować do środowiska należącego do root i kończy się błędem uprawnień.
- Dla projektu dodaj `opentelemetry-distro` i `opentelemetry-exporter-otlp` do jego venv i uruchom `opentelemetry-bootstrap -a install` stamtąd.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| Uruchomienie aplikacji ze śledzeniem | `opentelemetry-instrument` | osobny skill; konfiguracja przez zmienne `OTEL_*` |
| Zarządzanie venv i zależnościami projektu | `uv` | `uv add opentelemetry-distro opentelemetry-exporter-otlp` |
| Podgląd i przeszukiwanie śladów | `jaeger` | odbiorca OTLP |
| Lista pakietów dla aplikacji z własnym venv | `opentelemetry-bootstrap` z tego venv | wersja z `PATH` nie widzi zależności projektu |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/opentelemetry-bootstrap` |
| Środowisko | `/danaco-nexus/danaco-programs/bezpieczenstwo/semgrep/srodowisko` |
| Wersja | 0.58b0 |
| Opis w rejestrze | `danaco-id-0314`, dział `devops` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.

### Co widzi polecenie

- Widzi pakiety środowiska `semgrep`.
- Nie widzi venv projektu.
- Nie czyta pliku wymagań projektu.

## 4. Składnia i tryby

```
opentelemetry-bootstrap -a requirements
opentelemetry-bootstrap -a install
```

| Wywołanie | Działanie | Zmienia system |
|---|---|---|
| `opentelemetry-bootstrap -a requirements` | wypisuje listę pakietów instrumentacji | nie, tylko odczyt |
| `opentelemetry-bootstrap -a install` | instaluje pakiety do środowiska, z którego uruchomiono polecenie | tak |

### Zasady użycia

- Z `PATH` używaj wyłącznie trybu `-a requirements`.
- Tryb `-a install` uruchamiaj tylko z venv projektu.
- Wynik trybu `requirements` przekieruj do pliku, jeśli ma trafić do wymagań: `opentelemetry-bootstrap -a requirements > wymagania-otel.txt`.

### Co dokładnie robi polecenie

Polecenie sprawdza, jakie biblioteki Pythona są zainstalowane w jego własnym środowisku.
Dla każdej biblioteki z gotową instrumentacją OpenTelemetry wypisuje pasujący pakiet `opentelemetry-instrumentation-<biblioteka>`.

Trzy rzeczy wynikają z tego opisu:

- polecenie patrzy na środowisko, z którego zostało uruchomione, a nie na bieżący katalog ani na plik wymagań;
- wynik zależy od zainstalowanych bibliotek, więc w innym środowisku będzie inny;
- polecenie nie wie nic o zależnościach aplikacji, jeśli aplikacja ma osobne venv.

Wersja z `PATH` pochodzi ze środowiska `semgrep`.
To środowisko ma swój własny zestaw bibliotek, więc lista z `PATH` opisuje to środowisko, a nie aplikację.

### Tryb `-a requirements`

- Tylko odczyt: nic nie jest instalowane ani zapisywane poza standardowym wyjściem.
- Wynik zawiera wiersze w postaci `nazwa-pakietu==wersja`, na przykład `opentelemetry-instrumentation-asyncio==0.58b0`.
- Bezpieczny do uruchamiania z `PATH` na serwerze współdzielonym.
- Służy do sprawdzenia, które biblioteki mają gotową instrumentację.

### Tryb `-a install`

- Instaluje do środowiska, z którego uruchomiono polecenie.
- Z `PATH` próbuje instalować do środowiska `semgrep`, które należy do root, i kończy się błędem uprawnień.
- Uruchamiaj go wyłącznie z venv projektu (opis w `references/srodowisko-projektu.md`).

### Praca z wynikiem

Zapis listy do pliku:

```
opentelemetry-bootstrap -a requirements > wymagania-otel.txt
```

Plik zawiera wiersze `nazwa==wersja`, które można przekazać menedżerowi pakietów projektu.

Policzenie pakietów:

```
grep -c '^opentelemetry-instrumentation-' wymagania-otel.txt
```

Wyłuskanie samych nazw, na przykład do porównania z listą zależności aplikacji:

```
sed 's/==.*//' wymagania-otel.txt
```

Sprawdzenie, czy dana instrumentacja jest na liście:

```
grep -x 'opentelemetry-instrumentation-asyncio' nazwy.txt
```

### Czego polecenie nie widzi

| Sytuacja | Skutek |
|---|---|
| biblioteka jest tylko w venv projektu | polecenie z `PATH` jej nie widzi, więc nie wypisze jej instrumentacji |
| biblioteka jest w środowisku `semgrep`, ale nie w aplikacji | polecenie wypisze instrumentację, której aplikacja nie potrzebuje |
| plik `requirements.txt` projektu | polecenie go nie czyta |
| biblioteka nie ma gotowej instrumentacji | polecenie nic o niej nie wypisze |

Wniosek praktyczny: lista z `PATH` nie odpowiada zależnościom aplikacji.
Do listy dla aplikacji uruchom polecenie z jej venv.

### Zależność od innych poleceń

- Pakiety z listy działają dopiero razem z `opentelemetry-distro`, które konfiguruje SDK, i z poleceniem `opentelemetry-instrument`, które uruchamia aplikację ze śledzeniem.
- Eksport śladów przez OTLP wymaga pakietu `opentelemetry-exporter-otlp`.
- Zarządzanie pakietami w venv projektu należy do programu `uv`.

### Typowe sytuacje

#### Aplikacja nie ma żadnych śladów mimo uruchomienia pod instrumentacją

- Sprawdź, jakim interpreterem uruchomiono aplikację.
- Wersja `opentelemetry-instrument` z `PATH` śledzi tylko interpreter środowiska `semgrep`.
- Aplikacja w innym Pythonie wymaga `opentelemetry-distro` w swoim venv.

#### Ślady są, ale bez spanów dla jednej biblioteki

- Brakuje pakietu `opentelemetry-instrumentation-<biblioteka>` dla tej biblioteki.
- Program śledzący nie ostrzega o tym.
- Uruchom `opentelemetry-bootstrap -a requirements` z venv projektu i porównaj listę.

#### Instalacja z `PATH` kończy się błędem

- Błąd uprawnień jest oczekiwany: środowisko `semgrep` należy do root.
- Nie podnoś uprawnień, tylko uruchom polecenie z venv projektu.

## 5. Interpretacja wyniku

Wynik trybu `requirements` to wiersze w postaci `nazwa-pakietu==wersja`.
Przykład potwierdzony w rejestrze: `opentelemetry-instrumentation-asyncio==0.58b0`.

Co z tego wynika:

- Każdy wiersz to pakiet instrumentacji pasujący do biblioteki zainstalowanej w środowisku.
- Wersja jest przypięta do wersji programu (0.58b0).
- Brak wiersza dla biblioteki oznacza, że biblioteka nie ma gotowej instrumentacji albo nie jest zainstalowana w tym środowisku.
- Lista z `PATH` opisuje środowisko `semgrep`, a nie aplikację.

Kod wyjścia przy poprawnym odczycie wynosi 0.

## 6. Przepisy

Przepisy działają w pustym katalogu.
Nie wymagają plików wejściowych, bo polecenie czyta swoje środowisko.

### 6.1. Czy lista zawiera pakiety instrumentacji

```bash przepis
opentelemetry-bootstrap -a requirements | grep -q opentelemetry-instrumentation- && echo lista-pakietow
# oczekiwane: lista-pakietow
```

To jest próba działania zapisana w rejestrze.

### 6.2. Zapis listy do pliku wymagań

```bash przepis
opentelemetry-bootstrap -a requirements > wymagania-otel.txt
test -s wymagania-otel.txt && echo plik-utworzony
# oczekiwane: plik-utworzony
```

### 6.3. Pakiet znany z rejestru na liście

```bash przepis
opentelemetry-bootstrap -a requirements > wymagania-otel.txt
grep -o 'opentelemetry-instrumentation-asyncio==0.58b0' wymagania-otel.txt
# oczekiwane: opentelemetry-instrumentation-asyncio==0.58b0
```

### 6.4. Same nazwy pakietów bez wersji

```bash przepis
opentelemetry-bootstrap -a requirements > wymagania-otel.txt
sed 's/==.*//' wymagania-otel.txt > nazwy-otel.txt
grep -x 'opentelemetry-instrumentation-asyncio' nazwy-otel.txt
# oczekiwane: opentelemetry-instrumentation-asyncio
```

### 6.5. Powtarzalność wyniku

```bash przepis
opentelemetry-bootstrap -a requirements > pierwsza.txt
opentelemetry-bootstrap -a requirements > druga.txt
cmp -s pierwsza.txt druga.txt && echo wynik-powtarzalny
# oczekiwane: wynik-powtarzalny
```

### 6.6. Liczba pakietów na liście

```bash przepis
opentelemetry-bootstrap -a requirements > wymagania-otel.txt
liczba=$(grep -c '^opentelemetry-instrumentation-' wymagania-otel.txt)
test "$liczba" -gt 0 && echo lista-niepusta
# oczekiwane: lista-niepusta
```

### 6.7. Instalacja w venv projektu

```bash przepis-bez-uruchomienia
# powód: pobiera pakiety z sieci i zmienia venv projektu; z PATH kończy się błędem uprawnień
uv add opentelemetry-distro opentelemetry-exporter-otlp
opentelemetry-bootstrap -a install
OTEL_SERVICE_NAME=sklep opentelemetry-instrument python aplikacja.py
```

Trzy polecenia wykonuj z katalogu projektu, tak by `opentelemetry-bootstrap` i `opentelemetry-instrument` pochodziły z jego venv, a nie z `PATH`.

### 6.8. Co sprawdzają przepisy

| Przepis | Co potwierdza |
|---|---|
| 6.1 | wynik zawiera pakiety `opentelemetry-instrumentation-*` |
| 6.2 | wynik daje się zapisać do niepustego pliku |
| 6.3 | na liście jest pakiet znany z rejestru, w wersji 0.58b0 |
| 6.4 | z wiersza `nazwa==wersja` da się wyłuskać samą nazwę |
| 6.5 | dwa odczyty z tego samego środowiska dają identyczny wynik |
| 6.6 | lista nie jest pusta |

## 7. Najczęstsze pułapki

Pełna tabela jest w `references/pulapki-i-weryfikacja.md`.
Najważniejsze:

- Widzi tylko pakiety środowiska `semgrep`, nie venv projektu; lista z `PATH` nie odpowiada zależnościom aplikacji.
- `-a install` próbuje instalować do środowiska `semgrep` należącego do root i kończy się błędem uprawnień; uruchamiaj z venv projektu.
- Instalacja pakietów nie włącza śledzenia; aplikację trzeba uruchomić pod `opentelemetry-instrument` tym samym interpreterem.
- Polecenie jest zależnością środowiska `semgrep` i może zniknąć przy jego przebudowie.

### Szybka tabela objawów

| Objaw | Pierwsza rzecz do sprawdzenia |
|---|---|
| lista nie zawiera biblioteki aplikacji | czy polecenie uruchomiono z venv projektu |
| błąd uprawnień przy `-a install` | czy to wersja z `PATH`; uruchom z venv projektu |
| po instalacji brak spanów | czy aplikacja działa pod `opentelemetry-instrument` tym samym interpreterem |
| polecenie nie istnieje | czy środowisko `semgrep` zostało przebudowane |

## 8. Weryfikacja wyniku

Wynik uznaj za sprawdzony, gdy:

- polecenie zakończyło się kodem 0;
- wynik zawiera co najmniej jeden wiersz zaczynający się od `opentelemetry-instrumentation-`;
- plik wymagań istnieje i nie jest pusty;
- lista pochodzi z właściwego środowiska.

Polecenia kontrolne i lista kontrolna: `references/pulapki-i-weryfikacja.md`.

## 9. Licencja programu

`opentelemetry-bootstrap` i pakiety OpenTelemetry są udostępniane na licencji Apache 2.0.

Licencja zezwala na:

- dowolne użycie, w tym komercyjne;
- modyfikację;
- redystrybucję.

Warunki: zachowanie noty licencyjnej i informacji o zmianach.
Licencja dotyczy programu, nie list ani śladów, które wytwarzasz.

## 10. Procedury krok po kroku

### 10.1. Sprawdzenie, które biblioteki mają instrumentację

1. Uruchom `opentelemetry-bootstrap -a requirements`.
2. Przekieruj wynik do pliku, jeśli chcesz go przeglądać lub porównywać.
3. Odczytaj wiersze `opentelemetry-instrumentation-*`.
4. Pamiętaj, że to lista środowiska `semgrep`.

### 10.2. Lista dla aplikacji z własnym venv

1. Przejdź do katalogu projektu i aktywuj jego venv.
2. Dodaj pakiety śledzenia: `uv add opentelemetry-distro opentelemetry-exporter-otlp`.
3. Uruchom `opentelemetry-bootstrap -a requirements` z venv i porównaj listę z zależnościami.
4. Zainstaluj brakujące: `opentelemetry-bootstrap -a install` z venv.

### 10.3. Włączenie śledzenia aplikacji

1. Wykonaj procedurę 10.2.
2. Ustaw `OTEL_SERVICE_NAME`.
3. Ustaw eksporter (`OTEL_TRACES_EXPORTER`) albo adres odbiorcy (`OTEL_EXPORTER_OTLP_ENDPOINT`).
4. Uruchom `opentelemetry-instrument python aplikacja.py` z venv projektu.
5. Sprawdź ślady w odbiorcy lub na konsoli.

### 10.4. Wyniki do pliku wymagań

1. Uruchom `opentelemetry-bootstrap -a requirements > wymagania-otel.txt` w venv projektu.
2. Sprawdź `test -s wymagania-otel.txt`.
3. Przekaż plik menedżerowi pakietów projektu.

### 10.5. Diagnoza listy niezgodnej z aplikacją

1. Ustal, z jakiego środowiska uruchomiono polecenie: `PATH` (środowisko `semgrep`) czy venv projektu.
2. Jeśli z `PATH`, powtórz odczyt z venv projektu.
3. Porównaj nazwy z listą zależności aplikacji (`sed 's/==.*//'` daje same nazwy).
4. Brakujące instrumentacje doinstaluj trybem `-a install` z venv projektu.
5. Uruchom aplikację pod `opentelemetry-instrument` tym samym interpreterem i sprawdź spany.

### 10.6. Zasady bezpiecznej pracy

- Z `PATH` uruchamiaj wyłącznie tryb `-a requirements`.
- Nie próbuj obchodzić błędu uprawnień przy `-a install`; zmień miejsce uruchomienia na venv projektu.
- Nie instaluj pakietów do środowiska `semgrep`, bo jest współdzielone i należy do root.
- Pliki wynikowe zapisuj w `$TMPDIR` albo w katalogu projektu.
- Nie traktuj listy z `PATH` jako opisu zależności aplikacji.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| instrumentacja | pakiet dodający spany do wywołań danej biblioteki |
| distro | pakiet `opentelemetry-distro` konfigurujący SDK |
| eksporter | pakiet wysyłający ślady, np. `opentelemetry-exporter-otlp` |
| `semgrep` | środowisko Pythona, z którego pochodzi polecenie |
| venv | własne środowisko wirtualne projektu |
| ślad, span | zapis przebiegu żądania i jego pojedyncza operacja |
| OTLP | protokół wysyłki śladów do odbiorcy |

## 12. Najczęstsze pytania

**Czy `-a requirements` coś instaluje?**
Nie. To tylko odczyt.

**Czy mogę uruchomić `-a install` z `PATH`?**
Nie. Próba instalacji do środowiska root kończy się błędem uprawnień.

**Dlaczego lista nie zawiera mojej biblioteki?**
Polecenie z `PATH` nie widzi venv projektu. Uruchom je z venv.

**Czy instalacja pakietów włącza ślady?**
Nie. Aplikację uruchamia `opentelemetry-instrument`.

**Czy polecenie jest trwałe?**
Niekoniecznie: jest zależnością środowiska `semgrep`.

**Jaka jest wersja?**
0.58b0, zgodna z `opentelemetry-instrument`.

**Czy lista jest zawsze taka sama?**
W tym samym środowisku tak. W innym środowisku wynik zależy od zainstalowanych bibliotek.

**Czy lista obejmuje każdą bibliotekę Pythona?**
Nie. Obejmuje tylko biblioteki z gotową instrumentacją OpenTelemetry.

**Czym różni się to polecenie od `opentelemetry-instrument`?**
`opentelemetry-bootstrap` dobiera pakiety instrumentacji, a `opentelemetry-instrument` uruchamia aplikację ze śledzeniem.

**Czy mogę zapisać listę w repozytorium projektu?**
Tak, jeśli pochodzi z venv projektu; wtedy opisuje jego zależności.

**Co zrobić, gdy polecenie zniknie z `PATH`?**
Zainstaluj `opentelemetry-distro` w venv projektu i używaj poleceń stamtąd.

**Do czego służy `opentelemetry-exporter-otlp`?**
Wysyła ślady protokołem OTLP, na przykład do Jaegera.

## 13. Lista kontrolna przed oddaniem

- [ ] Wiadomo, z jakiego środowiska pochodzi lista.
- [ ] Do aplikacji użyto polecenia z jej venv.
- [ ] Tryb `-a install` uruchomiono tylko z venv projektu.
- [ ] Wynik zapisano do pliku, jeśli ma trafić do wymagań.
- [ ] Plik wymagań istnieje i nie jest pusty (`test -s`).
- [ ] Lista zawiera co najmniej jeden pakiet `opentelemetry-instrumentation-*`.
- [ ] Polecenie zakończyło się kodem 0.
- [ ] Do projektu dodano `opentelemetry-distro` i `opentelemetry-exporter-otlp`.
- [ ] Aplikacja uruchomiona pod `opentelemetry-instrument` tym samym interpreterem co instalacja.
- [ ] Ślady sprawdzono na konsoli lub w odbiorcy.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/srodowisko-projektu.md](references/srodowisko-projektu.md) | gdy aplikacja ma własne venv i ma być śledzona, albo instalacja z `PATH` kończy się błędem |
| [references/pulapki-i-weryfikacja.md](references/pulapki-i-weryfikacja.md) | gdy lista nie pasuje do aplikacji i przed oddaniem wyniku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `opentelemetry-bootstrap` · danaco-id-0314 · plik `SKILL.md`
