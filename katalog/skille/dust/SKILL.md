---
name: dust
description: "dust 1.2.6: zajętość dysku jako drzewo największych katalogów i plików z udziałem procentowym, bez interakcji i wielowątkowo; -n liczba pozycji, -d głębokość, -r od największych, -F tylko pliki, -D tylko katalogi, -X wykluczenie ścieżki, -x jeden system plików, -s rozmiar pozorny, -o b bajty, -j JSON. Sięgaj po ten skill przy zleceniach: co zajmuje miejsce na dysku, które katalogi lub pliki są największe, dlaczego partycja się zapełnia, gdzie posprzątać, ranking największych plików do raportu, zajętość katalogu projektu lub dzienników, porównanie z du. Na dużych drzewach ogranicz zakres (-d, -x, -T, timeout); wolne miejsce całego systemu plików pokazuje df."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dust: Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie dust (bez roota, katalogi innych kont przez sudo); danaco-server: brak dust, odpowiednik du przez ssh danaco-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1217
  program: dust
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "1.2.6"
---

# dust — co zajmuje miejsce na dysku

Polecenie `dust` przechodzi drzewo katalogów wielowątkowo i wypisuje największe pozycje jako drzewo z
rozmiarem i udziałem procentowym w całości. W jednym wywołaniu odpowiada na pytanie, które `du` wymaga
potoku `du | sort | head`: gdzie w głąb drzewa siedzą gigabajty. Działa bez interakcji, więc nadaje się
dla agenta i do raportów; `-j` daje JSON do dalszej obróbki.

Najważniejsza wiedza: rozmiar domyślny to zajętość na dysku (bloki), taka sama jak `du -s -B1`;
`-s` przełącza na rozmiar pozorny (długość plików). `-X` z relatywną ścieżką liczy ją względem
skanowanego katalogu, nie bieżącego — wykluczaj ścieżkami bezwzględnymi. Na dużych drzewach `dust`
używa wszystkich rdzeni i obciąża dysk: ograniczaj głębokość, system plików i liczbę wątków.

Ten plik jest rdzeniem paczki. Szczegóły i skrypt wymienia sekcja „Pliki paczki” na końcu.

## 1. Do czego służy `dust`

- Co zajmuje miejsce na dysku albo w katalogu projektu.
- Które katalogi lub pliki są największe (ranking do raportu).
- Dlaczego partycja się zapełnia: gdzie przybyło danych.
- Gdzie posprzątać: dzienniki, pamięci podręczne, obrazy kontenerów, stare wyniki.
- Pliki zmienione w ostatnich dniach, które zajmują najwięcej (`-M`).
- Liczba plików w katalogach (`-f`), gdy problemem są i-węzły, nie bajty.

## 2. Kiedy inny program zamiast `dust`

| Zadanie | Program | Dlaczego |
|---|---|---|
| wolne miejsce całego systemu plików | `df -h` | `dust` liczy tylko wskazane drzewo |
| suma jednego katalogu w skrypcie | `du -s -B1` | jedna liczba, bez drzewa |
| pliki większe niż próg | `find -size +1G` | prosty warunek, bez sumowania |
| interaktywne przeglądanie i kasowanie | `ncdu` (dla człowieka w terminalu) | `dust` nie kasuje |
| duplikaty plików | `czkawka_cli`, sumy `sha256sum` | `dust` nie porównuje treści |
| miejsce zajęte przez Dockera | `docker system df` | uwzględnia warstwy współdzielone |
| zajętość i-węzłów | `df -i` | `dust -f` liczy pliki tylko w drzewie |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `dust`, plik `/danaco-nexus/danaco-programs/bin/dust` |
| Program | `/danaco-nexus/danaco-programs/devops/dust/program/dust` (binarka statyczna musl) |
| Wersja | `dust --version` → `Dust 1.2.6` (plik `WERSJA` obok programu) |
| Źródło | wydanie GitHub bootandy/dust |
| Licencja | Apache-2.0 (`program/LICENSE`) |
| Konfiguracja | brak pliku; opcja `--config PLIK` przyjmuje własny plik ustawień |
| Uprawnienia | bez roota; katalogi niedostępne są pomijane z komunikatem |
| danaco-server | brak `dust`; odpowiednik `du` (`/usr/bin/du`) przez `ssh danaco-server` |

