---
name: stat
description: "stat: metadane pliku (uutils coreutils 0.10): prawa, właściciel, rozmiar, i-węzeł, czasy dostępu i modyfikacji; opcja -c z formatem (%a %U:%G %s %y) daje pojedyncze wartości do skryptu. Sięgaj po ten skill przy zleceniach: prawa i właściciel pliku, kiedy plik był ostatnio zmieniony, rozmiar pliku w bajtach w skrypcie, który plik jest nowszy, wiek pliku, dowiązania symboliczne i twarde, dlaczego -c wypisuje \\n dosłownie, Permission denied u innego konta. Rozmiar katalogów policzy du, listę plików z atrybutami pokaże ls -l."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program stat (uutils coreutils): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie stat; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0342
  program: stat
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.10"
---

# stat — metadane plików

Polecenie `stat` wypisuje metadane pliku: prawa, właściciela, rozmiar, numer i-węzła, liczbę dowiązań oraz
czasy dostępu, modyfikacji i zmiany. Z opcją `-c` i formatem (`%a %U:%G %s %y`) daje pojedyncze wartości do
użycia w skrypcie.

Najważniejsza wiedza: `-c` nie interpretuje `\n` i wypisuje go dosłownie (do formatu z sekwencjami służy
`--printf`); dla dowiązania `stat` pokazuje samo dowiązanie (metadane celu daje `-L`); a czasy `%y` mają
nanosekundy i strefę, więc do porównań używaj `%Y` (sekundy od epoki).

Na serwerze `stat` pochodzi z uutils coreutils 0.10 (Rust). Ten plik jest rdzeniem paczki: mówi, kiedy użyć
`stat`, jak go uruchamiać, jakie są pułapki i gdzie szukać szczegółów. Pliki tematyczne i skrypty są
wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `stat`

- Prawa i właściciel pliku.
- Kiedy plik był ostatnio zmieniony.
- Rozmiar pliku w bajtach w skrypcie (`-c %s`).
- Wiek pliku i porównanie, który z dwóch plików jest nowszy.
- Liczba dowiązań twardych, typ pliku, numer i-węzła.
- Diagnoza `Permission denied` (prawa i grupa).

## 2. Kiedy inny program zamiast `stat`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Rozmiar katalogów | `du` | `stat` podaje rozmiar samego katalogu |
| Lista plików z atrybutami | `ls -l` | wiele plików w czytelnej tabeli |
| Zmiana praw | `chmod` | `stat` tylko pokazuje |
| Zmiana czasów | `touch` | `stat` tylko pokazuje |
| Rozwiązanie ścieżki dowiązań | `realpath`, `readlink -f` | zwracają ścieżkę |
| Dowód niezmienności treści | `sha256sum` | czasy można ustawić dowolnie |
| Lista ACL | `getfacl` | `stat` nie pokazuje ACL |

Wybierz `stat`, gdy potrzebujesz metadanych jednego lub kilku plików w formie do dalszego przetwarzania.

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `stat`, plik `/danaco-nexus/danaco-programs/bin/stat` |
| Implementacja | uutils coreutils 0.10 |
| Dział | devops |
| Wywołanie | `stat -c '%a %U:%G %s %y %n' raport.pdf` |
| Sprawdzenie działania | `stat -c %s /etc/hostname` |
| Powiązane | `touch`, `ls`, `du`, `realpath` |
| Serwer | tylko danaco-nexus |

