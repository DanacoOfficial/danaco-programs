---
name: find
description: "find (GNU findutils 4.10) przeszukuje drzewo katalogów według kryteriów: nazwa, typ, rozmiar, czas zmiany (-newermt, -mtime), prawa, właściciel, głębokość, wyrażenie regularne, i wykonuje akcje (-exec, -print0, -printf, -prune). Sięgaj po ten skill przy zleceniach: pliki zmienione w ostatniej dobie, pliki większe niż 100 MB, pliki z błędnymi prawami albo właścicielem, lista plików dla xargs, pominięcie .git i node_modules przy przeszukiwaniu, bezpieczne usuwanie zbioru plików. Szukanie po samej nazwie szybciej zrobi fd, szukanie po treści to rg lub grep. Nie kasuj przez -delete, bo omija kosz /danaco/kosz."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program find (GNU findutils): GPL-3.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0269
  program: find
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "4.10"
---

# find

Skill programu `find`: szukanie plików i katalogów według kryteriów oraz akcje na trafieniach. Ten plik jest
rdzeniem i mapą paczki; szczegóły tematyczne leżą w plikach `references/` i `scripts/`, opisanych w sekcji
„Pliki paczki”.

## 1. Do czego służy `find`

`find` przechodzi drzewo katalogów i zwraca ścieżki spełniające podane kryteria. Kluczowa cecha to możliwość
uruchomienia programu na każdym trafieniu (`-exec`) oraz wyłączenia całych poddrzew z przeszukiwania
(`-prune`).

Co robi `find`:

- szuka po nazwie, typie (plik, katalog, dowiązanie), rozmiarze, czasie modyfikacji, głębokości,
  uprawnieniach i właścicielu,
- dopasowuje całą ścieżkę wyrażeniem regularnym (`-regex`),
- pomija katalogi, takie jak `.git` i `node_modules` (`-prune`),
- wypisuje wyniki w formacie własnym (`-printf`) i bezpiecznym dla spacji (`-print0`),
- uruchamia programy na trafieniach (`-exec`), pojedynczo lub wsadowo.

Czego `find` nie robi:

- nie szuka po treści plików (to `rg` albo `grep -r`),
- nie jest najszybszym sposobem szukania po samej nazwie w dużych drzewach (to `fd`),
- nie usuwa odwracalnie przez `-delete`: ta akcja omija kosz `/danaco-nexus/danaco-trash`.

## 2. Kiedy użyć `find`, a kiedy innego programu