## 4. Szybki start

```bash
dust -c -b -P -n 20 /danaco-nexus/danaco-projects         # 20 największych pozycji, bez kolorów i pasków
dust -c -P -r -d 1 /var/log                                # pierwszy poziom, od największych
dust -c -b -P -F -n 10 /danaco-nexus/danaco-cache          # 10 największych plików
dust -j -o b -d 1 /var/log | jq .                         # JSON w bajtach
```

W wyniku dla agenta zawsze `-c` (bez kolorów ANSI) i `-P` (bez paska postępu na stderr); `-b` usuwa
paski procentowe, gdy liczy się tylko rozmiar.

## 5. Jak czytać wynik

```text
 980Ki     ┌── sredni.bin│████████████░        │  25%
984Ki   ┌─┴ c           │█████████████        │  25%
2.9Mi   │   ┌── duzy.bin│████████████████████ │  75%
3.8Mi ┌─┴ d             │█████████████████████│ 100%
```

- Kolejność domyślna: największe na dole, korzeń w ostatnim wierszu; `-r` odwraca (korzeń na górze).
- Rozmiar z jednostkami binarnymi (`Ki`, `Mi`, `Gi`); `-o b` daje bajty, `-o si` potęgi 1000.
- Procent to udział w korzeniu skanu, nie w dysku.
- `-n N` wybiera N największych pozycji z całego drzewa (plus wiersz korzenia), a nie N na poziom.
- Bez `-p` ścieżki są skrócone do nazwy; `-p` daje pełne ścieżki względem argumentu.
- Ścieżki niedostępne: komunikat „Did not have permissions for all directories”; suma jest wtedy
  zaniżona. `--print-errors` wymienia te katalogi.

## 6. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-n N` | N największych pozycji (domyślnie wysokość terminala) |
| `-d N` | głębokość drzewa (`-d 1` = bezpośrednie podkatalogi) |
| `-r` | odwrócona kolejność: największe na górze |
| `-F` | tylko pliki (ranking największych plików) |
| `-D` | tylko katalogi |
| `-X ŚCIEŻKA` | wyklucz ścieżkę (bezwzględną albo względną wobec skanowanego katalogu) |
| `-x` | nie wychodź poza system plików argumentu |
| `-s` | rozmiar pozorny (długość) zamiast bloków |
| `-o b` / `-o si` / `-o g` | jednostki: bajty, potęgi 1000, stałe GiB |
| `-z ROZMIAR` | pomiń pozycje mniejsze niż próg (np. `-z 100M`) |
| `-e REGEX` / `-v REGEX` | tylko pasujące / bez pasujących ścieżek |
| `-i` | pomiń pliki ukryte |
| `-f` | rozmiar katalogu = liczba plików |
| `-M +N` / `-M -N` | pliki modyfikowane ponad / poniżej N dni temu |
| `-j` | JSON na standardowe wyjście |
| `-T N` | liczba wątków |
| `-c`, `-b`, `-P` | bez kolorów, bez pasków, bez postępu |
| `-p` | pełne ścieżki |
| `-R` | tryb dla czytnika ekranu: kolumna głębokości, bez pasków |
| `--skip-total` | bez wiersza korzenia |
| `--print-errors` | wypisz ścieżki z błędami dostępu |

Pełna lista, filtry czasu i formaty: `references/opcje-i-filtry.md`.

## 7. Bloki a rozmiar pozorny

| Wywołanie | Wynik dla katalogu testowego (09.10.2026) |
|---|---|
| `dust -o b -d 0 d` | `4026368B` — bloki na dysku |
| `du -s -B1 d` | `4026368` — zgodne z `dust` |
| `dust -s -o b -d 0 d` | `4017384B` — długość plików i katalogów |
| `du -s -b d` (uutils) | `4001000` — sama długość plików |

Plik rzadki (sparse), np. obraz maszyny, ma duży rozmiar pozorny i mały na dysku. Do pytania „co
zajmuje miejsce” używaj domyślnych bloków; do „ile danych przeniosę” — `-s`.

## 8. Wykluczanie ścieżek (`-X`)