`stat` tylko czyta metadane i niczego nie zapisuje. Pliki robocze zapisuj w katalogu projektu albo w
`$TMPDIR`; katalog domowy konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
printf 'abc' > plik.txt
stat -c '%a %U:%G %s %y %n' plik.txt
bash $SKILL_DIR/scripts/metadane.sh plik.txt
```

Pierwszy wiersz tworzy plik, drugi wypisuje prawa, właściciela, rozmiar, czas modyfikacji i nazwę, trzeci
tabelę metadanych z nagłówkiem.

## 5. Format i sekwencje

| Opcja | Znaczenie |
|---|---|
| `-c FORMAT` | jeden wiersz według formatu; nowa linia dodana automatycznie; `\n` nie jest interpretowane |
| `--printf FORMAT` | interpretuje `\n`, `\t`; nowej linii nie dodaje |
| `-L` | podąża za dowiązaniami symbolicznymi (metadane celu) |
| `--` | koniec opcji; chroni nazwy zaczynające się od `-` |

| Sekwencja | Znaczenie |
|---|---|
| `%a`, `%A` | prawa ósemkowo, prawa tekstowo |
| `%U`, `%G` | właściciel, grupa |
| `%s` | rozmiar w bajtach |
| `%h` | liczba dowiązań twardych |
| `%F` | typ pliku słowami |
| `%y`, `%Y` | czas modyfikacji: czytelny z nanosekundami, sekundy od epoki |
| `%n` | nazwa pliku |

Pełne zestawienie i przykłady: `references/formaty-wyjscia.md`.

## 6. Trzy pułapki

1. **`-c` nie interpretuje `\n`.** `stat -c '%s\n' plik` wypisze rozmiar i tekst `\n`. Użyj
   `stat --printf '%s\n' plik`.
2. **Dowiązanie pokazuje samo siebie.** Metadane celu daje `-L`. Typ dowiązania to `symbolic link`, rozmiar to
   długość ścieżki celu.
3. **`%y` ma nanosekundy i strefę.** Do porównań używaj `%Y`.

Zmierzone: `stat -c "%a %U:%G %s" a/sub/l.txt` dało `664 admin:admin 3893`; po
`touch -d "2026-09-01 12:00"` wynik `%y` to `2026-09-01 12:00:00.000000000 +0000`; dla nieistniejącego pliku
kod wyjścia to 1, a pozostałe pliki z listy są wypisane.

## 7. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/metadane.sh` | `PLIK...` | tabela: prawa, właściciel, rozmiar, dowiązania, mtime w epoce i czytelnie, typ, nazwa; kod 1 przy braku pliku |
| `scripts/wiek-pliku.sh` | `PLIK [LIMIT_SEKUND]` | wiek w sekundach; z limitem kod 0 (młodszy) lub 1 (starszy) |
| `scripts/porownaj-czasy.sh` | `A B` | czasy w epoce i wiersz `nowszy: ...`; kod 0, gdy A nie jest starszy od B |

## 8. Przepisy

Wszystkie przepisy działają w pustym katalogu i same tworzą dane wejściowe. Zmienna `SKILL_DIR` wskazuje
katalog tej paczki. Przepisy ustawiają strefę `TZ=UTC` tam, gdzie wynik zależy od daty.

### Przepis 1: test działania

```bash przepis
stat -c %s /etc/hostname > /dev/null && echo stat-dziala
# oczekiwane: stat-dziala
```

### Przepis 2: rozmiar w bajtach

```bash przepis
printf 'abc' > plik.txt
stat -c %s plik.txt
# oczekiwane: 3
```

### Przepis 3: prawa po chmod

```bash przepis
printf 'abc' > plik.txt
chmod 640 plik.txt
stat -c '%a %A' plik.txt
# oczekiwane: 640 -rw-r-----
```

### Przepis 4: właściciel i grupa

Wynik ma postać `właściciel:grupa`, więc zawiera dwukropek.

```bash przepis
printf 'abc' > plik.txt
echo "dwukropki: $(stat -c %U:%G plik.txt | grep -c ':')"
# oczekiwane: dwukropki: 1
```

### Przepis 5: typ pliku

```bash przepis
mkdir katalog
printf 'abc' > plik.txt
stat -c '%F' plik.txt katalog
# oczekiwane: regular file
# oczekiwane: directory
```

### Przepis 6: dowiązanie symboliczne i opcja -L

Bez `-L` `stat` pokazuje dowiązanie (rozmiar to długość ścieżki celu `plik.txt`, czyli 8 znaków), z `-L`
plik docelowy.

```bash przepis
printf 'abc' > plik.txt
ln -s plik.txt link
stat -c '%F %s' link
stat -L -c '%F %s' link
# oczekiwane: symbolic link 8
# oczekiwane: regular file 3
```

### Przepis 7: liczba dowiązań twardych

```bash przepis
printf 'abc' > plik.txt
ln plik.txt drugi.txt
stat -c '%h' plik.txt
# oczekiwane: 2
```

### Przepis 8: czas modyfikacji po touch -d

