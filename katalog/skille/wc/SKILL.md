---
name: wc
description: "wc (uutils coreutils 0.10.0) liczy wiersze (-l), słowa (-w), bajty (-c) i znaki (-m, polska litera to jeden znak) w plikach albo strumieniu; szybko mierzy wynik, zanim trafi do kontekstu. Sięgaj po wc przy „ile wierszy ma plik CSV albo log”, „ile wyników zwróciło polecenie”, „liczba znaków tekstu (limit SMS, meta description)”, „ile bajtów ma plik”, „czy potok nie zgubił rekordów”. Opcja -l liczy znaki końca wiersza, więc ostatni wiersz bez końca nie jest liczony, a nagłówek CSV jest. Do liczby rekordów CSV z polami wielowierszowymi użyj qsv count, do statystyk kodu scc."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program wc (uutils coreutils 0.10.0): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-dane, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0237
  program: wc
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# wc — liczenie wierszy, słów, znaków i bajtów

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

Polecenie `wc` w wersji uutils coreutils 0.10.0 liczy cztery rzeczy:

- wiersze (`-l`);
- słowa (`-w`);
- bajty (`-c`);
- znaki (`-m`), przy czym polska litera to jeden znak.

Działa na plikach albo na strumieniu ze standardowego wejścia.
Szybko mierzy wynik, zanim trafi on do kontekstu: ile wierszy zwrócił potok, jak duża jest odpowiedź, ile znaków ma tekst.

### Kiedy użyć `wc`

- ile wierszy ma plik CSV albo log;
- ile wyników zwróciło polecenie;
- liczba znaków tekstu (limit SMS, meta description);
- rozmiar odpowiedzi w bajtach przed wklejeniem do kontekstu;
- kontrola, czy potok nie zgubił rekordów (liczba przed i po).

### Kiedy nie używać

- Liczba rekordów CSV z polami wielowierszowymi: `qsv count`.
- Statystyki kodu (wiersze kodu, komentarze, puste): `scc`.
- Rozmiar katalogu na dysku: `du`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| rekordy CSV z polami wielowierszowymi | `qsv count` | `wc -l` liczy znaki końca wiersza |
| statystyki kodu | `scc` | `wc` nie rozróżnia komentarzy |
| liczba wierszy z dopasowaniem | `grep -c` | liczy tylko pasujące wiersze |
| liczba unikalnych wartości | `sort -u` i `wc -l` | osobny skill `uniq` |
| rozmiar plików w katalogu | `du` | `wc -c` liczy bajty zawartości |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/wc` |
| Implementacja | uutils coreutils 0.10.0 (Rust), pakiet `coreutils-from-uutils` |
| Odpowiedniki GNU | przedrostek `gnu` dla innych poleceń paczki (GNU coreutils 9.7) |
| Locale domyślne | `LANG=pl_PL.UTF-8` |
| Opis w rejestrze | `danaco-id-0237`, dział `dane` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-dane`.

## 4. Opcje i wzorce wywołań

| Opcja | Co liczy |
|---|---|
| `-l` | znaki końca wiersza (`\n`) |
| `-w` | słowa |
| `-c` | bajty |
| `-m` | znaki |

### Którą opcję wybrać

| Pytanie | Opcja |
|---|---|
| ile znaków ma tekst (SMS, meta description) | `-m` |
| ile bajtów zajmie plik lub pole w bazie | `-c` |
| ile słów | `-w` |
| ile wierszy | `-l` |

Szczegóły o znakach i bajtach w UTF-8: `references/znaki-bajty-i-utf8.md`.

### Wzorce wywołań

Liczba wierszy kilku plików:

```
wc -l zamowienia.csv klienci.csv
```

Sama liczba wierszy, bez nazwy pliku:

```
wc -l < zamowienia.csv
```

Liczba znaków i bajtów tekstu:

```
echo 'Zażółć' | wc -m -c
```

Liczba wyników innego polecenia:

```
rg -l 'ostrzezenie' | wc -l
```

Liczba rekordów CSV bez nagłówka:

```
echo $(( $(wc -l < dane.csv) - 1 ))
```

### Szczegóły zachowania

- `-l` liczy znaki końca wiersza, więc ostatni wiersz bez `\n` nie jest liczony.
- Nagłówek CSV jest liczony jako zwykły wiersz.
- Przy kilku plikach `wc` dopisuje wiersz `total`; do samej liczby użyj `wc -l < plik`.
- `echo 'Zażółć' | wc -m -c` pokazuje 7 znaków i 11 bajtów (z końcem wiersza).
- Opcje łączy się: `-m -c` wypisuje obie liczby.
- Bez opcji `wc` wypisuje wiersze, słowa i bajty.
- Bez nazwy pliku `wc` czyta ze standardowego wejścia.
- Puste wejście daje 0 dla każdej liczby.

