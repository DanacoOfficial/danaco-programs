---
skill: rm
danaco-id: danaco-id-0336
program: rm
plik: references/skrypty-sudo-i-opcje.md
temat: "rm w skryptach i potokach: nazwy zaczynające się od myślnika, sudo rm, opcje -f -r -i, find, git clean, weryfikacja usunięcia"
---

# `rm` w skryptach, z `sudo` i z opcjami

## Kiedy czytać ten plik

Czytaj go, gdy `rm` usuwa listę plików z potoku lub zmiennej, gdy nazwy zaczynają się od myślnika, gdy ktoś chce
użyć `sudo rm` albo `find -delete`, gdy opcje pytające (`-i`) nie działają jak w GNU `rm` oraz gdy trzeba
potwierdzić, że usunięcie się powiodło.

## Opcje

| Opcja | Zachowanie nakładki |
|---|---|
| `-f`, `--force` | wycisza błąd o nieistniejącym pliku (kod 0 zamiast 1), jak w GNU `rm` |
| `-r`, `-rf` | przekazywane bez zmian; katalog jest przenoszony jako całość, jedną operacją |
| `-v` | tryb szczegółowy |
| `-i`, `-I`, `--interactive` | przyjmowane, ale ignorowane poza katalogami wyjątków |
| `--` | koniec opcji (obsługiwane od poprawki z 01.10.2026) |

Nie polegaj na pytaniu o potwierdzenie. W skryptach sprawdzaj listę plików przed `rm` (`ls`, `find ... -print`),
a kosz traktuj jako zabezpieczenie.

## Kody wyjścia

| Sytuacja | Kod |
|---|---|
| usunięcie powiodło się | 0 |
| nieistniejący plik bez `-f` | 1 i komunikat „Nie ma takiego pliku ani katalogu” |
| nieistniejący plik z `-f` | 0, bez komunikatu |
| punkt montowania | 1 i komunikat „to punkt montowania” |
| brak miejsca w koszu przy kopii z innego dysku | 1 i komunikat o brakującym miejscu |

W skryptach automatyzacji sprawdzaj kod wyjścia.

## Nazwy zaczynające się od myślnika

```bash
echo a > ./-dziwna.txt
rm -- -dziwna.txt
rm ./-dziwna.txt
```

Przed poprawką z 01.10.2026 `rm -- -dziwna.txt` kończyło się komunikatem „brak argumentów” (kod 1): skrypt
traktował każdy argument z myślnikiem jako opcję. Obecnie `--` jest rozpoznawane jako koniec opcji. Listy plików
ze zmiennych zawsze przekazuj z `--`. Ten sam skrypt działa na pozostałych serwerach Danaco, ale poprawkę tam
przenosi właściciel.

## Listy plików

```bash
find KATALOG -name '*.tmp' -print0 | xargs -0 rm --
```

Separator `--` chroni przed nazwami z myślnikiem, a `-print0` i `xargs -0` przed spacjami. Nie używaj
`find -delete`: kasuje trwale, z pominięciem kosza.

## `sudo rm` nie jest nakładką

`sudo` używa bezpiecznej ścieżki bez `/danaco-nexus/danaco-programs/bin`, więc `sudo rm` uruchamia systemowe `/usr/bin/rm`:
kasuje od razu i nieodwracalnie. Do usuwania plików roota z koszem służy:

```bash
sudo /danaco-nexus/danaco-programs/bin/rm plik
```

Sprawdzone: plik roota trafił do kosza, właściciel root został zachowany. Agent bez wyraźnego polecenia
właściciela nie używa `sudo rm`.

## Inne sposoby kasowania omijające kosz

| Sposób | Skutek |
|---|---|
| `/usr/bin/rm`, `sudo rm` | trwałe kasowanie |
| `find ... -delete` | trwałe kasowanie |
| `git clean -fd` | kasuje nieśledzone pliki bez kosza; wcześniej `git clean -nd` (podgląd) |
| `git rm` | usuwa z indeksu i katalogu bez kosza (historia gita jest kopią) |

Nie omijaj nakładki w projektach. Do plików tymczasowych w `$TMPDIR` kosz nie jest potrzebny.

## Weryfikacja usunięcia

1. Kod wyjścia 0.
2. `ls ścieżka` zwraca błąd „no such file”.
3. W koszu: `find /danaco-nexus/danaco-trash<odpowiadająca_ścieżka> -maxdepth 1` pokazuje wpis (poza wyjątkami, gdzie wpisu
   być nie powinno).

Przed masowym usuwaniem sprawdź `du -sh` usuwanego katalogu i `df -h /danaco-nexus`.

## Punkt montowania

`rm` odmawia usunięcia punktu montowania w całości, bo `mv` całego zamontowanego dysku do kosza byłby
katastrofalny. Zawartość zamontowanego katalogu można usuwać zwykłymi poleceniami.

## Nakładka FUSE

Program `danaco-trash-fuse` przechwytuje kasowanie na poziomie systemu plików. Gdy taka nakładka stoi nad
katalogiem projektów, `rm` wykrywa to w `/proc/self/mounts` i przekazuje sterowanie do `/bin/rm`, żeby nie
przenosić dwa razy. W czasie testów nie była aktywna dla `/danaco-nexus/danaco-projects`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rm` · danaco-id-0336 · plik `references/skrypty-sudo-i-opcje.md`