Czas ustawiony na 2026-09-01 12:00 w UTC to 1788264000 sekund od epoki.

```bash przepis
printf 'abc' > plik.txt
TZ=UTC touch -d '2026-09-01 12:00' plik.txt
TZ=UTC stat -c %y plik.txt
TZ=UTC stat -c %Y plik.txt
# oczekiwane: 2026-09-01 12:00:00.000000000 +0000
# oczekiwane: 1788264000
```

### Przepis 9: -c nie interpretuje \n, --printf tak

```bash przepis
printf 'abc' > plik.txt
stat -c '%s\n' plik.txt
stat --printf '%s\n' plik.txt
# oczekiwane: 3\n
# oczekiwane: 3
```

### Przepis 10: nieistniejący plik i kod wyjścia

Istniejące pliki są wypisane, a kod wyjścia to 1.

```bash przepis
printf 'abc' > plik.txt
stat -c '%s %n' plik.txt nie-ma.txt 2> /dev/null
echo "kod=$?"
# oczekiwane: 3 plik.txt
# oczekiwane: kod=1
```

### Przepis 11: tabela metadanych skryptem

```bash przepis
printf 'abc' > plik.txt
TZ=UTC touch -d '2026-09-01 12:00' plik.txt
TZ=UTC bash $SKILL_DIR/scripts/metadane.sh plik.txt
# oczekiwane: prawa wlasciciel rozmiar dowiazania mtime_epoka mtime typ nazwa
# oczekiwane: 1788264000
# oczekiwane: regular file plik.txt
```

### Przepis 12: wiek pliku z limitem

Świeży plik jest młodszy niż minuta, stary o kilka lat nie jest.

```bash przepis
printf 'abc' > swiezy.txt
printf 'abc' > stary.txt
touch -d '2020-01-01 00:00' stary.txt
bash $SKILL_DIR/scripts/wiek-pliku.sh swiezy.txt 60
bash $SKILL_DIR/scripts/wiek-pliku.sh stary.txt 60 || echo "kod-$?"
# oczekiwane: młodszy niż limit 60 s
# oczekiwane: starszy niż limit 60 s
# oczekiwane: kod-1
```

### Przepis 13: który plik nowszy

```bash przepis
printf 'a' > a.txt
printf 'b' > b.txt
touch -d '2026-01-01 00:00' a.txt
touch -d '2026-02-01 00:00' b.txt
bash $SKILL_DIR/scripts/porownaj-czasy.sh a.txt b.txt || echo "kod-$?"
# oczekiwane: nowszy: B
# oczekiwane: kod-1
```

### Przepis 14: metadane wielu plików naraz

```bash przepis
printf 'abc' > a.txt
printf 'abcdef' > b.txt
stat -c '%s %n' a.txt b.txt
# oczekiwane: 3 a.txt
# oczekiwane: 6 b.txt
```

### Przepis 15: format przez stat na pliku w innym katalogu systemu

```bash przepis-bez-uruchomienia
# powód: wynik zależy od właściciela i praw pliku systemowego na konkretnym serwerze
stat -c '%a %U:%G %s %y %n' /etc/hostname
```

## 9. Wzorce użycia

| Chcę | Zapis |
|---|---|
| rozmiar w bajtach | `stat -c %s plik` |
| prawa ósemkowo | `stat -c %a plik` |
| właściciel i grupa | `stat -c %U:%G plik` |
| czas modyfikacji w sekundach | `stat -c %Y plik` |
| typ pliku | `stat -c %F plik` |
| metadane celu dowiązania | `stat -L -c '%F %s' link` |
| liczba dowiązań | `stat -c %h plik` |
| pełny wiersz | `stat -c '%a %U:%G %s %y %n' plik` |
| wiek pliku | `bash $SKILL_DIR/scripts/wiek-pliku.sh plik` |
| plik zaczynający się od `-` | `stat -c %s -- -plik` |

