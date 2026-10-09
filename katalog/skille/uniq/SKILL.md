---
name: uniq
description: "uniq (uutils coreutils 0.10.0) scala powtórzone SĄSIEDNIE wiersze, dlatego zwykle stoi po sort; opcje -c (zlicza wystąpienia), -d (tylko duplikaty), -u (tylko unikaty), -i (ignoruje wielkość liter), -f N (pomija N pól). Sięgaj po uniq przy „ranking najczęstszych wartości”, „top N z logu”, „znajdź zduplikowane wiersze”, „usuń powtórzenia z posortowanej listy”, „ile razy wystąpiła każda wartość”. Bez wcześniejszego sort duplikaty rozrzucone po pliku zostają. Do zliczeń po kolumnie w CSV użyj qsv frequency albo duckdb, do deduplikacji bez sortowania awk."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program uniq (uutils coreutils 0.10.0): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0230
  program: uniq
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# uniq — scalanie powtórzonych wierszy i zliczanie wystąpień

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

Polecenie `uniq` w wersji uutils coreutils 0.10.0 scala powtórzone **sąsiednie** wiersze.
Dlatego zwykle stoi po `sort`: dopiero posortowane wejście zbliża identyczne wiersze do siebie.

Co potrafi:

- scalać sąsiednie powtórzenia do jednego wiersza;
- zliczać wystąpienia każdego wiersza (`-c`);
- zostawiać tylko wiersze powtórzone (`-d`);
- zostawiać tylko wiersze unikalne (`-u`);
- ignorować wielkość liter (`-i`);
- pomijać początkowe pola przy porównywaniu (`-f N`).

### Kiedy użyć `uniq`

- ranking najczęstszych wartości (`sort | uniq -c | sort -rn`);
- znalezienie zduplikowanych wierszy (`-d`);
- usunięcie powtórzeń z posortowanej listy;
- raport „top N” z logu dostępu.

### Kiedy nie używać

- Zliczenia po kolumnie w CSV: `qsv frequency` albo `duckdb` z `GROUP BY`.
- Usuwanie duplikatów bez sortowania, z zachowaniem kolejności: `awk '!s[$0]++'`.
- Lista unikalnych wartości bez zliczeń: wystarczy `sort -u`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| zliczenia po kolumnie w CSV | `qsv frequency`, `duckdb` | `uniq` nie zna cudzysłowów CSV |
| duplikaty bez sortowania | `awk '!s[$0]++'` | trzyma unikalne wiersze w pamięci |
| lista unikalnych wartości | `sort -u` | bez zliczeń |
| sortowanie przed `uniq` | `sort` | opisane w `references/locale-sortowanie-i-wydajnosc.md` |
| część wspólna i różnica list | `comm` | wymaga posortowanych list |
| liczenie wierszy | `wc -l` | osobny skill `wc` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/uniq` |
| Implementacja | uutils coreutils 0.10.0 (Rust), pakiet `coreutils-from-uutils` |
| Odpowiedniki GNU | przedrostek `gnu`, np. `gnusort` (GNU coreutils 9.7) |
| Locale domyślne | `LANG=pl_PL.UTF-8` |
| Opis w rejestrze | `danaco-id-0230`, dział `dane` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dane`.
- Duże pliki trzymaj w katalogu zadania lub w `$TMPDIR`.

## 4. Opcje i wzorce wywołań

| Opcja | Znaczenie |
|---|---|
| `-c` | poprzedza każdy wiersz liczbą wystąpień |
| `-d` | wypisuje tylko wiersze powtórzone (po jednym na grupę) |
| `-u` | wypisuje tylko wiersze unikalne |
| `-i` | ignoruje wielkość liter; zostaje pierwsza postać z grupy (`B`, `b` daje `B`) |
| `-f N` | pomija N początkowych pól przy porównywaniu |

### Wzorce wywołań

Ranking najczęstszych wartości:

```
cut -d' ' -f1 access.log | sort | uniq -c | sort -rn | head -20
```

