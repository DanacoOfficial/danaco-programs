---
name: truncate
description: "truncate (uutils coreutils 0.10) ustawia rozmiar pliku: -s 0 zeruje zawartość bez zmiany i-węzła (log otwarty przez proces), -s 1G tworzy plik rzadki (sparse), -s N przycina plik do zadanej długości. Ucięte dane znikają bez kosza. Sięgaj po truncate przy „wyzeruj rosnący log bez restartu procesu”, „plik testowy o zadanym rozmiarze”, „przytnij plik do określonej długości”, „dlaczego du pokazuje 0 dla dużego pliku”. Do plików projektu, które mają zniknąć, użyj rm (przenosi do kosza); truncate nie kasuje przez kosz."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program truncate (uutils coreutils 0.10): MIT"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-devops, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0354
  program: truncate
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.10.0"
---

# truncate — ustawianie rozmiaru pliku

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Składnia i wzorce wywołań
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

Polecenie `truncate` w wersji uutils coreutils 0.10 ustawia rozmiar pliku.

Trzy główne zastosowania:

- **Wyzerowanie pliku.** `truncate -s 0` zeruje zawartość bez zmiany i-węzła, więc proces mający plik otwarty (log) nadal do niego pisze.
- **Plik rzadki.** `truncate -s 1G` tworzy plik o rozmiarze 1 GB, który nie zajmuje miejsca na dysku, dopóki go nie zapiszesz.
- **Przycięcie.** `truncate -s N` skraca plik do N bajtów.

Ucięte dane znikają bez kosza.

### Kiedy użyć `truncate`

- wyzerowanie rosnącego logu bez restartu procesu;
- plik testowy o zadanym rozmiarze (sparse file);
- przycięcie pliku do określonej długości.

### Kiedy nie używać

- Plik ma zniknąć: `rm`, który na tym serwerze przenosi do kosza.
- Zapis pliku czytanego przez inny proces: zapis atomowy przez `mktemp` i `mv`.
- Przycinanie tekstu z polskimi literami: tnij wierszami lub znakami innym narzędziem, bo `truncate` liczy bajty.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| usunięcie pliku | `rm` | nakładka przenosi do kosza `/danaco-nexus/danaco-trash` |
| sprawdzenie rozmiaru | `stat -c %s` | rozmiar logiczny w bajtach |
| zajętość na dysku | `du` | bloki zajęte; `du --apparent-size` rozmiar logiczny |
| wolne miejsce | `df` | dla systemu plików |
| zapis atomowy | `mktemp` i `mv` | czytelnik widzi stary albo nowy plik |
| kopia z zachowaniem rzadkości | `cp`, `rsync -S` | `cp --sparse=never` zapisze pełny rozmiar |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/truncate` |
| Implementacja | uutils coreutils 0.10 (Rust) |
| Odpowiedniki GNU | przedrostek `gnu` (GNU coreutils 9.7) |
| Opis w rejestrze | `danaco-id-0354`, dział `devops` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-devops`.
- Wyniki i próby zapisuj w `$TMPDIR` albo w katalogu projektu, nigdy w `~`.

### Środowisko

- `umask` konta wynosi `0002`: nowe pliki mają prawa 664.
- `/danaco` to ext4 (1,7 TB), więc pliki rzadkie są tam obsługiwane.
- `/tmp` to tmpfs w pamięci.

## 4. Składnia i wzorce wywołań

```
truncate -s ROZMIAR PLIK
```

Rozmiar można podać w bajtach albo z przyrostkiem, na przykład `1G`.

| Wywołanie | Efekt |
|---|---|
| `truncate -s 0 logi/aplikacja.log` | zeruje plik bez zmiany i-węzła |
| `truncate -s 1G rzadki.bin` | plik rzadki 1 GB |
| `truncate -s 3 plik.txt` | zostawia pierwsze trzy bajty |
| `truncate --version` | wersja programu |

### Szczegóły zachowania

- Rozmiar większy niż obecny dopełnia plik zerami (plik rzadki).
- Rozmiar mniejszy niż obecny usuwa nadmiar danych bez kosza.
- I-węzeł pliku się nie zmienia, więc dowiązania twarde i otwarte uchwyty pozostają ważne.
- Ucięcie nie przechodzi przez nakładkę kosza `rm`.

### Wzorce wywołań

Wyzerowanie logu:

```
truncate -s 0 logi/aplikacja.log
```

Plik testowy o rozmiarze 1 GB, który nie zajmuje miejsca:

```
truncate -s 1G rzadki.bin
```

Kontrola rozmiaru logicznego i zajętości:

```
stat -c %s rzadki.bin
du -s rzadki.bin
du -s --apparent-size rzadki.bin
```

## 5. Zasady pracy