### Narzędzia, z którymi `wc` pracuje w potoku

| Narzędzie | Najważniejsze użycia przy `wc` |
|---|---|
| `head`, `tail` | `-n N`, `-c N` (bajty), `tail -n +2` pomija nagłówek przed liczeniem |
| `cat` | `cat -A` pokazuje `^M` (CRLF) i tabulatory `^I`; łączy pliki do jednego strumienia |
| `cut` | `-f2,4 -d$'\t'` wycina pola; uutils `cut -c` liczy znaki, GNU liczy bajty |
| `sort`, `uniq` | `LC_ALL=C sort -u plik | wc -l` liczy unikalne wiersze |
| `grep` | `grep -c wzorzec` liczy wiersze z dopasowaniem |
| `find`, `xargs` | `find . -name '*.log' -print0 | xargs -0 cat | wc -l` sumuje wiersze plików |
| `split` | `split -l 100000`, `split -n l/4` dzieli plik bez łamania wierszy |
| `tr` | `-d '\r'` usuwa CR przed liczeniem bajtów |
| `diff` | `-q` mówi tylko, czy pliki różne |
| `qsv` | `qsv count` liczy rekordy CSV z polami wielowierszowymi |

## 5. Zasady pracy

- **Znaki a bajty.** Limit znaków mierz `-m`, limit rozmiaru `-c`.
- **Koniec wiersza.** Pamiętaj, że `echo` dopisuje `\n`; do tekstu bez niego użyj `printf '%s'`.
- **Nagłówek CSV.** Liczba rekordów to `wc -l` minus 1.
- **Pola wielowierszowe.** W CSV z takimi polami użyj `qsv count`.
- **Sama liczba.** W skryptach `wc -l < plik`, bez nazwy pliku.
- **Weryfikacja potoku.** Porównaj liczby przed i po; używaj `set -o pipefail`.
- **Locale UTF-8** przy pomiarze znaków.
- **Wyniki w raporcie.** Podawaj liczbę razem z opcją, którą ją uzyskano.
- **Duże wyniki.** Zapisuj je do pliku i podawaj tylko liczby oraz fragment.

## 6. Przepisy

Przepisy nie wymagają plików wejściowych: dane powstają w potoku lub w pliku tworzonym w przepisie.

### 6.1. Liczba wierszy (próba z rejestru)

```bash przepis
printf 'a\nb\n' | wc -l
# oczekiwane: 2
```

### 6.2. Ostatni wiersz bez końca nie jest liczony

```bash przepis
printf 'a\nb' | wc -l
# oczekiwane: 1
```

### 6.3. Znaki a bajty dla polskich liter

```bash przepis
printf '%s' 'Zażółć gęślą jaźń' | LC_ALL=C.UTF-8 wc -m
printf '%s' 'Zażółć gęślą jaźń' | LC_ALL=C.UTF-8 wc -c
# oczekiwane: 17
# oczekiwane: 26
```

Tekst ma 17 znaków i 26 bajtów, bo dziewięć liter ma dwa bajty.

### 6.4. Liczba słów

```bash przepis
printf 'jeden dwa trzy\n' | wc -w
# oczekiwane: 3
```

### 6.5. Kilka plików i wiersz `total`

```bash przepis
printf 'a\nb\n' > a.txt
printf 'c\nd\ne\n' > b.txt
wc -l a.txt b.txt
# oczekiwane: total
```

### 6.6. Sama liczba bez nazwy pliku

```bash przepis
printf 'a\nb\nc\n' > p.txt
wc -l < p.txt
# oczekiwane: 3
```

### 6.7. Liczba rekordów CSV bez nagłówka

```bash przepis
printf 'id,x\n1,a\n2,b\n' > d.csv
echo "rekordy: $(( $(wc -l < d.csv) - 1 ))"
# oczekiwane: rekordy: 2
```

### 6.8. Plik z Windows ma dodatkowe bajty

```bash przepis
printf 'a\r\nb\r\n' > w.txt
wc -c < w.txt
tr -d '\r' < w.txt | wc -c
# oczekiwane: 6
# oczekiwane: 4
```

Liczba wierszy jest ta sama, ale bajtów jest więcej o jeden `\r` na wiersz.

### 6.9. Kontrola liczby rekordów po filtrze

```bash przepis
printf 'a\nb\na\nc\na\n' > wejscie.txt
rekordy_przed=$(wc -l < wejscie.txt)
rekordy_po=$(grep -c '^a$' wejscie.txt)
echo "przed: $rekordy_przed, po: $rekordy_po"
# oczekiwane: przed: 5, po: 3
```

