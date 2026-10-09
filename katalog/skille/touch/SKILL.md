---
name: touch
description: "touch: tworzy pusty plik albo aktualizuje czas modyfikacji istniejącego (uutils coreutils 0.10); -d i -t ustawiają wybraną datę, -r kopiuje czas z innego pliku, -c nie tworzy nowych plików. Sięgaj po ten skill przy zleceniach: utwórz pusty plik znacznika (np. .gotowe), ustaw datę modyfikacji pliku, wymuś ponowne przetworzenie pliku przez make, odśwież czas pliku, skopiuj czas z innego pliku, dlaczego touch utworzył plik po literówce, dlaczego godzina jest przesunięta. Katalogi zakładaj mkdir -p, plik z treścią przekierowaniem lub cat."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program touch (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie touch; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0353
  program: touch
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.10"
---

# touch — pusty plik i czas modyfikacji

Polecenie `touch` tworzy pusty plik, jeśli go nie ma, albo aktualizuje czas istniejącego. Opcje `-d` i `-t`
ustawiają wybraną datę, `-r` kopiuje czasy z innego pliku, a `-c` zabrania tworzenia nowych plików.

Najważniejsza wiedza: bez `-c` `touch` tworzy plik także przy literówce w nazwie (do samej zmiany czasu
dodaj `-c`); `-d` przyjmuje datę w strefie systemu (UTC na tym serwerze), więc godzinę podawaj ze strefą;
a domyślnie `touch` zmienia oba czasy, dostępu i modyfikacji (tylko modyfikację zmienia `-m`).

Na serwerze `touch` pochodzi z uutils coreutils 0.10 (Rust). Ten plik jest rdzeniem paczki: mówi, kiedy
użyć `touch`, jak go uruchamiać, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne i skrypty są
wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `touch`

- Utworzenie pustego pliku znacznika (np. `.gotowe`).
- Ustawienie daty modyfikacji pliku (`-d`, `-t`).
- Wymuszenie ponownego przetworzenia pliku przez `make`.
- Skopiowanie czasów z innego pliku (`-r`).
- Odświeżenie czasu pliku bez zmiany jego treści.

## 2. Kiedy inny program zamiast `touch`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Zakładanie katalogów | `mkdir -p` | `touch` tworzy pliki |
| Plik z treścią | przekierowanie lub `cat` | `touch` tworzy pusty |
| Odczyt czasów i metadanych | `stat` | `touch` je ustawia |
| Zmiana rozmiaru pliku | `truncate` | `touch` nie zmienia treści |
| Kopiowanie z zachowaniem czasów | `cp -a` | jedno polecenie |
| Wyszukiwanie plików po czasie | `find -newer` | `touch` tylko ustawia czas |

Wybierz `touch`, gdy trzeba utworzyć pusty znacznik albo ustawić czas pliku.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `touch`, plik `/danaco-nexus/danaco-programs/bin/touch` |
| Implementacja | uutils coreutils 0.10 |
| Dział | devops |
| Wywołanie | `touch -d '2026-09-01 12:00' raport.pdf` |
| Sprawdzenie działania | `touch --version` |
| Powiązane | `stat`, `mkdir`, `find` |
| Serwer | tylko danaco-nexus |

Pliki zakładaj w katalogu projektu albo w `$TMPDIR`. Katalog domowy konta jest zamknięty do zapisu, a
`/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
touch znacznik.txt
TZ=UTC touch -d '2026-09-01 12:00' znacznik.txt
stat -c '%y %n' znacznik.txt
```

Pierwszy wiersz tworzy pusty plik, drugi ustawia czas modyfikacji w UTC, trzeci pokazuje wynik.

## 5. Opcje

| Opcja | Znaczenie |
|---|---|
| (brak) | tworzy plik albo ustawia bieżący czas dostępu i modyfikacji |
| `-d DATA` | ustawia czas z opisu daty, np. `'2026-09-01 12:00'` |
| `-t RRRRMMDDggmm` | ustawia czas z zapisu cyfrowego, np. `202609011200` |
| `-r WZORZEC` | kopiuje czasy z pliku wzorcowego |
| `-c` | nie tworzy nowych plików |
| `-m` | zmienia tylko czas modyfikacji |
| `-a` | zmienia tylko czas dostępu |
| `--` | koniec opcji; chroni nazwy zaczynające się od `-` |

Daty, formaty i strefy: `references/daty-i-strefy.md`. Czasy dostępu i modyfikacji: `references/czasy-dostepu-i-modyfikacji.md`.

## 6. Trzy pułapki

1. **Bez `-c` powstaje plik przy literówce.** Do samej zmiany czasu użyj `touch -c`.
2. **`-d` używa strefy systemu.** Na serwerze to UTC; podawaj strefę jawnie (`TZ=...`), gdy liczy się godzina.
3. **Domyślnie zmieniają się oba czasy.** Tylko modyfikację zmienia `-m`, tylko dostęp `-a`.

Zmierzone: `touch -d "2026-09-01 12:00" a/sub/l.txt`, potem `stat -c %y` zwróciło
`2026-09-01 12:00:00.000000000 +0000`.

## 7. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/ustaw-czas.sh` | `PLIK "RRRR-MM-DD GG:MM" [STREFA]` | ustawia mtime istniejącego pliku (`touch -c -m -d`) i wypisuje `mtime:` oraz `epoka:` |
| `scripts/znacznik.sh` | `USTAW\|SPRAWDZ\|USUN PLIK` | obsługa pustego znacznika; `SPRAWDZ` zwraca 1, gdy go nie ma |
| `scripts/pokaz-czasy.sh` | brak | pokazuje, jak `-a`, `-m` i brak opcji zmieniają czasy |

## 8. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR` wskazuje
katalog tej paczki. Przepisy z datą ustawiają `TZ=UTC`, żeby wynik nie zależał od strefy.

### Przepis 1: test działania

```bash przepis
touch --version > /dev/null 2>&1 && echo touch-dziala
# oczekiwane: touch-dziala
```

### Przepis 2: utworzenie pustego pliku

```bash przepis
touch nowy.txt
test -e nowy.txt && ! test -s nowy.txt && echo pusty-plik-utworzony
# oczekiwane: pusty-plik-utworzony
```

### Przepis 3: -c nie tworzy plików

```bash przepis
touch -c brak.txt
test ! -e brak.txt && echo nie-utworzono
# oczekiwane: nie-utworzono
```

### Przepis 4: ustawienie daty przez -d

```bash przepis
touch plik.txt
TZ=UTC touch -d '2026-09-01 12:00' plik.txt
TZ=UTC stat -c %y plik.txt
# oczekiwane: 2026-09-01 12:00:00.000000000 +0000
```

### Przepis 5: ustawienie daty przez -t

Zapis `202609011200` to 2026-09-01 12:00, czyli 1788264000 sekund od epoki w UTC.

```bash przepis
touch plik.txt
TZ=UTC touch -t 202609011200 plik.txt
TZ=UTC stat -c %Y plik.txt
# oczekiwane: 1788264000
```

### Przepis 6: kopiowanie czasu z innego pliku

Po `touch -r` oba pliki mają ten sam czas modyfikacji.

```bash przepis
touch wzorzec.txt cel.txt
touch -d '2020-05-05 10:00' wzorzec.txt
touch -r wzorzec.txt cel.txt
echo "unikalne czasy: $(stat -c %Y wzorzec.txt cel.txt | sort -u | wc -l)"
# oczekiwane: unikalne czasy: 1
```

### Przepis 7: -m i -a zmieniają po jednym czasie

Skrypt pokazuje cztery kroki: po `-m` zmienia się tylko modyfikacja, po `-a` tylko dostęp.

```bash przepis
bash $SKILL_DIR/scripts/pokaz-czasy.sh
# oczekiwane: po touch -d 2026-01-01: dostęp 2026-01-01 / modyfikacja 2026-01-01
# oczekiwane: po touch -m -d 2026-02-02: dostęp 2026-01-01 / modyfikacja 2026-02-02
# oczekiwane: po touch -a -d 2026-03-03: dostęp 2026-03-03 / modyfikacja 2026-02-02
# oczekiwane: po touch -d 2026-04-04: dostęp 2026-04-04 / modyfikacja 2026-04-04
```

### Przepis 8: odświeżenie czasu istniejącego pliku

```bash przepis
touch -d '2020-01-01 00:00' stary.txt
touch stary.txt
test "$(stat -c %Y stary.txt)" -gt 1700000000 && echo odswiezony
# oczekiwane: odswiezony
```

### Przepis 9: plik znacznika

```bash przepis
bash $SKILL_DIR/scripts/znacznik.sh USTAW stan/.gotowe
bash $SKILL_DIR/scripts/znacznik.sh SPRAWDZ stan/.gotowe
bash $SKILL_DIR/scripts/znacznik.sh USUN stan/.gotowe
bash $SKILL_DIR/scripts/znacznik.sh SPRAWDZ stan/.gotowe || echo "kod-$?"
# oczekiwane: znacznik ustawiony: stan/.gotowe
# oczekiwane: znacznik istnieje: stan/.gotowe
# oczekiwane: brak znacznika: stan/.gotowe
# oczekiwane: kod-1
```

### Przepis 10: skrypt ustawiający czas

Skrypt ustawia czas istniejącego pliku, a dla nieistniejącego kończy się kodem 1 zamiast go tworzyć.

```bash przepis
touch raport.pdf
bash $SKILL_DIR/scripts/ustaw-czas.sh raport.pdf "2026-09-01 12:00" UTC
bash $SKILL_DIR/scripts/ustaw-czas.sh brak.pdf "2026-09-01 12:00" || echo "kod-$?"
# oczekiwane: mtime: 2026-09-01 12:00:00.000000000 +0000
# oczekiwane: epoka: 1788264000
# oczekiwane: kod-1
```

### Przepis 11: pliki nowsze od znacznika

```bash przepis
touch -d '2020-01-01 00:00' znacznik
touch nowy.txt
find . -newer znacznik -type f | sort
# oczekiwane: ./nowy.txt
```

### Przepis 12: wiele plików naraz

```bash przepis
touch plik{1..3}.txt
echo "pliki: $(ls plik*.txt | wc -l)"
# oczekiwane: pliki: 3
```

### Przepis 13: nazwa zaczynająca się od myślnika

```bash przepis
touch -- -n.txt
ls -- -n.txt
# oczekiwane: -n.txt
```

### Przepis 14: wymuszenie przebudowy w make

```bash przepis-bez-uruchomienia
# powód: wymaga projektu z Makefile i zainstalowanego make
touch zrodlo.c
make -n
```

## 9. Wzorce użycia

| Chcę | Zapis |
|---|---|
| pusty plik | `touch plik` |
| plik znacznika | `touch .gotowe` |
| bez tworzenia nowych plików | `touch -c plik` |
| data modyfikacji | `TZ=UTC touch -d '2026-09-01 12:00' plik` |
| data z cyfr | `touch -t 202609011200 plik` |
| czas z innego pliku | `touch -r wzorzec plik` |
| tylko modyfikacja | `touch -m -d '...' plik` |
| tylko dostęp | `touch -a -d '...' plik` |
| wiele plików | `touch plik{1..3}.txt` |
| nazwa od `-` | `touch -- -plik` |
| wymusić przebudowę | `touch zrodlo` |

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| Powstał plik przy literówce | `touch` bez `-c` | `touch -c` |
| Godzina przesunięta o 1–2 h | strefa systemu inna od oczekiwanej | `TZ=...` w poleceniu |
| Zmienił się czas dostępu | domyślnie zmieniane oba czasy | `touch -m` |
| Błąd na nazwie od `-` | brak `--` | `touch -- -plik` |
| `make` nie przebudowuje | wynik nowszy niż źródło | `touch zrodlo` |
| `touch` nie tworzy katalogu | tworzy tylko pliki | `mkdir -p` |
| `-t` odrzuca datę | zły zapis cyfr | użyj `-d` |
| Kopia ma bieżący czas | `cp` bez `-a` | `cp -a` albo `touch -r` |
| Plik znika po sprzątaniu `$TMPDIR` | czas starszy niż 2 dni | odśwież i przenieś wynik do projektu |
| Czas ustawiony ręcznie bywa mylący | `touch -d` nie dowodzi niczego | opisz ręczną zmianę w raporcie |

## 11. Weryfikacja wyniku

1. `stat -c %y plik` i `stat -c %Y plik` pokazują oczekiwaną datę.
2. Plik istnieje lub nie istnieje zgodnie z użyciem `-c`.
3. Strefa czasowa jest wskazana w poleceniu i w raporcie, gdy liczy się godzina.
4. Zmieniono tylko te czasy, które miały się zmienić (`-m`, `-a`).
5. Ręczna zmiana czasu jest opisana w raporcie z uzasadnieniem.
6. Nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.

## 12. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Utwórz znacznik zakończenia” | `bash $SKILL_DIR/scripts/znacznik.sh USTAW .gotowe` |
| „Ustaw datę modyfikacji pliku” | `ustaw-czas.sh plik "data" UTC` |
| „Zmusić make do przebudowy” | `touch zrodlo` |
| „Plik ma mieć czas jak ten drugi” | `touch -r wzorzec plik` |
| „Co zmieniło się od znacznika?” | `find . -newer znacznik -type f` |
| „Nie twórz pliku, tylko zmień czas” | `touch -c` |
| „Odśwież plik przed sprzątaniem” | `touch plik`, a wynik przenieś do projektu |
| „Zachowaj czas dostępu” | `touch -m` |

## 13. Raport z użycia

Raport dla właściciela zawiera: polecenie z opcjami, ścieżki plików, ustawioną datę ze strefą, odczyt
`stat -c %y` po zmianie, informację o plikach utworzonych lub nietkniętych oraz zastrzeżenia (ręczna zmiana
czasu nie dowodzi momentu powstania pliku).

## 14. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| mtime | czas ostatniej modyfikacji zawartości |
| atime | czas ostatniego dostępu |
| ctime | czas zmiany metadanych; nie da się go ustawić `touch` |
| epoka | 1970-01-01 00:00:00 UTC |
| plik znacznika | pusty plik sygnalizujący stan |
| `TZ` | zmienna strefy czasowej dla pojedynczego polecenia |

## 15. Czego nie robić

- Nie używaj `touch` do tworzenia katalogów.
- Nie ustawiaj czasów plików cudzych projektów bez zlecenia.
- Nie traktuj czasu modyfikacji jako dowodu autentyczności.
- Nie pomijaj `-c`, gdy zmieniasz czas istniejącego pliku, bo literówka utworzy nowy plik.
- Nie zostawiaj plików znaczników po pracy, jeśli nie są częścią wyniku; usuń je przez `rm`.
- Nie zapisuj w `~` ani w `/danaco-nexus/danaco-programs`.

## 16. Lista kontrolna przed oddaniem wyniku

1. Użyłem `-c`, gdy plik miał już istnieć.
2. Podałem strefę, gdy liczy się godzina.
3. Sprawdziłem wynik przez `stat`.
4. Zmieniłem tylko potrzebne czasy (`-m`, `-a`).
5. Opisałem w raporcie ręczną zmianę czasu.
6. Pliki pomocnicze i znaczniki usunąłem, jeśli nie są wynikiem.

## 17. Scenariusze krok po kroku

### 17.1. Znacznik zakończenia zadania

1. Na początku zadania usuń stary znacznik: `bash $SKILL_DIR/scripts/znacznik.sh USUN stan/.gotowe`.
2. Wykonaj zadanie.
3. Po powodzeniu ustaw znacznik: `bash $SKILL_DIR/scripts/znacznik.sh USTAW stan/.gotowe`.
4. Inny krok sprawdza go przez `znacznik.sh SPRAWDZ stan/.gotowe` i działa dalej tylko przy kodzie 0.
5. Przy błędzie zadania znacznika nie ustawiaj.

### 17.2. Ustawienie daty pliku na wskazaną

1. Sprawdź, że plik istnieje; użyj `touch -c`, żeby literówka nie utworzyła nowego.
2. Wybierz strefę (domyślnie UTC) i zapisz ją w zleceniu.
3. `bash $SKILL_DIR/scripts/ustaw-czas.sh plik "2026-09-01 12:00" UTC`.
4. Odczytaj `mtime:` i `epoka:` z wyniku skryptu jako dowód ustawienia.
5. Opisz w raporcie, że czas ustawiono ręcznie i dlaczego.

### 17.3. Wymuszenie przebudowy

1. `make -n`: sprawdź, co `make` zrobi, bez uruchamiania.
2. `touch zrodlo`: nadaj źródłu bieżący czas.
3. `make -n` ponownie: powinien pokazać przebudowę zależnych plików.
4. Uruchom `make`.

### 17.4. Co zmieniło polecenie

1. `touch znacznik` tuż przed poleceniem.
2. Uruchom polecenie.
3. `find . -newer znacznik -type f`: lista plików zmienionych lub utworzonych po znaczniku.
4. Usuń znacznik przez `rm`.

## 18. Pytania i odpowiedzi

**Czy `touch` zmienia treść pliku?** Nie. Tworzy pusty plik albo zmienia czasy.

**Dlaczego powstał nowy plik zamiast zmiany czasu?** Zła nazwa i brak `-c`.

**Dlaczego godzina jest przesunięta?** `-d` używa strefy systemu (UTC na serwerze); podaj `TZ`.

**Czy mogę ustawić czas zmiany i-węzła (ctime)?** Nie. Zmienia się sam.

**Jak zmienić tylko czas modyfikacji?** `touch -m`.

**Czy `touch` utworzy brakujący katalog?** Nie. Użyj `mkdir -p`.

**Czy czas modyfikacji dowodzi, kiedy plik powstał?** Nie, bo można go ustawić `touch -d`.

**Jak skopiować czasy z jednego pliku na drugi?** `touch -r wzorzec plik`.

## 19. Kolejność działań przy każdym zleceniu

1. Ustal, czy plik ma powstać (bez `-c`), czy tylko zmienić czas (`-c`).
2. Ustal, które czasy mają się zmienić: oba, `-m` albo `-a`.
3. Wybierz sposób podania czasu: `-d`, `-t` albo `-r`.
4. Podaj strefę (`TZ=`), gdy liczy się godzina.
5. Wykonaj polecenie i sprawdź wynik przez `stat`.
6. Opisz w raporcie polecenie, odczyt i uzasadnienie ręcznej zmiany czasu.

## 20. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| pliki znaczników i próbne | katalog projektu albo `$TMPDIR` |
| skrypty robocze | katalog sesji `$DANACO_SESJA/robocze` |
| pliki cudzych projektów | tylko na zlecenie |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 21. Touch a pozostałe sposoby tworzenia plików

| Chcę | Sposób |
|---|---|
| pusty plik | `touch plik` lub `: > plik` |
| plik z treścią | `printf 'tresc' > plik` albo `cat > plik` |
| pusty plik o zadanym rozmiarze | `truncate -s ROZMIAR plik` |
| katalog | `mkdir -p katalog` |
| wiele pustych plików | `touch plik{1..3}.txt` |
| plik tymczasowy o unikalnej nazwie | `mktemp` |

`touch` jest właściwym wyborem, gdy liczy się też czas pliku lub gdy plik ma tylko istnieć jako znacznik.

## 22. Ryzyka i zasady ostrożności

- Zmiana czasu pliku jest zmianą metadanych: może zmylić inne narzędzia (`make`, `rsync`, sprzątanie plików
  nieużywanych), więc robi się ją świadomie i opisuje w raporcie.
- Nie ustawiaj czasu w przyszłości, chyba że zlecenie tego wymaga; wiek pliku wyjdzie ujemny, a
  narzędzia porównujące czasy mogą się zachowywać nieprzewidywalnie.
- Plik znacznika w katalogu współdzielonym usuń po pracy, żeby nie wprowadzał w błąd następnego zadania.
- Odświeżanie czasu plików, żeby uniknąć sprzątania `$TMPDIR`, jest obejściem: trwałe wyniki przenieś do
  katalogu projektu.
- Przed zmianą czasu plików cudzych projektów upewnij się, że zlecenie ich dotyczy.
- Po zmianie czasu pliku, który jest częścią wyniku dla klienta, sprawdź, czy czasy nie trafiają do
  archiwów i list, w których odbiorca mógłby je odczytać jako rzeczywiste.
- Jeśli zmieniasz czasy wielu plików, zapisz listę plików i użyte polecenie, żeby zmianę dało się odtworzyć
  albo wycofać.
- Przy wątpliwości co do strefy porównaj wynik w sekundach od epoki (`stat -c %Y`), bo ta liczba nie
  zależy od strefy.

## 23. Licencja programu

- `touch` z uutils coreutils: licencja MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 24. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/daty-i-strefy.md](references/daty-i-strefy.md) | gdy ustawiasz datę (`-d`, `-t`, `-r`) albo wynik jest przesunięty przez strefę |
| [references/znaczniki-i-make.md](references/znaczniki-i-make.md) | gdy używasz pliku znacznika, wymuszasz przebudowę w `make` albo szukasz plików nowszych od znacznika |
| [references/czasy-dostepu-i-modyfikacji.md](references/czasy-dostepu-i-modyfikacji.md) | gdy zmieniasz tylko jeden z czasów albo zachowujesz czasy przy kopiowaniu |
| [scripts/ustaw-czas.sh](scripts/ustaw-czas.sh) | gdy ustawiasz czas istniejącego pliku i chcesz odczyt kontrolny |
| [scripts/znacznik.sh](scripts/znacznik.sh) | gdy obsługujesz plik znacznika w skrypcie |
| [scripts/pokaz-czasy.sh](scripts/pokaz-czasy.sh) | gdy chcesz zobaczyć, jak `-a` i `-m` zmieniają czasy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `touch` · danaco-id-0353 · plik `SKILL.md`