| Zadanie | Wybór |
|---|---|
| pliki zmienione w ostatniej dobie | `find -mtime -1` |
| pliki większe niż 100 MB | `find -size +100M` |
| pliki z błędnymi prawami lub właścicielem | `find -perm`, `-user` |
| lista plików dla `xargs` | `find -print0` |
| szukanie po samej nazwie | `fd` |
| szukanie po treści | `rg`, `grep -r` |
| zajętość katalogów | `du` |
| wsadowe przetwarzanie listy | `xargs` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `find` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/find` |
| GNU findutils | `/usr/bin/find`, wersja 4.10.0 |
| dziedzina w rejestrze | devops |
| stan w rejestrze | działa, zweryfikowano 2026-10-01 |
| test działania | `find /etc -maxdepth 1 -name hostname` |
| powiązane programy | `fd`, `xargs`, `rg`, `du` |

Gdzie działa:

- na `danaco-nexus` polecenie `find` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

W niektórych sesjach interaktywnych polecenie `find` bywa podstawione funkcją powłoki wywołującą `bfs`
(zgodny składniowo przeszukiwacz wszerz). Dla zwykłych zadań to bez znaczenia. Gdy potrzebny jest dokładnie
GNU findutils, wywołaj `/usr/bin/find`.

## 4. Składnia

```bash
find [punkt_startu...] [wyrażenie]
find . -type f -size +100M -mtime -7 -printf '%s\t%p\n'
```

Wyrażenie składa się z testów, akcji i operatorów. Bez akcji `find` wypisuje trafienia (`-print`). Testy
zawsze stawiaj przed akcją.

### Opcje i testy

| Opcja | Do czego |
|---|---|
| `-name wzorzec`, `-iname` | nazwa (glob); `-iname` bez rozróżniania wielkości liter |
| `-type f`, `-type d`, `-type l` | plik, katalog, dowiązanie |
| `-maxdepth N`, `-mindepth N` | granice głębokości |
| `-mtime ±N`, `-mmin ±N` | czas modyfikacji w dniach i minutach |
| `-newer plik`, `-newermt 'data'` | zmodyfikowane później niż plik albo data |
| `-size ±N[ckMG]` | rozmiar |
| `-empty` | puste pliki i katalogi |
| `-regex`, `-regextype posix-extended` | całą ścieżkę wyrażeniem regularnym |
| `! test`, `-not` | negacja |
| `\( ... \) -prune -o ... -print` | pominięcie poddrzewa |
| `-exec program {} \;` | program osobno dla każdego pliku |
| `-exec program {} +` | program raz dla grupy plików |
| `-print0` | ścieżki oddzielone znakiem NUL |
| `-printf format` | własny format wyjścia |
| `-delete` | usuwa trwale, z pominięciem kosza |

Pełny opis kryteriów, znaków plus i minus oraz kolejności wyrażeń: `references/kryteria-i-wyrazenia.md`.

## 5. Zasady działania

1. Testy zawsze przed akcją. `-delete` albo `-exec` przed testami działa na wszystko.
2. `-name` rozróżnia wielkość liter. Gdy `find -name` niczego nie znajduje, użyj `-iname`.
3. Znak `+` przy czasie i rozmiarze oznacza „więcej niż”, `-` „mniej niż”. Sprawdź na przykładzie.
4. Jednostkę rozmiaru podawaj jawnie (`c`, `k`, `M`, `G`); bez niej liczone są bloki 512 bajtów.
5. `-prune` wymaga właściwej kolejności: warunek wykluczenia w nawiasach, `-prune`, `-o`, potem `-print`.
6. Nazwy ze spacjami w potoku: `-print0 | xargs -0`.
7. `-exec ... {} +` uruchamia mniej procesów niż `\;`.
8. Nie kasuj przez `-delete`: omija kosz `/danaco-nexus/danaco-trash`. Używaj `-exec rm {} +`.
9. Najpierw `-print`, sprawdź listę, dopiero potem akcja usuwania.

## 6. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Skrypt
`zbuduj-drzewo.sh` tworzy drzewo próbne `drzewo`: osiem plików `.txt` (w tym `.git/config.txt` i
`node_modules/modul.txt`), `a/notatka.md`, `b/duzy.txt` (200 KB), `b/pusty.txt` (0 B), `a/stary.txt` sprzed
10 dni i plik `nazwa ze spacja/plik ze spacja.txt`.

### Przepis 1: wersja GNU findutils

```bash przepis
/usr/bin/find --version | head -1
# oczekiwane: GNU findutils
# oczekiwane: 4.10
```

### Przepis 2: -name a -iname

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
echo name=$(find drzewo -name '*.TXT' | wc -l)
echo iname=$(find drzewo -iname '*.TXT' | wc -l)
# oczekiwane: name=0
# oczekiwane: iname=8
```

### Przepis 3: pominięcie .git i node_modules

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
echo plikow=$(find drzewo \( -name .git -o -name node_modules \) -prune -o -type f -print | wc -l)
echo bez-git=$(find drzewo \( -name .git -o -name node_modules \) -prune -o -type f -print | grep -c '\.git/' || true)
# oczekiwane: plikow=7
# oczekiwane: bez-git=0
```

### Przepis 4: czas modyfikacji

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
find drzewo -type f -mtime +5
# oczekiwane: stary.txt
```

Plik `stary.txt` ma czas modyfikacji sprzed 10 dni, więc trafia do `-mtime +5`.

