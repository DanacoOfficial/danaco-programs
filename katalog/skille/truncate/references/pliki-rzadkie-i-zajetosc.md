---
skill: truncate
danaco-id: danaco-id-0354
program: truncate
plik: references/pliki-rzadkie-i-zajetosc.md
temat: "Pliki rzadkie tworzone przez truncate -s: rozmiar logiczny i zajętość na dysku, du i ls, kopiowanie bez utraty rzadkości, dowiązania twarde, różnica między df a du"
---

# Pliki rzadkie i zajętość dysku

**Kiedy czytać ten plik.** Sięgnij po niego, gdy tworzysz plik testowy o zadanym rozmiarze, gdy `ls -l` i `du` pokazują różne liczby, gdy kopia pliku zajmuje więcej lub mniej miejsca niż oryginał albo gdy `df` nie zgadza się z sumą `du`. Pomiary wykonano 01.10.2026 na danaco-nexus (system plików ext4 na `/danaco`).

## Plik rzadki: `truncate -s 1G`

Polecenie `truncate -s 1G rzadki.bin` ustawia rozmiar pliku na 1 GB, ale nie zapisuje żadnych danych. System plików zapamiętuje tylko, że plik ma „dziury”. Dlatego:

| Narzędzie | Co pokazuje | Wynik dla `rzadki.bin` |
|---|---|---|
| `ls -l` | rozmiar logiczny | 1,0 GB |
| `du` | bloki faktycznie zajęte na dysku | 0 |
| `du --apparent-size` | rozmiar logiczny | 1,0 GB |
| `stat -c %s` | rozmiar logiczny w bajtach | 1073741824 |

Plik rzadki nie zajmuje miejsca, dopóki go nie zapiszesz. Odczyt z dziury zwraca zera.

### Do czego się nadaje

- plik testowy o zadanym rozmiarze, bez zużycia miejsca na dysku;
- sprawdzenie, jak program zachowuje się przy dużym pliku;
- przygotowanie obrazu o zadanym rozmiarze, który zostanie wypełniony później.

### Do czego się nie nadaje

- test przepustowości dysku: zapis do dziur zajmuje miejsce dopiero przy zapisie;
- test zajętości: `du` pokaże 0.

## Kopiowanie plików rzadkich

- `cp` zachowuje rzadkość: kopia `rzadki.bin` ma `du` równe 0.
- `cp --sparse=never` zapisuje pełny rozmiar: kopia 1 GB zajmie 1 GB.
- Obrazy maszyn wirtualnych i bazy bywają rzadkie. Kopiuj je `cp` albo `rsync -S`, nie przez potok, który rzadkość gubi.
- Po skopiowaniu porównaj `du` oryginału i kopii; duża różnica oznacza utraconą rzadkość.

## `du`, `ls` i `df`: dlaczego liczby się różnią

### Pomiar rozmiaru

```
du -sh katalog
du -sh --apparent-size katalog
du -h --max-depth=1 katalog | sort -rh | head
df -h --output=avail,pcent,target ŚCIEŻKA
```

- Pierwsze polecenie liczy bloki na dysku, drugie rozmiar logiczny.
- Trzecie pokazuje, co jest największe.
- Czwarte pokazuje wolne miejsce na systemie plików, na którym leży ścieżka.

### Dowiązania twarde

- Plik 300 MB z drugim dowiązaniem twardym: `du -sh` pokazuje 301M, bo liczy plik raz.
- `du -sh --count-links` pokazuje 601M.
- `stat -c %h` podaje liczbę dowiązań.

### `df` większe niż suma `du`

Przyczyny:

- skasowane, ale nadal otwarte pliki (miejsce zwolni się po zamknięciu pliku przez proces);
- katalog, do którego nie masz prawa odczytu; `du` pomija go z błędem na stderr.

## Systemy plików na serwerze

| Ścieżka | System | Uwagi |
|---|---|---|
| `/danaco` | ext4, 1,7 TB | tu leży `$TMPDIR` (`/danaco-nexus/danaco-cache/konta/<konto>/tmp`) |
| `/` | 30 GB | tylko dla systemu |
| `/tmp` | tmpfs w pamięci | plik rzadki w `/tmp` zajmuje pamięć dopiero po zapisie |

Czy dwie ścieżki leżą na jednym systemie plików, sprawdzisz: `findmnt -T ŚCIEŻKA -no TARGET`.

Pomiar czasu przenoszenia dużego pliku między systemami plików leży w `SKILL.md`, w rozdziale 5.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kopia zajmuje 1 GB, oryginał 0 | utracona rzadkość | `cp` bez `--sparse=never`, `rsync -S` |
| `du` pokazuje 0 dla dużego pliku | plik rzadki | `du --apparent-size` albo `ls -l` |
| `du` mniejsze niż `df` | otwarte skasowane pliki, katalogi bez prawa odczytu | `lsof +L1`, `du` z odpowiednimi prawami |
| `ls` i `du` pokazują inne rozmiary | rozmiar logiczny a bloki na dysku | to oczekiwane dla plików rzadkich |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `truncate` · danaco-id-0354 · plik `references/pliki-rzadkie-i-zajetosc.md`