Zmierzone na `dust` 1.2.6: przy skanie `dust d` opcja `-X d/c` nie wyklucza niczego, a `-X c`
wyklucza `d/c`, bo ścieżka względna jest dołączana do skanowanego katalogu. Ścieżka bezwzględna
(`-X /pełna/ścieżka/d/c`) działa zawsze. Zasada: przy `-X` podawaj ścieżki bezwzględne.

```bash
dust -c -b -P -n 15 -X /danaco-nexus/danaco-cache/konta /danaco-nexus/danaco-cache
```

Kilka wykluczeń: powtórz `-X`. Wykluczenia po wzorcu nazwy: `-v '\.log$'`.

## 9. Duże drzewa: zakres i obciążenie

Pomiar 09.10.2026: `dust -d 1 -n 5 -x /danaco-nexus/danaco-programs` trwał 40 s czasu rzeczywistego i
17 minut czasu systemowego (wszystkie 32 rdzenie). Na drzewach z milionami plików:

1. Zacznij od `df -h` i wskaż system plików, który się zapełnia.
2. Skanuj od góry z `-d 1 -x`, potem schodź do największego podkatalogu.
3. Ogranicz wątki `-T 4` i priorytet: `nice -n 19 ionice -c3 dust ...`.
4. W sesji agenta dodaj `timeout 300`.
5. Pomijaj znane duże drzewa `-X` (obrazy kontenerów, kopie, pamięci podręczne modeli).
6. Nie skanuj `/` bez `-x` — `dust` wejdzie w `/proc`, `/sys` i zamontowane dyski.

Szczegóły i porównanie z `du`: `references/duze-drzewa-i-du.md`.

## 10. Uprawnienia

| Sytuacja | Bez roota | Z `sudo` |
|---|---|---|
| własne katalogi, projekty, `/danaco-nexus/danaco-cache` | pełny wynik | bez różnicy |
| `/var/log` | częściowy: pomija `chrony`, `mysql`, `private` i inne zamknięte | pełny |
| katalogi domowe innych kont, `/root` | pominięte | pełny |
| `/var/lib/docker` | pominięty | pełny |

Z `sudo` uruchamiaj tylko odczyt: `sudo dust -c -b -P -x -d 1 /var/lib/docker`. `dust` niczego nie
kasuje ani nie zmienia.

## 11. danaco-server

Na danaco-server nie ma `dust` (sprawdzone 09.10.2026: `command -v dust` pusty). Odpowiednik:

```bash
ssh -o BatchMode=yes danaco-server 'du -x -h -d 1 /var 2>/dev/null | sort -h | tail -15'
ssh -o BatchMode=yes danaco-server 'sudo du -x -B1 -d 2 /var/lib 2>/dev/null | sort -nr | head -15'
ssh -o BatchMode=yes danaco-server 'df -h -x tmpfs -x overlay'
```

Programu `dust` nie kopiuj na danaco-server bez polecenia właściciela.

## 12. Skrypt paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/najwieksze-tsv.sh` | `KATALOG [N] [pliki\|katalogi]` | ranking TSV `bajty<TAB>ścieżka` malejąco, jeden system plików, bez błędów dostępu w wyjściu |

Skrypt korzysta z `dust -j -o b -x` i `jq`; ścieżki ze spacjami i polskimi znakami zostają w jednym
polu.

## 13. Przepisy

Przepisy działają w pustym katalogu i same tworzą dane (`head -c` z `/dev/zero`). `SKILL_DIR` wskazuje
katalog paczki.

### Przepis 1: wersja programu

```bash przepis
dust --version
# oczekiwane: Dust 1.2.6
```

### Przepis 2: drzewo bez kolorów i pasków

```bash przepis
mkdir -p d/a/b d/c
head -c 3000000 /dev/zero > d/a/b/duzy.bin
head -c 1000000 /dev/zero > d/c/sredni.bin
dust -c -b -P d
# oczekiwane: duzy.bin
# oczekiwane: sredni.bin
```

### Przepis 3: największe pliki (`-F`)