### Przepis 5: rozmiar

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
find drzewo -type f -size +50k
echo male=$(find drzewo/a -type f -size -100c | wc -l)
# oczekiwane: duzy.txt
# oczekiwane: male=3
```

### Przepis 6: -exec osobno i wsadowo

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
echo osobno=$(find drzewo/a -type f -exec sh -c 'echo wywolanie' _ {} \; | wc -l)
echo wsadowo=$(find drzewo/a -type f -exec sh -c 'echo wywolanie' _ {} + | wc -l)
# oczekiwane: osobno=3
# oczekiwane: wsadowo=1
```

### Przepis 7: nazwy ze spacjami

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
find drzewo -name 'plik ze spacja.txt' -print0 | xargs -0 -n1 basename
# oczekiwane: plik ze spacja.txt
```

### Przepis 8: wyrażenie regularne na całej ścieżce

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
echo regex=$(find drzewo -regextype posix-extended -regex '.*/(plik1|duzy)\.txt' | wc -l)
# oczekiwane: regex=2
```

### Przepis 9: własny format i ranking rozmiarów

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
find drzewo -type f -printf '%s\t%p\n' | sort -rn | head -1
# oczekiwane: duzy.txt
```

### Przepis 10: puste pliki

```bash przepis
sh $SKILL_DIR/scripts/zbuduj-drzewo.sh
find drzewo -type f -empty
# oczekiwane: pusty.txt
```

### Przepis 11: -delete usuwa trwale

```bash przepis
mkdir probka
printf 'x' > probka/x.tmp
find probka -name '*.tmp' -delete
test ! -e probka/x.tmp && echo usunieto-trwale
# oczekiwane: usunieto-trwale
```

Plik skasowany przez `-delete` nie trafia do kosza `/danaco-nexus/danaco-trash`.

### Przepis 12: usuwanie odwracalne

```bash przepis-bez-uruchomienia
# powód: rm przenosi pliki do kosza /danaco-nexus/danaco-trash, czyli zapisuje poza katalogiem przepisu
find katalog -name '*.tmp' -print
find katalog -name '*.tmp' -exec rm {} +
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `-name` niczego nie znajduje | rozróżnia wielkość liter | `-iname` |
| `-prune` nie odcina poddrzewa | `-print` przed `-prune` | `\( -name X \) -prune -o ... -print` |
| `+N` daje odwrotny wynik | znak plus to „więcej niż” | sprawdź na przykładzie |
| `-size -1k` pokazuje tylko puste pliki | zaokrąglanie w górę do KiB | `-size -100c` |
| `-delete` usunął bez śladu w koszu | omija kosz | `-exec rm {} +` |
| skasowano nie to, co trzeba | akcja bez wcześniejszego `-print` | `-print`, lista, dopiero potem usuwanie |
| spacje psują potok | brak `-print0` | `-print0 \| xargs -0` |
| `Permission denied` zaśmieca wynik | katalogi bez dostępu | `2>/dev/null`, `-maxdepth` |
| `-L` wpada w pętlę | dowiązania cykliczne | `-L` tylko świadomie |
| wolny `-exec ... \;` | proces na każdy plik | `-exec ... {} +` |
| `-regex` nie dopasowuje | wzorzec liczony do całej ścieżki | `.*/nazwa` |

## 8. Weryfikacja wyniku

1. Liczba trafień zgodna z oczekiwaniem: `find ... | wc -l`.
2. Pusty wynik przy pewności, że pliki istnieją: sprawdź `-iname`, `-maxdepth`, punkt startu.
3. Przed usuwaniem lista z `-print` obejrzana.
4. Po usuwaniu: `find ... | wc -l` równe 0.
5. Nazwy ze spacjami przeszły potok bez rozbicia.

## 9. Scenariusze zleceń

### Scenariusz A: pliki zmienione w ostatniej dobie

1. `find KATALOG -type f -mtime -1 -printf '%TY-%Tm-%Td %p\n'`.
2. Sprawdź, czy nie trzeba pominąć `.git` i `node_modules`.

### Scenariusz B: największe pliki

1. `find KATALOG -type f -printf '%s\t%p\n' | sort -rn | head -20`.
2. Dla progu: `-size +100M`.

### Scenariusz C: sprzątanie plików tymczasowych