### 6.10. Rozmiar odpowiedzi dużego polecenia

```bash przepis-bez-uruchomienia
# powód: wynik zależy od zawartości katalogu projektu klienta
rg --files | wc -l
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `wc -l` o jeden mniej niż wierszy | brak `\n` w ostatnim wierszu | `awk 'END {print NR}'` |
| liczba rekordów o jeden za duża | nagłówek CSV liczony | odejmij 1 |
| więcej wierszy niż rekordów CSV | pola wielowierszowe | `qsv count` |
| `total` w wyniku | kilka plików | `wc -l < plik` albo `cat ... | wc -l` |
| limit znaków przekroczony przy polskich literach | użyto `-c` zamiast `-m` | `wc -m` |
| `wc -c` większe w pliku z Windows | dodatkowe bajty `\r` | `tr -d '\r'` |

Pełne omówienie: `references/znaki-bajty-i-utf8.md` i `references/liczenie-wierszy-i-weryfikacja.md`.

## 8. Weryfikacja wyniku

- Liczba z `wc -l` zgadza się z oczekiwaną po uwzględnieniu nagłówka.
- Przy pomiarze znaków użyto `-m`, a nie `-c`.
- Przy kilku plikach liczba pochodzi z `wc -l < plik` albo uwzględnia wiersz `total`.
- Przy dzieleniu plików suma `wc -l` części równa się `wc -l` oryginału.
- Potok ma `set -o pipefail`; liczba wejścia i wyjścia jest wyjaśniona.

## 9. Licencja programu

uutils coreutils jest udostępniany na licencji MIT.
Wersje GNU (`gnu*`) są na licencji GPL-3.0-or-later.

Licencja zezwala na dowolne użycie, w tym komercyjne.
Nie dotyczy przetwarzanych danych.

## 10. Procedury krok po kroku

### 10.1. Liczba rekordów pliku CSV

1. Policz wiersze: `wc -l < dane.csv`.
2. Odejmij nagłówek.
3. Jeżeli plik może mieć pola wielowierszowe, użyj `qsv count`.
4. Zapisz liczbę w raporcie obok nazwy pliku.

### 10.2. Limit znaków tekstu (SMS, meta description)

1. Zapisz tekst bez końca wiersza: `printf '%s' 'tekst' > tekst.txt`.
2. Policz znaki: `wc -m < tekst.txt`.
3. Porównaj z limitem.
4. Nie używaj `-c`, bo polskie litery mają po dwa bajty.

### 10.3. Rozmiar odpowiedzi przed wklejeniem do kontekstu

1. Zapisz wynik polecenia do pliku w `$TMPDIR`.
2. Policz bajty: `wc -c < plik`.
3. Policz wiersze: `wc -l < plik`.
4. Jeżeli wynik jest duży, ogranicz go (`head -n`) i zapisz resztę w pliku.

### 10.4. Kontrola potoku przed i po

1. Policz wejście: `wc -l < wejscie`.
2. Uruchom potok z `set -o pipefail`.
3. Policz wynik: `wc -l < wynik`.
4. Wyjaśnij różnicę: filtr, deduplikacja, nagłówek.

### 10.5. Weryfikacja podziału pliku

1. Podziel: `split -n l/4 -d --additional-suffix=.txt duzy.txt cz_`.
2. Policz części: `wc -l cz_*.txt`; suma musi równać się `wc -l duzy.txt`.
3. Scal i porównaj: `cat cz_*.txt | cmp - duzy.txt && echo identyczne`.

### 10.6. Liczba wyników wyszukiwania

1. Uruchom wyszukiwanie z wynikiem po jednym na wiersz.
2. Przekaż do `wc -l`.
3. Pamiętaj, że puste wyjście daje 0.

### 10.7. Liczba unikalnych wartości

1. Wytnij kolumnę albo przygotuj listę po jednej wartości w wierszu.
2. Posortuj i usuń powtórzenia: `LC_ALL=C sort -u lista.txt`.
3. Policz: `| wc -l`.
4. Dla dużych plików pamiętaj, że `LC_ALL=C` jest wielokrotnie szybsze niż locale polskie.

### 10.8. Suma wierszy wielu plików

1. Wskaż pliki: `find dane -name '*.tsv' -print0`.
2. Połącz strumień: `xargs -0 cat`.
3. Policz: `wc -l`.
4. Jeżeli pliki mają nagłówki, odejmij ich liczbę.

### 10.9. Kontrola rozmiaru pliku przed wysłaniem

1. Policz bajty: `wc -c < plik`.
2. Porównaj z limitem miejsca docelowego.
3. Gdy limit jest w znakach, policz `wc -m < plik`.
4. Zapisz oba wyniki w raporcie.

### 10.10. Liczba słów dokumentu

1. Skonwertuj dokument do czystego tekstu, jeśli jest w innym formacie.
2. Policz: `wc -w < dokument.txt`.
3. Pamiętaj, że słowo to ciąg znaków rozdzielony białymi znakami.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| bajt | jednostka zapisu; polska litera z ogonkiem zajmuje dwa bajty w UTF-8 |
| znak | jednostka tekstu; polska litera to jeden znak |
| koniec wiersza | znak `\n` zamykający wiersz |
| `total` | wiersz sumy przy kilku plikach |
| rekord CSV | jedna pozycja danych, może zajmować kilka wierszy |
| CRLF | koniec wiersza w plikach Windows (`\r\n`) |
| `pipefail` | tryb powłoki zwracający błąd, gdy zawiedzie dowolny krok potoku |
| uutils | implementacja poleceń coreutils w języku Rust |
| słowo | ciąg znaków rozdzielony białymi znakami |
| strumień | dane czytane ze standardowego wejścia, np. z potoku |
| UTF-8 | kodowanie, w którym litera z ogonkiem zajmuje dwa bajty |
| filtr | krok potoku zmniejszający liczbę wierszy |

## 12. Najczęstsze pytania

**Dlaczego `wc -l` daje o jeden mniej?**
Ostatni wiersz nie ma znaku końca wiersza.

**Jak policzyć znaki, a nie bajty?**
Opcją `-m`.

**Jak dostać samą liczbę bez nazwy pliku?**
`wc -l < plik`.

**Dlaczego plik CSV ma o jeden wiersz więcej niż rekordów?**
`wc -l` liczy też nagłówek.

**Co oznacza wiersz `total`?**
Suma po wszystkich podanych plikach.

**Czy `wc` liczy puste wiersze?**
Tak, każdy znak końca wiersza jest liczony.

**Jak policzyć rekordy CSV z polami wielowierszowymi?**
`qsv count`.

**Czy `wc` działa na stdin?**
Tak, bez nazwy pliku czyta ze standardowego wejścia.

**Jak policzyć wiersze z dopasowaniem?**
`grep -c wzorzec plik` albo `grep wzorzec plik | wc -l`.

**Czy opcje można łączyć?**
Tak. `wc -m -c` wypisuje liczbę znaków i bajtów.

**Dlaczego `wc -c` na pliku z polskim tekstem jest większe niż liczba liter?**
Litery z ogonkiem zajmują po dwa bajty w UTF-8.

**Czy `wc` liczy ostatni wiersz bez końca wiersza jako słowa?**
Słowa tak (`-w`), ale nie jako wiersz (`-l`).

**Jak policzyć rekordy pliku CSV z nagłówkiem?**
`wc -l` minus 1, a przy polach wielowierszowych `qsv count`.

**Czy `wc` ma wersję GNU?**
Dla innych poleceń paczki tak (przedrostek `gnu`); `wc` w `PATH` to uutils.

## 13. Lista kontrolna przed oddaniem

- [ ] Użyto `-m` dla znaków i `-c` dla bajtów.
- [ ] Uwzględniono nagłówek CSV.
- [ ] Do samej liczby użyto `wc -l < plik`.
- [ ] Wiadomo, czy ostatni wiersz ma znak końca.
- [ ] Pola wielowierszowe CSV obsłużono przez `qsv count`.
- [ ] Liczby przed i po potoku wyjaśnione.
- [ ] Przy kilku plikach wiersz `total` uwzględniony albo pominięty świadomie.
- [ ] Tekst do pomiaru znaków zapisany bez końca wiersza (`printf '%s'`).
- [ ] Locale UTF-8 ustawione jawnie przy pomiarze znaków.
- [ ] Pliki z Windows znormalizowane (`tr -d '\r'`) przed porównaniem bajtów.
- [ ] Podział pliku zweryfikowany sumą wierszy i `cmp`.
- [ ] Wynik podany bez nazwy pliku, jeśli ma trafić do skryptu.
- [ ] Wynik zapisany w raporcie razem z opcją, którą go uzyskano.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/znaki-bajty-i-utf8.md](references/znaki-bajty-i-utf8.md) | gdy liczysz długość tekstu z polskimi literami, limity SMS i meta description albo wynik `-c` nie zgadza się z liczbą znaków |
| [references/liczenie-wierszy-i-weryfikacja.md](references/liczenie-wierszy-i-weryfikacja.md) | gdy `wc -l` daje nieoczekiwaną liczbę, liczysz rekordy CSV, sprawdzasz potok albo podział pliku |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wc` · danaco-id-0237 · plik `SKILL.md`