```bash przepis
mkdir -p d/a d/b
head -c 3000000 /dev/zero > d/a/duzy.bin
head -c 1000000 /dev/zero > d/b/sredni.bin
head -c 1000 /dev/zero > d/maly.txt
dust -c -b -P -F -n 2 d | grep -c 'bin' | sed 's/^/plikow-bin: /'
# oczekiwane: plikow-bin: 2
```

### Przepis 4: zgodność z `du` w bajtach

```bash przepis
mkdir -p d/a && head -c 2500000 /dev/zero > d/a/plik.bin
a=$(dust -c -b -P -o b -d 0 d | grep -o '^ *[0-9]*' | tr -d ' ')
b=$(du -s -B1 d | cut -f1)
[ "$a" = "$b" ] && echo "zgodne z du: $a"
# oczekiwane: zgodne z du:
```

### Przepis 5: `-X` wymaga ścieżki bezwzględnej

```bash przepis
mkdir -p d/a d/c && head -c 2000000 /dev/zero > d/c/duzy.bin && head -c 1000 /dev/zero > d/a/m.txt
dust -c -b -P d -X d/c | grep -q duzy.bin && echo "względna d/c: nie wykluczono"
dust -c -b -P d -X "$PWD/d/c" | grep -q duzy.bin || echo "bezwzględna: wykluczono"
# oczekiwane: względna d/c: nie wykluczono
# oczekiwane: bezwzględna: wykluczono
```

### Przepis 6: JSON i największy podkatalog

```bash przepis
mkdir -p d/a d/c && head -c 3000000 /dev/zero > d/a/x.bin && head -c 1000000 /dev/zero > d/c/y.bin
dust -j -o b -d 1 d | jq -r '.children | max_by(.size | rtrimstr("B") | tonumber) | .name'
# oczekiwane: d/a
```

### Przepis 7: filtr wyrażeniem regularnym

```bash przepis
mkdir d && head -c 200000 /dev/zero > d/zdjecie.png && head -c 300000 /dev/zero > d/dane.csv
dust -c -b -P -e '\.png$' d
# oczekiwane: zdjecie.png
```

### Przepis 8: próg minimalnego rozmiaru

```bash przepis
mkdir d && head -c 3000000 /dev/zero > d/duzy.bin && head -c 1000 /dev/zero > d/maly.txt
dust -c -b -P -z 1M d | grep -q maly.txt || echo "maly.txt pominięty"
# oczekiwane: maly.txt pominięty
```

### Przepis 9: liczba plików zamiast bajtów

```bash przepis
mkdir -p d/x && for i in 1 2 3; do echo "$i" > "d/x/p$i.txt"; done && echo 4 > d/q.txt
dust -c -b -P -f -d 0 d
# oczekiwane: 4
```

### Przepis 10: kolejność od największych

```bash przepis
mkdir -p d/a && head -c 1000000 /dev/zero > d/a/x.bin
dust -c -b -P -r d | head -1
# oczekiwane: ┬ d
```

### Przepis 11: ranking skryptem paczki

```bash przepis
mkdir -p "d/z spacją" d/b
head -c 2000000 /dev/zero > "d/z spacją/duży plik.bin"
head -c 500000 /dev/zero > d/b/maly.bin
bash "$SKILL_DIR/scripts/najwieksze-tsv.sh" d 2 pliki
# oczekiwane: z spacją/duży plik.bin
```

### Przepis 12: nieistniejąca ścieżka daje kod 1

```bash przepis
dust -c -P nieistnieje > /dev/null 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 13: katalogi zamknięte dla konta

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) — bez niego katalogi Dockera i innych kont są pomijane
sudo dust -c -b -P -x -d 1 -n 15 /var/lib/docker
```