## 10. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `\n` wypisane dosłownie | `-c` nie interpretuje sekwencji | `--printf` |
| Brak nowej linii po wyniku | `--printf` jej nie dodaje | dopisz `\n` |
| Rozmiar dowiązania wygląda na mały | `stat` pokazuje samo dowiązanie | `stat -L` |
| Porównanie czasów daje błąd | porównywany tekst `%y` | `%Y` |
| Błąd na nazwie od `-` | brak `--` | `stat -c %s -- -plik` |
| Kod 1 mimo wyniku dla części plików | któregoś nie ma | oczekiwane; sprawdź błąd |
| Prawa dobre, a brak dostępu | brak `x` na katalogu nadrzędnym | `namei -l` |
| Czas modyfikacji nie dowodzi niczego | da się go ustawić `touch -d` | sumy `sha256sum` |
| Wiek pliku ujemny | data z przyszłości | sprawdź `touch -d` i zegar |
| atime się nie zmienia | ustawienia systemu plików | nie polegaj na atime |

## 11. Weryfikacja wyniku

1. Wartość z `stat` zgadza się z oczekiwaną (rozmiar, prawa, właściciel).
2. W skrypcie sprawdzono kod wyjścia, nie tylko obecność wyjścia.
3. Czasy porównywano jako liczby (`%Y`), nie jako tekst.
4. Dla dowiązań wiadomo, czy interesuje cię dowiązanie, czy cel (`-L`).
5. Strefa czasowa jest wskazana w raporcie, gdy liczy się godzina.
6. Nic nie zapisano w `~` ani w `/danaco-nexus/danaco-programs`.

## 12. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Jakie prawa ma ten plik?” | `stat -c '%a %A %U:%G %n' plik` |
| „Kiedy ostatnio zmieniono plik?” | `stat -c '%y %n' plik` i `%Y` do obliczeń |
| „Czy wynik jest świeży?” | `wiek-pliku.sh plik LIMIT` |
| „Który plik jest nowszy?” | `porownaj-czasy.sh A B` |
| „Ile bajtów ma plik w skrypcie?” | `stat -c %s plik` |
| „Czy to dowiązanie, czy plik?” | `stat -c %F plik`, potem `-L` |
| „Brak dostępu u innego konta” | `stat -c '%A %U:%G'` plus `namei -l` |
| „Ile dowiązań ma plik?” | `stat -c '%h %i' plik` |

## 13. Raport z użycia

Raport dla właściciela zawiera: polecenie z formatem, odczytane wartości (prawa, właściciel, rozmiar, czasy),
informację, czy dowiązania śledzono (`-L`), strefę czasową oraz zastrzeżenia (czasy ustawiane ręcznie nie
dowodzą momentu powstania pliku).

## 14. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| i-węzeł | rekord systemu plików opisujący plik |
| mtime | czas ostatniej modyfikacji zawartości |
| atime | czas ostatniego dostępu |
| ctime | czas ostatniej zmiany metadanych |
| epoka | 1970-01-01 00:00:00 UTC, początek liczenia sekund |
| dowiązanie twarde | druga nazwa tego samego i-węzła |
| dowiązanie symboliczne | plik wskazujący ścieżkę celu |

## 15. Czego nie robić

- Nie parsuj wyjścia `ls -l`, gdy możesz użyć `stat -c`.
- Nie porównuj dat jako tekstu `%y`.
- Nie traktuj czasu modyfikacji jako dowodu autentyczności.
- Nie zakładaj, że `stat` pokaże cel dowiązania bez `-L`.
- Nie używaj `-c` z `\n` w formacie.
- Nie zapisuj wyników w `~` ani w `/danaco-nexus/danaco-programs`.

## 16. Lista kontrolna przed oddaniem wyniku

1. Wybrano `-c` lub `--printf` świadomie.
2. Czasy porównywane liczbowo (`%Y`).
3. Dowiązania obsłużone (`-L`, `%F`).
4. Kod wyjścia sprawdzony przy wielu plikach.
5. Strefa czasowa opisana, jeśli ma znaczenie.
6. Wynik zapisany w raporcie z poleceniem.
7. Pliki pośrednie usunięte przez `rm`.

## 17. Scenariusze krok po kroku

### 17.1. Czy wynik zadania jest świeży

1. Ustal limit wieku, np. 3600 sekund.
2. `bash $SKILL_DIR/scripts/wiek-pliku.sh wynik.csv 3600`.
3. Kod 0 oznacza plik młodszy lub równy limitowi, kod 1 starszy.
4. Przy kodzie 1 uruchom zadanie ponownie albo zgłoś przestarzały wynik.