- **Ucięcie jest nieodwracalne.** Dane nie trafiają do kosza.
- **Log otwarty bez dopisywania.** Po `-s 0` proces pisze od starej pozycji i zostawia „dziurę” zer.
- **Plik rzadki to nie zajęte miejsce.** `ls` i `du` pokażą różne rozmiary.
- **Rozmiar w bajtach.** Przy tekście UTF-8 ucięcie może przeciąć wielobajtowy znak.
- **Zapis atomowy dla czytelników.** Ucinanie i zapis w miejscu pokazują czytelnikowi pusty lub urwany plik.
- **Pliki do usunięcia.** `rm`, a nie `truncate`.
- **Próby w `$TMPDIR`.** Pliki rzadkie dużych rozmiarów także.

### Nie nadpisuj po cichu

| Polecenie | Efekt |
|---|---|
| `cp --update=none zrodlo cel` | pomija, jeśli cel istnieje |
| `mv -n nowy cel` | przenosi tylko, jeśli cel nie istnieje |
| `cp --backup=numbered nowy cel` | stary cel trafia do `cel.~1~` |

Do przywracania z kosza zawsze `mv -n`.

### Pliki i katalogi tymczasowe

```
d=$(mktemp -d "$TMPDIR/zadanie.XXXXXX")
trap 'rm -rf -- "$d"' EXIT
```

- Zawsze `mktemp` (unikalna nazwa, prawa 700 i 600) w `$TMPDIR`, nigdy stała nazwa w `/tmp`.
- Kilka sesji i kont pracuje równolegle.
- `$TMPDIR` jest czyszczony z plików nieużywanych od 2 dni; wyniki do zachowania przenieś do projektu.

### Czas przenoszenia dużego pliku

Przeniesienie 300 MB poleceniem `mv`:

| Przypadek | Czas |
|---|---|
| w obrębie `/danaco` | 0,00 s (zmiana nazwy) |
| `/danaco` do `/tmp` | 0,10 s (kopia i skasowanie źródła) |
| `/tmp` do `/danaco` | 0,11 s |

- Przy setkach GB różnica to godziny i podwójne zajęcie miejsca w trakcie.
- Przerwany `mv` między systemami plików zostawia niepełną kopię w celu i całe źródło.
- Czy dwie ścieżki leżą na jednym systemie plików: `findmnt -T ŚCIEŻKA -no TARGET`.

## 6. Przepisy

Przepisy tworzą pliki w bieżącym katalogu.

### 6.1. Próba działania

```bash przepis
truncate --version > /dev/null 2>&1 && echo truncate-dziala
# oczekiwane: truncate-dziala
```

### 6.2. Wyzerowanie pliku

```bash przepis
printf 'a\nb\n' > t.log
truncate -s 0 t.log
stat -c %s t.log
# oczekiwane: 0
```

### 6.3. Ten sam i-węzeł po wyzerowaniu

```bash przepis
printf 'x\n' > t.log
przed=$(stat -c %i t.log)
truncate -s 0 t.log
po=$(stat -c %i t.log)
[ "$przed" = "$po" ] && echo ten-sam-inode
# oczekiwane: ten-sam-inode
```

### 6.4. Przycięcie do trzech bajtów

```bash przepis
printf 'abcdef' > p.txt
truncate -s 3 p.txt
cat p.txt
echo
# oczekiwane: abc
```

### 6.5. Plik rzadki: rozmiar logiczny i zajętość

```bash przepis
truncate -s 1G rzadki.bin
stat -c %s rzadki.bin
du -s rzadki.bin | awk '{print "bloki: " $1}'
du -s --apparent-size rzadki.bin | awk '{print "logiczny: " $1}'
# oczekiwane: 1073741824
# oczekiwane: bloki: 0
# oczekiwane: logiczny: 1048576
```

Rozmiar logiczny wynosi 1 GB, a na dysku plik nie zajmuje bloków.

### 6.6. Kopia zachowuje rzadkość

```bash przepis
truncate -s 1G rzadki.bin
cp rzadki.bin kopia.bin
du -s kopia.bin | awk '{print "bloki kopii: " $1}'
# oczekiwane: bloki kopii: 0
```

### 6.7. Kopia z wymuszonym pełnym rozmiarem

```bash przepis
truncate -s 8M r.bin
cp --sparse=never r.bin pelny.bin
du -s pelny.bin | awk '{print "bloki pelnej kopii: " $1}'
# oczekiwane: bloki pelnej kopii: 8192
```

### 6.8. Log otwarty bez dopisywania zostawia dziurę

```bash przepis
exec 3> log.txt
echo "linia" >&3
truncate -s 0 log.txt
echo "po" >&3
stat -c %s log.txt
exec 3>&-
# oczekiwane: 9
```