### Przepis 14: odpowiednik na danaco-server

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server, gdzie nie ma dust (używamy du)
ssh -o BatchMode=yes danaco-server 'du -x -h -d 1 /var 2>/dev/null | sort -h | tail -10'
```

## 14. Wzorce użycia

| Chcę | Zapis |
|---|---|
| największe katalogi pierwszego poziomu | `dust -c -b -P -r -d 1 KATALOG` |
| 20 największych pozycji w głąb | `dust -c -b -P -r -n 20 KATALOG` |
| 10 największych plików | `dust -c -b -P -r -F -n 10 KATALOG` |
| tylko ten system plików | `dust -c -b -P -x -d 1 /danaco-nexus` |
| bez katalogu | `dust -c -b -P -X /bezwzględna/ścieżka KATALOG` |
| pliki zmienione w ostatnich 2 dniach | `dust -c -b -P -F -M -2 KATALOG` |
| stare pliki (ponad 30 dni) | `dust -c -b -P -F -M +30 KATALOG` |
| tylko dzienniki | `dust -c -b -P -e '\.log(\.[0-9]+)?(\.gz)?$' /var/log` |
| JSON w bajtach | `dust -j -o b -d 2 KATALOG` |
| TSV do raportu | `bash $SKILL_DIR/scripts/najwieksze-tsv.sh KATALOG 20 pliki` |
| łagodnie dla dysku | `nice -n 19 ionice -c3 timeout 300 dust -T 4 -c -b -P -x -d 1 KATALOG` |

## 15. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| w wyniku kody `ESC[` | kolory dla terminala | `-c` |
| śmieci postępu w logu | pasek postępu na stderr | `-P` |
| `-X` nic nie wyklucza | ścieżka względna wobec skanu | ścieżka bezwzględna |
| suma mniejsza niż `df` | katalogi bez dostępu, pliki usunięte a otwarte | `--print-errors`, `sudo`, `lsof +L1` |
| suma większa niż dane do przeniesienia | bloki zamiast długości | `-s` |
| skan trwa minutami, serwer zwalnia | wszystkie rdzenie i dysk | `-T`, `nice`, `ionice`, `-d`, `-x`, `timeout` |
| wynik wchodzi w inne dyski | brak `-x` | `-x` |
| brak pozycji, której się spodziewasz | `-n` za małe albo `-d` za płytkie | zwiększ `-n` lub usuń `-d` |
| JSON ma rozmiary „3.8Mi” | brak `-o b` | `-j -o b` |
| ukryte katalogi (`.cache`) pominięte | użyto `-i` | bez `-i` |

## 16. Weryfikacja wyniku

1. Wynik bez kodów kolorów (`-c`) i paska postępu (`-P`).
2. Zakres skanu jasny: katalog, `-x`, wykluczenia `-X` bezwzględne.
3. Brak komunikatu o brakujących uprawnieniach albo jego uwzględnienie w raporcie.
4. Suma korzenia porównana z `du -s -B1` albo `df` dla systemu plików.
5. Dla rankingów: jednostki jawne (`-o b` albo `Ki/Mi/Gi`).
6. Czas skanu dużego drzewa zapisany w raporcie.

## 17. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Co zajmuje miejsce na serwerze?” | `df -h`, potem `dust -x -d 1` na pełnym systemie plików |
| „Dlaczego /danaco-nexus rośnie?” | `dust -x -r -d 2 -n 30 /danaco-nexus`, porównanie z poprzednim JSON |
| „Największe pliki w projekcie” | `najwieksze-tsv.sh KATALOG 20 pliki` |
| „Ile zajmują dzienniki?” | `sudo dust -c -b -P -r -d 1 /var/log` |
| „Gdzie posprzątać?” | ranking + `-M +30` dla starych plików; kasowanie tylko przez `rm` (kosz) po decyzji |
| „To samo na danaco-server” | `ssh danaco-server 'du -x -h -d 1 …'` |

## 18. Kolejność działań

1. `df -h` — który system plików się zapełnia i ile zostało.
2. `dust -c -b -P -x -r -d 1` na punkcie montowania.
3. Zejdź do największego podkatalogu (`-d 1` albo `-n 20`).
4. Ranking plików `-F` w podejrzanym miejscu; dla starych danych `-M +30`.
5. Sprawdź, co to za pliki (dziennik, pamięć podręczna, kopia, obraz).
6. Zaproponuj sprzątanie właścicielowi; sam nie kasuj danych poza zleceniem.
7. Zapisz raport z rozmiarami w bajtach i datą pomiaru.

## 19. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| zajętość na dysku | liczba bloków przydzielonych plikom (domyślnie w `dust` i `du`) |
| rozmiar pozorny | długość pliku w bajtach (`-s`) |
| plik rzadki | plik z dziurami, ma mniej bloków niż wynika z długości |
| korzeń skanu | katalog podany jako argument; od niego liczony jest procent |
| system plików | jeden zamontowany wolumin; `-x` zostaje w nim |
| i-węzeł | wpis pliku w systemie plików; `-f` liczy pliki |

## 20. Pomiar na danaco-nexus

Pomiar 09.10.2026, konto admin bez `sudo`:
`nice -n 19 ionice -c3 timeout 240 dust -T 8 -c -b -P -x -r -d 1 /danaco-nexus` trwał 39 s
(czas systemowy 2 min 43 s przy 8 wątkach, wobec 17 min przy domyślnych 32 wątkach na mniejszym
drzewie).

| Katalog | Zajętość |
|---|---|
| `/danaco-nexus` (widoczne bez roota) | 980 GiB |
| `danaco-programs` | 694 GiB |
| `danaco-cache` | 157 GiB |
| `danaco-projects` | 120 GiB |
| `danaco-trash` | 6,0 GiB |
| `danaco-services` | 2,0 GiB |
| `danaco-user` | 1,3 GiB |

`df -h /danaco-nexus` pokazał w tym samym czasie 1,3 TB zajętych na `/dev/md5` (1,7 TB, 77%). Różnicę
tworzą katalogi bez dostępu dla konta (komunikat „Did not have permissions”) — pełny obraz daje
dopiero `sudo dust`. Zawsze zestawiaj sumę `dust` z `df` i opisuj rozbieżność.

## 21. Pytania i odpowiedzi

**Czy `dust` coś kasuje albo zmienia?** Nie. Tylko czyta metadane plików.

**Dlaczego suma `dust` różni się od `df`?** `df` liczy cały system plików, także katalogi bez dostępu,
pliki usunięte, ale nadal otwarte przez procesy, i rezerwę systemu plików.

**Dlaczego `-n 10` pokazuje 11 wierszy?** Wiersz korzenia jest dodatkowy; usuwa go `--skip-total`.

**Czy JSON z `-j` trafia do pliku?** Nie — w 1.2.6 na standardowe wyjście; przekieruj go sam.

**Jak porównać stan z wczoraj?** Zapisz `dust -j -o b -d 2 KATALOG > $TMPDIR/stan-DATA.json` i porównaj
dwa pliki `jq` po polu `name`.

**Czy można liczyć tylko wybrane rozszerzenia?** Tak, `-e '\.mp4$'`; katalogi zawierające takie pliki
zostają w drzewie jako rodzice.

## 22. Raport z użycia

Raport zawiera: serwer, skanowany katalog, opcje (`-x`, `-X`, `-d`, `-s`), datę i czas skanu, sumę
korzenia, ranking największych pozycji w bajtach, pominięte katalogi (brak uprawnień), porównanie z
`df` i propozycje sprzątania z oszacowaniem odzyskanego miejsca.

## 23. Czego nie robić

- Nie skanuj `/` ani `/danaco-nexus` w całości bez `-x`, `-d` i ograniczenia wątków.
- Nie używaj `-X` ze ścieżką względną.
- Nie kasuj na podstawie samego rankingu — najpierw ustal, czym są pliki.
- Nie kasuj inaczej niż przez `rm` (kosz) i tylko na polecenie.
- Nie parsuj tekstowego drzewa z paskami; do skryptów `-j -o b` albo skrypt paczki.
- Nie zapisuj JSON ani raportów w katalogu domowym; użyj `$TMPDIR` albo katalogu projektu.

## 24. Licencja programu

- `dust` (bootandy/dust): Apache-2.0, tekst w `/danaco-nexus/danaco-programs/devops/dust/program/LICENSE`.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 25. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/opcje-i-filtry.md](references/opcje-i-filtry.md) | gdy potrzebujesz pełnej listy opcji, filtrów czasu i wzorców albo formatu JSON |
| [references/duze-drzewa-i-du.md](references/duze-drzewa-i-du.md) | gdy skanujesz duże drzewo, porównujesz wynik z `du` i `df` albo pracujesz na danaco-server |
| [scripts/najwieksze-tsv.sh](scripts/najwieksze-tsv.sh) | gdy potrzebujesz rankingu plików lub katalogów jako TSV do raportu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dust` · danaco-id-1217 · plik `SKILL.md`
