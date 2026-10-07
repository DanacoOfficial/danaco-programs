---
skill: stat
danaco-id: danaco-id-0342
program: stat
plik: references/dowiazania-i-uprawnienia.md
temat: "stat dla dowiązań i uprawnień: dowiązania symboliczne i twarde, opcja -L, prawa i właściciel, diagnoza Permission denied"
---

# Dowiązania i uprawnienia w stat

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy badasz dowiązania symboliczne lub twarde, sprawdzasz, kto jest właścicielem pliku
i jakie ma prawa, albo diagnozujesz `Permission denied` u innego konta.

## Spis treści

1. Dowiązanie symboliczne
2. Opcja -L
3. Dowiązania twarde
4. Prawa i właściciel
5. Diagnoza Permission denied
6. Typ pliku
7. Typowe błędy

## 1. Dowiązanie symboliczne

Dla dowiązania symbolicznego `stat` domyślnie pokazuje samo dowiązanie, a nie plik, na który wskazuje.
Typ (`%F`) to `symbolic link`, rozmiar to długość ścieżki celu:

```
ln -s plik.txt link
stat -c '%F %s' link
```

Cel dowiązania odczytasz `readlink link` (jedno przejście) albo `readlink -f link` (cały łańcuch).

## 2. Opcja -L

`stat -L link` pokazuje metadane celu dowiązania: typ `regular file`, rozmiar pliku, jego prawa i czasy.
Użyj `-L`, gdy interesuje cię plik, a nie dowiązanie. Dla dowiązania wiszącego (cel nie istnieje) `-L`
zgłosi błąd, a bez `-L` zobaczysz samo dowiązanie.

## 3. Dowiązania twarde

`%h` zwraca liczbę dowiązań twardych. Plik z jednym dowiązaniem ma `1`; po `ln plik drugi` oba mają `2` i
ten sam numer i-węzła (`%i`):

```
ln plik.txt drugi.txt
stat -c '%h %i %n' plik.txt drugi.txt
```

Skasowanie jednej nazwy nie usuwa danych, dopóki istnieje druga. Dowiązania twarde liczone są w `du` raz.

## 4. Prawa i właściciel

| Potrzeba | Zapis |
|---|---|
| prawa ósemkowo | `stat -c %a plik` |
| prawa tekstowo | `stat -c %A plik` |
| właściciel i grupa | `stat -c %U:%G plik` |
| wiersz pełny | `stat -c '%a %U:%G %s %y %n' plik` |

Zmierzone: `stat -c "%a %U:%G %s" a/sub/l.txt` dało `664 admin:admin 3893`. Prawa `664` wynikają z `umask`
konta (`0002`): nowe pliki mają `664`, katalogi `775`. Prawa zmienia `chmod`, a `stat` je tylko pokazuje. `stat`
nie pokazuje list ACL; służy do tego `getfacl -p plik`.

## 5. Diagnoza Permission denied

1. `stat -c '%A %U:%G %n' plik`: czy konto ma prawo odczytu lub zapisu jako właściciel, grupa lub inni.
2. Sprawdź każdy katalog na ścieżce: brak prawa przejścia (`x`) w którymkolwiek daje `Permission denied`
   dla pliku, mimo dobrych praw pliku. Pomaga `namei -l ścieżka`.
3. W katalogach współdzielonych sprawdź grupę i bit setgid; plik przeniesiony `mv` z innego miejsca
   zachowuje starą grupę i prawa.
4. Gdy prawa wyglądają dobrze, sprawdź ACL: `getfacl -p plik`.

## 6. Typ pliku

`stat -c %F` zwraca typ słowami: `regular file`, `directory`, `symbolic link`, także pliki specjalne.
W skrypcie rozpoznasz typ bez parsowania wyjścia `ls`.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| rozmiar dowiązania wygląda na mały | `stat` pokazuje samo dowiązanie | `stat -L` |
| `stat -L` zgłasza błąd | dowiązanie wiszące | popraw cel albo usuń dowiązanie |
| prawa pliku dobre, a brak dostępu | brak `x` na katalogu nadrzędnym | `namei -l` |
| plik po `mv` ma złą grupę | `mv` zachowuje grupę | `chgrp`, sprawdź katalog docelowy |
| `%h` większe od 1 | dowiązania twarde | to ten sam i-węzeł; sprawdź `%i` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `stat` · danaco-id-0342 · plik `references/dowiazania-i-uprawnienia.md`