Proces pamięta pozycję zapisu (6 bajtów), więc po zerowaniu plik ma 6 bajtów zer i 3 bajty nowego tekstu.

### 6.9. Log otwarty w trybie dopisywania

```bash przepis
exec 3>> log.txt
echo "linia" >&3
truncate -s 0 log.txt
echo "po" >&3
stat -c %s log.txt
exec 3>&-
# oczekiwane: 3
```

W trybie dopisywania proces pisze zawsze na końcu, więc nie powstaje dziura.

### 6.10. Zapis atomowy zamiast ucinania

```bash przepis
tmp=$(mktemp "konfig.txt.XXXXXX")
printf 'nowa\n' > "$tmp"
chmod 644 "$tmp"
mv -f "$tmp" konfig.txt
cat konfig.txt
# oczekiwane: nowa
```

### 6.11. Wyzerowanie logu produkcyjnej usługi

```bash przepis-bez-uruchomienia
# powód: dotyczy logu rzeczywistej usługi, a zerowanie niszczy dane bez kosza
truncate -s 0 /var/log/usluga/aplikacja.log
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dane zniknęły bez śladu | `truncate` nie używa kosza | kopia przed zerowaniem, jeśli plan ją przewiduje |
| plik po zerowaniu ma niezerowy rozmiar | proces pisze od starej pozycji | tryb dopisywania w procesie albo restart procesu |
| `du` pokazuje 0 dla dużego pliku | plik rzadki | `du --apparent-size` albo `ls -l` |
| kopia zajmuje 1 GB, oryginał 0 | utracona rzadkość | `cp` bez `--sparse=never`, `rsync -S` |
| ucięty tekst ma urwany znak | cięcie w bajtach | przycinaj wierszami lub znakami |
| inny proces czyta pusty plik | zapis w miejscu | zapis atomowy |

## 8. Weryfikacja wyniku

- Po zerowaniu `stat -c %s plik` zwraca 0.
- I-węzeł nie zmienił się (`stat -c %i`).
- Po utworzeniu pliku rzadkiego `stat -c %s` zgadza się z żądanym rozmiarem, a `du -s` pokazuje 0.
- Po kopii pliku rzadkiego `du` kopii jest zgodne z `du` oryginału.
- Dla logów otwartych przez proces: sprawdź rozmiar po kolejnym zapisie.
- Pliki próbne usunięto poleceniem `rm`.

## 9. Licencja programu

uutils coreutils jest udostępniany na licencji MIT.
Wersje GNU (`gnu*`) są na licencji GPL-3.0-or-later.

Licencja zezwala na dowolne użycie, w tym komercyjne.

## 10. Procedury krok po kroku

### 10.1. Wyzerowanie rosnącego logu

1. Ustal, czy proces otwiera log w trybie dopisywania.
2. Wykonaj `truncate -s 0 sciezka/do/logu`.
3. Sprawdź `stat -c %s` po chwili: rozmiar rośnie od zera, jeśli tryb dopisywania jest włączony.
4. Jeżeli rozmiar od razu jest duży, proces pisze od starej pozycji; zrestartuj go albo zmień tryb otwarcia.

### 10.2. Plik testowy o zadanym rozmiarze

1. Wybierz katalog w `$TMPDIR`.
2. Wykonaj `truncate -s ROZMIAR plik.bin`.
3. Sprawdź rozmiar logiczny: `stat -c %s`.
4. Pamiętaj, że `du` pokaże 0, dopóki plik nie zostanie zapisany.
5. Usuń plik po teście poleceniem `rm`.

### 10.3. Przycięcie pliku

1. Ustal liczbę bajtów do zachowania.
2. Dla tekstu UTF-8 upewnij się, że cięcie nie przypada w środku znaku.
3. Wykonaj `truncate -s N plik`.
4. Sprawdź wynik: `stat -c %s plik` i `cat plik`.

### 10.4. Kopiowanie pliku rzadkiego

1. Użyj `cp` bez `--sparse=never` albo `rsync -S`.
2. Porównaj `du -s` oryginału i kopii.
3. Nie kopiuj pliku rzadkiego przez potok, który gubi rzadkość.

### 10.5. Zmiana pliku czytanego przez inny proces

1. Utwórz plik tymczasowy w tym samym katalogu: `mktemp "nazwa.XXXXXX"`.
2. Zapisz treść i ustaw docelowe prawa.
3. Podmień plik poleceniem `mv -f`.
4. Czytelnik widzi stary albo nowy plik, nigdy w połowie zapisany.

### 10.6. Diagnoza „du i ls pokazują różne rozmiary”

1. Sprawdź rozmiar logiczny: `stat -c %s plik`.
2. Sprawdź zajętość: `du -s plik`.
3. Jeżeli `du` jest mniejsze, plik jest rzadki.
4. Jeżeli `du` jest większe niż suma plików, sprawdź otwarte skasowane pliki (`lsof +L1`).

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| plik rzadki (sparse) | plik, którego dziury nie zajmują miejsca na dysku |
| rozmiar logiczny | liczba bajtów widoczna dla programów (`ls -l`, `stat`) |
| zajętość | liczba bloków faktycznie zapisanych na dysku (`du`) |
| i-węzeł | wpis systemu plików opisujący plik |
| tryb dopisywania | otwarcie pliku, w którym zapis zawsze trafia na koniec |
| dziura | zakres pliku zwracający zera bez zajmowania bloków |
| zapis atomowy | podmiana pliku przez zmianę nazwy, bez stanu pośredniego |
| kosz | katalog `/danaco-nexus/danaco-trash`, do którego `rm` przenosi pliki |

## 12. Najczęstsze pytania

**Czy `truncate` przenosi do kosza?**
Nie. Dane znikają od razu. Do usuwania pliku służy `rm`.

**Czy zerowanie logu wymaga restartu usługi?**
Nie, jeśli usługa otwiera log w trybie dopisywania.

**Dlaczego plik po zerowaniu znów jest duży?**
Proces pisze od starej pozycji i zostawia dziurę zer.

**Ile miejsca zajmuje `truncate -s 1G`?**
Na dysku nic, dopóki plik nie zostanie zapisany.

**Czy kopia pliku rzadkiego jest rzadka?**
Tak dla `cp` i `rsync -S`; `cp --sparse=never` zapisuje pełny rozmiar.

**Czy `truncate` zmienia i-węzeł?**
Nie.

**Jak sprawdzić rozmiar pliku?**
`stat -c %s plik` podaje bajty.

**Czy można `truncate` użyć do powiększenia pliku?**
Tak, rozmiar większy niż obecny dopełnia plik zerami.

**Czy plik rzadki działa na `/tmp`?**
`/tmp` to tmpfs w pamięci; plik rzadki zajmuje tam pamięć dopiero po zapisie.

**Jak sprawdzić, że `truncate -s 1G` utworzył plik o oczekiwanym rozmiarze?**
`stat -c %s rzadki.bin` powinno zwrócić 1073741824.

**Jak sprawdzić, czy dwa pliki dzielą ten sam i-węzeł?**
`stat -c %i` dla obu plików; równe numery oznaczają ten sam i-węzeł.

**Co z dowiązaniami twardymi?**
`stat -c %h` podaje ich liczbę; `du` liczy plik raz, `du --count-links` wielokrotnie.

**Dlaczego `df` pokazuje więcej zajętego miejsca niż suma `du`?**
Skasowane, ale otwarte pliki albo katalogi bez prawa odczytu.

**Czy zerowanie pliku wymaga uprawnień zapisu?**
Tak, do pliku potrzebujesz prawa zapisu, a do katalogu prawa przejścia.

**Czy wynik `truncate` jest widoczny dla procesu czytającego?**
Tak, od razu; proces widzi krótszy lub dłuższy plik.

## 13. Lista kontrolna przed oddaniem

- [ ] Wiadomo, że ucięte dane znikają bez kosza.
- [ ] Przy logu sprawdzono tryb otwarcia przez proces.
- [ ] Rozmiar po operacji potwierdzono przez `stat -c %s`.
- [ ] Przy pliku rzadkim porównano `du` i `ls`.
- [ ] Przy tekście UTF-8 cięcie nie przypada w środku znaku.
- [ ] Do usunięcia pliku użyto `rm`, a nie `truncate`.
- [ ] Pliki rzadkie usunięto po teście poleceniem `rm`.
- [ ] Wiadomo, na jakim systemie plików leży plik (`/danaco`, `/`, `/tmp`).
- [ ] Przy dużych plikach rzadkich sprawdzono, że kopia zachowuje rzadkość.
- [ ] Przy pracy na wspólnym katalogu sprawdzono prawa zapisu i grupę.
- [ ] Wyniki zapisano w katalogu projektu, a próby w `$TMPDIR`.
- [ ] Zerowanie logu produkcyjnej usługi wykonano tylko na polecenie.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/pliki-rzadkie-i-zajetosc.md](references/pliki-rzadkie-i-zajetosc.md) | gdy tworzysz plik rzadki, porównujesz `du`, `ls` i `df` albo kopiujesz duże pliki |
| [references/zerowanie-logow-i-zapis-atomowy.md](references/zerowanie-logow-i-zapis-atomowy.md) | gdy zerujesz log otwarty przez proces, zastanawiasz się nad zapisem atomowym albo wyborem między ucięciem, przeniesieniem i usunięciem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `truncate` · danaco-id-0354 · plik `SKILL.md`