1. `find KATALOG -name '*.tmp' -print`, obejrzyj listę.
2. `find KATALOG -name '*.tmp' -exec rm {} +` (kosz) albo `-delete`, jeśli kosz szkodzi.
3. Sprawdź, że lista jest pusta.

### Scenariusz D: błędne prawa i właściciele

1. `find KATALOG -type f -perm /o+w -print` (zapisywalne dla wszystkich).
2. `find KATALOG -user NAZWA -print` (pliki jednego właściciela).

### Scenariusz E: lista dla dalszego przetwarzania

1. `find KATALOG -type f -name '*.txt' -print0 | xargs -0 grep -l wzorzec`.
2. Sumy kontrolne: `find KATALOG -type f -exec sha256sum {} +`.

## 10. Lista kontrolna

Przed uruchomieniem:

- [ ] punkt startu i zakres głębokości dobrane,
- [ ] testy przed akcją,
- [ ] jednostki rozmiaru jawne,
- [ ] dla spacji `-print0`,
- [ ] dla usuwania najpierw `-print`.

Po uruchomieniu:

- [ ] liczba trafień sensowna,
- [ ] kosz nietknięty, gdy użyto `-delete` świadomie,
- [ ] wyniki w `$TMPDIR`, nie w katalogu domowym.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| punkt startu | katalog, od którego `find` zaczyna przeszukiwanie |
| test | warunek wyrażenia, na przykład `-name`, `-type` |
| akcja | co zrobić z trafieniem, na przykład `-print`, `-exec` |
| `-prune` | pominięcie poddrzewa |
| glob | wzorzec nazwy z gwiazdką |
| NUL | znak zerowy, separator w `-print0` |
| kosz | `/danaco-nexus/danaco-trash`, do którego `rm` przenosi usuwane pliki |
| bfs | przeszukiwacz wszerz, zgodny składniowo z `find` |

## 12. Mapa: cel i wyrażenie

| Cel | Wyrażenie |
|---|---|
| pliki z ostatniej doby | `-type f -mtime -1` |
| pliki starsze niż 5 dni | `-type f -mtime +5` |
| zmienione w ciągu 90 minut | `-type f -mmin -90` |
| większe niż 100 MB | `-type f -size +100M` |
| puste | `-type f -empty` |
| tylko katalogi poziomu 1 | `-maxdepth 1 -type d` |
| bez `.git` | `\( -name .git -prune \) -o -type f -print` |
| rozszerzenie bez rozróżniania wielkości | `-iname '*.txt'` |
| zmienione po dacie | `-newermt '2026-10-01'` |
| zapisywalne dla wszystkich | `-perm /o+w` |

## 13. Wzorce wywołań

Pliki z ostatniej doby z datą:

```bash
find /danaco-nexus/danaco-projects/sklep -type f -mtime -1 -printf '%TY-%Tm-%Td %p\n'
```

Największe pliki:

```bash
find /danaco-nexus/danaco-projects/sklep -type f -printf '%s\t%p\n' | sort -rn | head -20
```

Pliki od wskazanej daty:

```bash
find /danaco-nexus/danaco-projects/sklep -type f -newermt '2026-10-01'
```

Pominięcie katalogów ciężkich:

```bash
find . \( -name .git -o -name node_modules \) -prune -o -type f -print
```

Przekazanie do `xargs`:

```bash
find . -type f -name '*.log' -print0 | xargs -0 ls -l
```

Ścieżki i nazwy zastąp wartościami ze zlecenia.

## 14. Diagnoza problemów w kolejności kontroli

1. **Pusty wynik.** Sprawdź `-iname`, punkt startu, `-maxdepth`, `-type`.
2. **Za dużo wyników.** Dodaj `-type f`, `-maxdepth`, pomiń `.git` przez `-prune`.
3. **Zły zakres czasu lub rozmiaru.** Sprawdź znak `+` lub `-` i jednostkę.
4. **Komunikaty o braku dostępu.** `2>/dev/null` albo zawęź punkt startu.
5. **Potok rozbija nazwy.** Dodaj `-print0` i `xargs -0`.
6. **Powolne wykonanie.** `-exec ... {} +`, `-maxdepth`, albo `fd` dla samej nazwy.