Wiersze powtórzone w posortowanej liście:

```
sort lista.txt | uniq -d
```

Wiersze występujące tylko raz:

```
sort lista.txt | uniq -u
```

Scalenie powtórzeń niezależnie od wielkości liter:

```
sort -f lista.txt | uniq -i
```

Porównanie z pominięciem pierwszego pola:

```
sort -k2 lista.txt | uniq -f 1
```

Usunięcie powtórzeń bez sortowania (alternatywa):

```
awk '!s[$0]++' lista.txt
```

### Szczegóły zachowania

- `uniq` porównuje tylko sąsiednie wiersze: `b`, `a`, `b` zostaje bez zmian.
- `uniq -c` poprzedza wiersz liczbą wyrównaną spacjami; do dalszego sortowania użyj `sort -k1,1nr`.
- Wyniki `-d` i `-u` dotyczą grup, a nie pojedynczych wierszy.
- `-i` i `sort` muszą działać w tym samym locale, inaczej grupy się rozjadą.

### Narzędzia, z którymi `uniq` pracuje w potoku

| Narzędzie | Najważniejsze użycia przy `uniq` |
|---|---|
| `cut` | `-f2,4 -d$'\t'` wycina pola; `--complement` odwraca wybór; `-s` pomija wiersze bez separatora |
| `sort` | `-k2,2n` sortuje tylko po polu 2 numerycznie (samo `-k2` to od pola 2 do końca wiersza); `-t$'\t'`, `-s` (stabilne), `-u`, `-h`, `-r`, `-S 50%`, `--parallel=8` |
| `head`, `tail` | `head -n N` kończy ranking; `tail -n +2` pomija nagłówek |
| `comm` | `-12` część wspólna, `-23` tylko w pierwszym, `-13` tylko w drugim (listy posortowane) |
| `join` | `-t$'\t'`, `-a 1` (left join), `-v 1` (tylko bez pary); wejście posortowane po kluczu |
| `tr` | `-d '\r'` usuwa CR, `-s ' '` ściska spacje; tylko znaki ASCII |
| `wc` | `-l` liczy wiersze przed i po deduplikacji |
| `diff` | `-u` do przeglądu, `-q` tylko czy różne, `--strip-trailing-cr` |
| `xargs` | `-0`, `-r`, `-n N`, `-P N` dla przetwarzania wielu plików |

### Sortowanie przed `uniq` w praktyce

Lista wejściowa: `Żory Zabrze Łódź Lublin ząbki Ania ala Ćmielów Czersk zebra`.

- `sort` w `pl_PL` układa słownikowo: ala Ania Czersk Ćmielów Lublin Łódź Zabrze ząbki zebra Żory.
- `LC_ALL=C sort` układa bajtowo: Ania Czersk Lublin Zabrze ala zebra ząbki Ćmielów Łódź Żory.
- `sort -f` z uutils ignoruje locale; poprawnie działa `gnusort -f`.
- Do przetwarzania maszynowego używaj `LC_ALL=C` we wszystkich krokach.

Szczegóły i pomiary szybkości: `references/locale-sortowanie-i-wydajnosc.md`.

## 5. Zasady pracy

- **Sortuj przed `uniq`.** Bez tego duplikaty rozrzucone po pliku zostają.
- **Jedno locale w całym potoku.** Przetwarzanie maszynowe: `LC_ALL=C` dla każdego kroku.
- **Usuń CR i końcowe spacje.** Wiersze różniące się niewidocznymi znakami są różne: najpierw `tr -d '\r'`.
- **`pipefail` w skryptach.** `set -o pipefail`; kod 141 przy `| head` zaakceptuj jawnie.
- **Sprawdzaj sumy.** Po `uniq -c` suma liczników równa się liczbie wierszy wejścia.
- **CSV to nie tekst.** Zliczenia po kolumnie robi `qsv` albo `duckdb`.

## 6. Przepisy

Przepisy nie wymagają plików wejściowych: dane powstają w potoku lub w heredocu.