### 17.2. Diagnoza „Permission denied”

1. `stat -c '%A %U:%G %n' plik`: sprawdź prawa i grupę.
2. `namei -l ścieżka`: sprawdź prawa każdego katalogu na ścieżce (potrzebne `x`).
3. Jeśli plik trafił do katalogu współdzielonego przez `mv`, sprawdź grupę (zachowuje starą).
4. `getfacl -p plik`: sprawdź ACL, których `stat` nie pokazuje.
5. Zmień prawa (`chmod`) lub grupę (`chgrp`) i powtórz `stat`.

### 17.3. Rozpoznanie dowiązań w katalogu

1. `find . -type l` wskazuje dowiązania symboliczne.
2. `stat -c '%F %n' *` pokazuje typ każdego wpisu.
3. `readlink -f nazwa` rozwija cel; `stat -L` pokazuje metadane celu.
4. `stat -c '%h %i %n' *` ujawnia dowiązania twarde (ten sam numer i-węzła).

### 17.4. Porównanie plików po czasie

1. `bash $SKILL_DIR/scripts/porownaj-czasy.sh a b`.
2. Wiersz `nowszy:` wskazuje, który plik ma późniejszy czas modyfikacji.
3. Dla pewności co do treści użyj `sha256sum`, bo czasy można ustawić ręcznie.

## 18. Pytania i odpowiedzi

**Czy `stat` zmienia plik?** Nie. Tylko czyta metadane.

**Dlaczego `-c '%s\n'` wypisuje `\n`?** `-c` nie interpretuje sekwencji specjalnych. Użyj `--printf`.

**Jak uzyskać czas w sekundach?** `stat -c %Y plik`.

**Czym różni się `stat` od `ls -l`?** `stat` daje pojedyncze wartości w wybranym formacie, `ls -l` czytelną
tabelę dla człowieka.

**Czy `stat` pokazuje ACL?** Nie. Użyj `getfacl -p plik`.

**Czy czas modyfikacji dowodzi, kiedy plik powstał?** Nie. Można go ustawić `touch -d`. Do niezmienności
treści użyj sum `sha256sum`.

**Co zwraca `stat` dla nieistniejącego pliku?** Błąd i kod 1; pozostałe pliki z listy są wypisane.

## 19. Kolejność działań przy każdym zleceniu

1. Ustal, czego dotyczy pytanie: praw, rozmiaru, czasów, typu, dowiązań.
2. Wybierz sekwencje formatu i `-c` albo `--printf`.
3. Zdecyduj, czy dowiązania mają być śledzone (`-L`).
4. Dla czasów wybierz `%Y` do obliczeń.
5. Sprawdź kod wyjścia.
6. Zapisz wartości w raporcie razem z poleceniem.

## 20. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| pliki sprawdzane | tam, gdzie leżą (tylko odczyt) |
| wyniki i pliki pośrednie | katalog projektu albo `$TMPDIR` |
| skrypty robocze | katalog sesji `$DANACO_SESJA/robocze` |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 21. Licencja programu

- `stat` z uutils coreutils: licencja MIT.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 22. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/formaty-wyjscia.md](references/formaty-wyjscia.md) | gdy budujesz format wyjścia, `-c` wypisuje `\n` dosłownie albo szukasz sekwencji |
| [references/czasy-i-skrypty.md](references/czasy-i-skrypty.md) | gdy w skrypcie liczysz wiek pliku, porównujesz czasy lub rozmiary |
| [references/dowiazania-i-uprawnienia.md](references/dowiazania-i-uprawnienia.md) | gdy badasz dowiązania, prawa, właściciela albo `Permission denied` |
| [scripts/metadane.sh](scripts/metadane.sh) | gdy chcesz tabelę metadanych wielu plików |
| [scripts/wiek-pliku.sh](scripts/wiek-pliku.sh) | gdy sprawdzasz wiek pliku i jego świeżość względem limitu |
| [scripts/porownaj-czasy.sh](scripts/porownaj-czasy.sh) | gdy porównujesz, który z dwóch plików jest nowszy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stat` · danaco-id-0342 · plik `SKILL.md`
