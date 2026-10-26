---
skill: dust
danaco-id: danaco-id-1217
program: dust
plik: references/opcje-i-filtry.md
temat: "Pełna lista opcji dust 1.2.6: wybór pozycji, filtry nazw i czasu, jednostki, typy plików, JSON i tryby wyjścia"
---

# Opcje i filtry `dust` 1.2.6

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy podstawowe wywołanie z `SKILL.md` nie wystarcza: trzeba odfiltrować pliki po
nazwie lub wieku, zmienić jednostki, policzyć pliki zamiast bajtów, zestawić zajętość według
rozszerzeń albo przetworzyć wynik JSON. Opcje sprawdzone w `dust --help` i na danych testowych
09.10.2026.

## Spis treści

1. Wybór i kształt drzewa
2. Filtry nazw
3. Filtry czasu
4. Jednostki i rozmiary
5. Wyjście: tekst, czytnik ekranu, JSON
6. Wydajność i źródła ścieżek

## 1. Wybór i kształt drzewa

| Opcja | Działanie | Uwagi |
|---|---|---|
| `-n N` | N największych pozycji z całego drzewa | plus wiersz korzenia; bez `-n` liczba wierszy terminala |
| `-d N` | głębokość | `-d 0` tylko suma korzenia |
| `-r` | największe na górze | korzeń w pierwszym wierszu, znaki `└─┬` |
| `-F` | tylko pliki | ranking płaski, pliki z różnych głębokości |
| `-D` | tylko katalogi | dobre do „który katalog rośnie” |
| `-p` | pełne ścieżki | względem argumentu |
| `--collapse KATALOG` | nie rozwijaj wskazanego katalogu | jego suma zostaje, dzieci znikają |
| `--skip-total` | bez wiersza korzenia | |
| `-L` | wchodź w dowiązania symboliczne do katalogów | ryzyko pętli i podwójnego liczenia |
| `-x` | zostań w systemie plików argumentu | zawsze przy skanie punktów montowania |

## 2. Filtry nazw

| Opcja | Działanie |
|---|---|
| `-e REGEX` | tylko ścieżki pasujące (np. `-e '\.png$'`) |
| `-v REGEX` | bez ścieżek pasujących (np. `-v '\.git/'`) |
| `-X ŚCIEŻKA` | wyklucz ścieżkę (powtarzalne) |
| `-I PLIK` | wyklucz ścieżki pasujące do wyrażeń z pliku (jedno w wierszu) |
| `-i` | pomiń pliki i katalogi ukryte |

Wyrażenia są składnią Rust `regex` (bez odwołań wstecznych). Przy `-e` katalogi nadrzędne pasujących
plików zostają w drzewie, a ich rozmiar to suma tylko pasujących plików (zmierzone: katalog bez
pasujących plików pokazuje `4.0Ki`, czyli sam blok katalogu).

`-X` ze ścieżką względną jest dołączane do skanowanego katalogu: przy `dust d -X c` wykluczone jest
`d/c`, a `-X d/c` nie wyklucza niczego. Ścieżki bezwzględne działają zawsze.

## 3. Filtry czasu

| Opcja | Działanie |
|---|---|
| `-M +N` | pliki modyfikowane ponad N dni temu |
| `-M -N` | pliki modyfikowane w ciągu ostatnich N dni |
| `-M N` | pliki modyfikowane dokładnie N dni temu (zaokrąglenie w dół) |
| `-A ...` | to samo dla czasu dostępu (atime; często wyłączony przez `relatime`) |
| `-y ...` | to samo dla czasu zmiany i-węzła (ctime) |
| `-m a\|c\|m` | rozmiar katalogu = najnowszy czas dostępu, zmiany albo modyfikacji dzieci |

Przykład: co przybyło w ostatnich dwóch dniach — `dust -c -b -P -r -F -M -2 -n 20 KATALOG`. Przy `-M`
katalogi bez pasujących plików pokazują `0B`.

`-m m` wypisuje zamiast rozmiaru datę ISO (`2026-10-09T18:25:10`) najnowszej modyfikacji w gałęzi — przydatne
do znalezienia porzuconych katalogów.

## 4. Jednostki i rozmiary

| Opcja | Działanie |
|---|---|
| (domyślnie) | bloki na dysku, jednostki binarne `Ki`, `Mi`, `Gi` |
| `-s` | rozmiar pozorny (długość plików) |
| `-o b` | bajty (`4026368B`) |
| `-o k`, `-o m`, `-o g`, `-o t` | stałe KiB, MiB, GiB, TiB (całe drzewo w jednej jednostce) |
| `-o kb`, `-o mb`, `-o gb`, `-o tb` | stałe kB, MB, GB, TB (potęgi 1000) |
| `-o si` | dobór jednostki, potęgi 1000 |
| `-z ROZMIAR` | pomiń pozycje mniejsze (np. `-z 100M`, `-z 2M`) |
| `-f` | liczba plików zamiast rozmiaru |
| `-t` | zestawienie według rozszerzenia (`.bin`, `.txt`, `(no extension)`, `(total)`) |

Uwaga: `-o g` zaokrągla małe pozycje do `0Gi`. Do rankingów bezpieczniejsze jest `-o b`.

## 5. Wyjście

| Opcja | Działanie |
|---|---|
| `-c` | bez kolorów (obowiązkowo w sesji agenta i w plikach) |
| `-C` | wymuś kolory |
| `-b` | bez pasków procentowych i procentów |
| `-B` | paski po prawej stronie |
| `-w N` | szerokość wyjścia |
| `-P` | bez wskaźnika postępu |
| `-R` | tryb czytnika ekranu: `ścieżka głębokość rozmiar procent`, bez pasków |
| `-j` | JSON drzewa na standardowe wyjście |
| `--print-errors` | wypisz ścieżki z błędami (brak uprawnień) |

Format JSON (`dust -j -o b -d 1 d`):

```json
{"size":"4026368B","name":"d","children":[{"size":"3010560B","name":"d/a","children":[]}]}
```

- `size` to tekst z jednostką; z `-o b` zamiana na liczbę: `.size | rtrimstr("B") | tonumber`.
- `name` to ścieżka względem argumentu (albo bezwzględna, gdy argument był bezwzględny).
- Wynik zaczyna się spacją — `jq` to akceptuje.
- `-j` łączy się z `-F`, `-D`, `-n`, `-d`, `-X`, `-x`, filtrami czasu.

Spłaszczenie do TSV:

```bash
dust -j -o b -F -n 20 KATALOG | jq -r '.. | objects | select(.children == []) | [(.size|rtrimstr("B")|tonumber), .name] | @tsv' | sort -nr
```

To robi skrypt paczki `scripts/najwieksze-tsv.sh` (także dla katalogów).

## 6. Wydajność i źródła ścieżek

| Opcja | Działanie |
|---|---|
| `-T N` | liczba wątków (domyślnie wszystkie rdzenie) |
| `--files-from PLIK` | lista ścieżek z pliku (jedna w wierszu, `-` = stdin) |
| `--files0-from PLIK` | to samo, rozdzielane bajtem zerowym (bezpieczne dla nazw) |
| `--config PLIK` | plik konfiguracji z ustawieniami domyślnymi |
| `-S` | przestarzała, ignorowana |

`--files0-from` łączy się z `find -print0`, np. ranking tylko plików `.log` starszych niż 7 dni:
`find /var/log -name '*.log' -mtime +7 -print0 | dust -c -b -P --files0-from -`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dust` · danaco-id-1217 · plik `references/opcje-i-filtry.md`