### 6.1. Powtórzenia sąsiednie (próba z rejestru)

```bash przepis
printf 'a\na\nb\n' | uniq -d
# oczekiwane: a
```

Opcja `-d` zostawia tylko wiersz `a`, który wystąpił dwa razy z rzędu.

### 6.2. Niesąsiednie powtórzenia zostają

```bash przepis
printf 'b\na\nb\n' | uniq | tr '\n' ' '
echo
# oczekiwane: b a b
```

Bez `sort` wiersze `b` nie sąsiadują, więc `uniq` ich nie scala.

### 6.3. Scalanie sąsiednich, a `sort -u` scala wszystkie

```bash przepis
printf 'x\nx\ny\nx\n' | uniq | tr '\n' ' '
echo
printf 'x\nx\ny\nx\n' | sort -u | tr '\n' ' '
echo
# oczekiwane: x y x
# oczekiwane: x y
```

### 6.4. Ranking najczęstszych wartości

```bash przepis
cat > access.log <<'EOF'
10.0.0.1 GET /a
10.0.0.2 GET /b
10.0.0.1 GET /c
10.0.0.3 GET /a
10.0.0.1 GET /d
10.0.0.2 GET /e
EOF
LC_ALL=C cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr | head -1 | awk '{print $1, $2}'
# oczekiwane: 3 10.0.0.1
```

Kontrola: suma liczników równa się liczbie wierszy pliku (6).

### 6.5. Tylko wiersze unikalne

```bash przepis
printf 'a\na\nb\nc\nc\n' | uniq -u
# oczekiwane: b
```

### 6.6. Ignorowanie wielkości liter

```bash przepis
printf 'B\nb\nc\n' | uniq -i | head -1
# oczekiwane: B
```

Zostaje pierwsza postać z grupy.

### 6.7. Znak CR psuje scalanie

```bash przepis
printf 'a\r\na\n' | uniq | awk 'END {print "wiersze: " NR}'
printf 'a\r\na\n' | tr -d '\r' | uniq | awk 'END {print "wiersze: " NR}'
# oczekiwane: wiersze: 2
# oczekiwane: wiersze: 1
```

### 6.8. Pomijanie pierwszego pola

```bash przepis
printf 'x a\ny a\nz b\n' | uniq -f 1 | awk 'END {print "wiersze: " NR}'
# oczekiwane: wiersze: 2
```

### 6.9. Deduplikacja bez sortowania

```bash przepis
printf 'b\na\nb\nc\na\n' | awk '!s[$0]++' | tr '\n' ' '
echo
# oczekiwane: b a c
```

### 6.10. Raport z dużego logu klienta