## 15. Szablon notatki z wyszukiwania

Dla każdego wyszukiwania zapisz w tej samej kolejności:

1. Punkt startu i zakres głębokości.
2. Kryteria (dosłowne wyrażenie).
3. Liczba trafień.
4. Akcja wykonana na trafieniach.
5. Pliki wynikowe i ich przeznaczenie.
6. Uwagi o katalogach pominiętych.

Zasady notatki: wyrażenie zapisz dosłownie, liczby podawaj z `wc -l`.

## 16. Decyzje przy niejednoznacznej sytuacji

| Sytuacja | Decyzja |
|---|---|
| tylko nazwa pliku | `fd` |
| treść pliku | `rg` |
| złożone kryteria z akcją | `find` |
| usuwanie odwracalne | `-exec rm {} +` |
| usuwanie w katalogu zadania, który znika | `-delete` dopuszczalne |
| nazwy ze spacjami | `-print0 \| xargs -0` |
| bardzo duży zbiór | `find -print0 \| xargs -0` zamiast `-exec ... +` |
| potrzebne dokładnie GNU | `/usr/bin/find` |

## 17. Czego nie robić

- Nie używaj `-delete` na ważnych danych.
- Nie uruchamiaj akcji usuwania bez wcześniejszego `-print`.
- Nie zapisuj wyników w katalogu domowym.
- Nie używaj `-L` bez potrzeby.
- Nie stawiaj akcji przed testami.
- Nie szukaj po treści poleceniem `find -exec grep`, gdy wystarcza `rg`.

## 18. Pomiary

Sprawdzone 02.10.2026:

| Element | Wynik |
|---|---|
| `find` na 5000 plikach w 50 katalogach | 0,002 s |
| `fd` na tym samym drzewie | 0,017 s |
| `-exec ... \;` na 4 plikach | 4 uruchomienia programu |
| `-exec ... +` na 4 plikach | 1 uruchomienie programu |
| `find dane -type f -name '*.txt'` (rejestr) | 3 pliki |

## 19. Łączenie z innymi programami

- `xargs`: wsadowe przetwarzanie listy z `-print0`.
- `fd`: szybsze szukanie po nazwie w dużych drzewach.
- `rg`, `grep`: szukanie po treści plików.
- `du`: zajętość katalogów.
- `sha256sum`: sumy kontrolne zbioru plików.
- `tar`, `rsync`: archiwa i kopie z listy z `find`.

## 20. Przykładowe zlecenia i sposób wykonania

| Zlecenie | Wykonanie |
|---|---|
| „Znajdź pliki większe niż 100 MB” | `find -type f -size +100M -printf '%s\t%p\n'` |
| „Co zmieniło się od wczoraj” | `find -type f -mtime -1` |
| „Wyczyść pliki tymczasowe” | `-print`, lista, `-exec rm {} +` |
| „Pliki z nieprawidłowymi prawami” | `-perm`, `-user`, `-group` |
| „Lista dla xargs” | `-print0` |

Po każdym zleceniu zapisz w raporcie: wyrażenie, liczbę trafień i wykonane akcje.

## 21. Kolejność pracy od początku

1. Ustal punkt startu i kryteria.
2. Dodaj `-type` i zakres głębokości.
3. Pomiń ciężkie katalogi przez `-prune`.
4. Uruchom z `-print` i obejrzyj wynik.
5. Dopiero potem dodaj akcję.

## 22. Licencja programu

GNU findutils (w tym `find`): GPL-3.0-or-later, wolne oprogramowanie bez ograniczeń użycia komercyjnego i
wewnętrznego.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/kryteria-i-wyrazenia.md` | gdy budujesz złożone wyrażenie, `-name` niczego nie znajduje albo znak plus lub minus daje nieoczekiwany wynik |
| `references/usuwanie-potoki-i-wydajnosc.md` | gdy usuwasz pliki, przekazujesz listę do `xargs`, `find` jest wolny albo nie wiesz, który program działa |
| `scripts/zbuduj-drzewo.sh` | gdy potrzebujesz drzewa próbnego do przepisów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `find` · danaco-id-0269 · plik `SKILL.md`