```bash przepis-bez-uruchomienia
# powód: wymaga rzeczywistego pliku logu dostępu klienta
set -o pipefail
LC_ALL=C cut -d' ' -f1 access.log | LC_ALL=C sort | uniq -c | LC_ALL=C sort -k1,1nr | head -20
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `uniq -c` zwraca te same wartości wiele razy | nieposortowane wejście | `sort` przed `uniq` |
| identyczne z wyglądu wiersze nie są scalane | spacje końcowe albo CR z plików Windows | `tr -d '\r'`, obcięcie spacji |
| `-i` nie scala `B` i `b` | `sort` w innym locale | wspólne locale w całym potoku |
| `-i` zostawia dużą literę | zostaje pierwsza postać z grupy | to zachowanie programu |
| kod 141 w skrypcie | SIGPIPE przy `| head` z `pipefail` | zaakceptuj jawnie |
| `cut` rozcina pole z cudzysłowem | CSV z cudzysłowami | `qsv`, `duckdb` albo `mlr` |

Pełne omówienie wzorców i błędów: `references/wzorce-potokow-i-weryfikacja.md`.

## 8. Weryfikacja wyniku

- Liczba wierszy przed i po (`wc -l`) zgadza się z oczekiwaną.
- Przy `-c` suma liczników równa się liczbie wierszy wejścia.
- Grupy z `-d` i `-u` razem dają wszystkie grupy z `uniq` bez opcji.
- Potok w skrypcie ma `set -o pipefail`, a kod wyjścia jest sprawdzony.
- Próbka wyrywkowa (`shuf -n 20`) potwierdza sens wyniku.

## 9. Licencja programu

uutils coreutils jest udostępniany na licencji MIT.
Wersje GNU (`gnu*`) są na licencji GPL-3.0-or-later.

Licencja zezwala na dowolne użycie, w tym komercyjne.
Nie dotyczy przetwarzanych danych.

## 10. Procedury krok po kroku

### 10.1. Raport „top N” z logu

1. Wytnij pole z wartością: `cut -d' ' -f1 access.log`.
2. Posortuj: `LC_ALL=C sort`.
3. Zlicz: `uniq -c`.
4. Posortuj malejąco po liczbie: `LC_ALL=C sort -k1,1nr`.
5. Ogranicz: `head -N`.
6. Zweryfikuj: suma liczników równa się liczbie wierszy pliku.

### 10.2. Znalezienie duplikatów w liście

1. Oczyść wiersze z CR: `tr -d '\r'`.
2. Posortuj listę.
3. Wypisz powtórzone: `uniq -d`.
4. Policz grupy: `uniq -d | wc -l`.

### 10.3. Lista wartości występujących tylko raz

1. Posortuj listę.
2. Użyj `uniq -u`.
3. Porównaj z wynikiem `uniq -d`: razem dają wszystkie grupy.

### 10.4. Różnica dwóch list

1. Posortuj obie listy z `-u` i wspólnym `LC_ALL=C`.
2. Dla elementów nowych: `comm -13 stare nowe`.
3. Dla elementów usuniętych: `comm -23 stare nowe`.
4. Sprawdź bilans liczby wierszy.

### 10.5. Deduplikacja z zachowaniem kolejności

1. Użyj `awk '!s[$0]++' plik`.
2. Zauważ, że pamięć rośnie z liczbą unikalnych wierszy.
3. Gdy kolejność nie jest ważna, `LC_ALL=C sort -u` jest szybsze.

### 10.6. Porównanie bez uwzględnienia wielkości liter

1. Posortuj w jednym locale (`sort -f` z `gnusort`, gdy potrzebny locale polski).
2. Zastosuj `uniq -i`.
3. Pamiętaj, że wynik zawiera pierwszą postać z grupy.

### 10.7. Zliczenie wartości w kolumnie TSV

1. Wytnij kolumnę: `cut -d$'\t' -f2 dane.tsv`.
2. Pomiń nagłówek: `tail -n +2 dane.tsv | cut -d$'\t' -f2`.
3. Posortuj: `LC_ALL=C sort`.
4. Zlicz: `uniq -c`.
5. Posortuj po liczbie: `LC_ALL=C sort -k1,1nr`.
6. Dla CSV z cudzysłowami zamiast tego użyj `qsv frequency` albo `duckdb`.

### 10.8. Kontrola jakości listy po deduplikacji

1. Policz wiersze wejścia: `wc -l wejscie`.
2. Policz unikalne: `LC_ALL=C sort -u wejscie | wc -l`.
3. Policz grupy: `LC_ALL=C sort wejscie | uniq | wc -l`; oba wyniki muszą być równe.
4. Policz grupy powtórzone: `LC_ALL=C sort wejscie | uniq -d | wc -l`.
5. Zapisz liczby w raporcie obok wyniku.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| wiersz sąsiedni | wiersz bezpośrednio po poprzednim w strumieniu |
| grupa | ciąg identycznych sąsiednich wierszy |
| duplikat | wiersz powtórzony w grupie |
| unikat | wiersz występujący w grupie jeden raz |
| `LC_ALL=C` | porównywanie bajtowe, szybkie i powtarzalne |
| `pipefail` | tryb powłoki zwracający błąd, gdy zawiedzie dowolny krok potoku |
| SIGPIPE | sygnał, gdy odbiorca zamknął potok (kod 141) |
| uutils | implementacja poleceń coreutils w języku Rust |
| ranking | lista wartości posortowana malejąco według liczby wystąpień |
| stabilne sortowanie | sortowanie zachowujące kolejność wierszy o równych kluczach |
| TSV | plik z kolumnami rozdzielonymi tabulatorem |
| pole | fragment wiersza rozdzielony separatorem, np. spacją |

## 12. Najczęstsze pytania

**Dlaczego `uniq` nie usuwa wszystkich duplikatów?**
Porównuje tylko wiersze sąsiednie. Posortuj wejście.

**Czym różni się `sort -u` od `sort | uniq`?**
Wynik listy jest ten sam; `uniq` dodaje opcje `-c`, `-d` i `-u`.

**Jak policzyć wystąpienia?**
`sort | uniq -c`; do rankingu dodaj `sort -k1,1nr`.

**Jak zachować kolejność pierwszych wystąpień?**
`awk '!s[$0]++'`.

**Dlaczego `-i` zostawia dużą literę?**
Zostaje pierwsza postać z grupy.

**Jak zliczać wartości w kolumnie CSV?**
`qsv frequency` albo `duckdb` z `GROUP BY`.

**Czy `uniq` działa na plikach z Windows?**
Po usunięciu CR (`tr -d '\r'`).

**Dlaczego wynik potoku się różni na innym serwerze?**
Mogło się zmienić locale; ustaw `LC_ALL=C` w całym potoku.

**Jak policzyć, ile jest różnych wartości?**
`LC_ALL=C sort plik | uniq | wc -l`, albo krócej `LC_ALL=C sort -u plik | wc -l`.

**Jak znaleźć wiersze, które powtarzają się najczęściej?**
`LC_ALL=C sort plik | uniq -c | LC_ALL=C sort -k1,1nr | head`.

**Czy mogę porównywać tylko część wiersza?**
Tak, opcją `-f N` pomijasz początkowe pola; posortuj wcześniej po tym samym polu.

**Czy `uniq` czyta wiele plików?**
Przekaż je przez `cat` albo `sort` do jednego strumienia.

**Czy kolejność wyniku `uniq -c` jest gwarantowana?**
Wynik zachowuje kolejność wejścia; ranking wymaga dodatkowego `sort -k1,1nr`.

**Co robi `sort -s`?**
Sortowanie stabilne, czyli zachowuje względną kolejność wierszy o równych kluczach.

## 13. Lista kontrolna przed oddaniem

- [ ] Wejście posortowane przed `uniq`.
- [ ] Wszystkie kroki potoku w tym samym locale.
- [ ] CR i końcowe spacje usunięte, jeśli dane pochodzą z Windows.
- [ ] `set -o pipefail` w skryptach.
- [ ] Suma liczników równa się liczbie wierszy wejścia.
- [ ] Liczby wierszy przed i po sprawdzone.
- [ ] Wybrano właściwe narzędzie: `uniq`, `sort -u` albo `awk`.
- [ ] Dla CSV z cudzysłowami użyto `qsv`, `duckdb` albo `mlr`.
- [ ] Kod wyjścia potoku sprawdzony.
- [ ] Wynik rankingu posortowano po liczbie, a nie po wartości.
- [ ] Opcja `-i` użyta ze świadomością, że zostaje pierwsza postać z grupy.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/locale-sortowanie-i-wydajnosc.md](references/locale-sortowanie-i-wydajnosc.md) | gdy sortowanie przed `uniq` daje nieoczekiwaną kolejność, gdy dane mają polskie znaki albo gdy plik jest duży |
| [references/wzorce-potokow-i-weryfikacja.md](references/wzorce-potokow-i-weryfikacja.md) | gdy budujesz raport „top N”, porównujesz listy, piszesz skrypt z `pipefail` albo weryfikujesz deduplikację |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `uniq` · danaco-id-0230 · plik `SKILL.md`
