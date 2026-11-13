---
skill: bat
danaco-id: danaco-id-0637
program: bat
plik: references/options-ranges-and-style.md
temat: "bat 0.26.1: pełny przegląd opcji, składnia zakresów linii, komponenty stylu, dekoracje w potoku, motywy, zmienne BAT_*, plik konfiguracji i cache"
---

# Opcje, zakresy linii i styl w bat

**Kiedy czytać ten plik.** Sięgnij po niego, gdy potrzebujesz opcji spoza podstawowego zestawu, składni zakresu `-r`, doboru komponentów stylu, motywu albo własnej konfiguracji. Fakty z rejestru (bat 0.26.1, zweryfikowano 2026-10-01) i z prób z 29.09.2026.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-n`, `--number` | tylko numery linii (działa także w potoku) |
| `-p`, `--plain` | bez dekoracji; `-pp` dodatkowo bez pagera |
| `-A`, `--show-all` | znaki niedrukowalne; `--nonprintable-notation caret\|unicode` |
| `-r`, `--line-range N:M` | zakres linii; można powtarzać |
| `-H`, `--highlight-line N:M` | podświetlenie tła wskazanych linii |
| `-d`, `--diff` | tylko linie zmienione względem git; kontekst `--diff-context N` |
| `-l`, `--language JĘZYK` | wymusza język (np. dla standardowego wejścia) |
| `--file-name NAZWA` | nazwa w nagłówku i do rozpoznania języka dla standardowego wejścia |
| `-m`, `--map-syntax 'glob:Nazwa'` | przypisuje składnię do wzorca, np. `'*.build:Python'` |
| `--style KOMPONENTY` | zestaw elementów dekoracji |
| `--decorations auto\|never\|always` | czy dekoracje w potoku |
| `--color auto\|never\|always`, `-f` | kolory; `-f` oznacza kolory i dekoracje zawsze |
| `--paging auto\|never\|always`, `--pager POLECENIE` | pager (w potoku wyłączony) |
| `--theme`, `--theme-light`, `--theme-dark`, `--list-themes` | motywy |
| `--tabs N` | szerokość tabulatora przy dekoracjach (domyślnie 4; 0 oznacza brak zamiany) |
| `--wrap auto\|never\|character`, `-S` | zawijanie lub obcinanie długich linii |
| `--terminal-width N` | szerokość przy braku terminala |
| `-s`, `--squeeze-blank`, `--squeeze-limit N` | zwijanie pustych linii |
| `--strip-ansi auto\|never\|always` | usuwanie kodów ANSI z wejścia |
| `--binary no-printing\|as-text` | zachowanie dla plików binarnych |
| `-L`, `--list-languages` | języki i rozszerzenia |
| `--completion SHELL`, `--acknowledgements`, `--diagnostic` | uzupełnianie powłoki, podziękowania dla autorów zależności, diagnostyka |
| `bat cache --build [--source DIR] [--target DIR] [--blank]`, `bat cache --clear` | budowa i czyszczenie cache składni i motywów |

## Składnia zakresu -r

| Zapis | Znaczenie |
|---|---|
| `30:40` | linie od 30 do 40 |
| `:40` | od początku do 40 |
| `40:` | od 40 do końca |
| `40` | tylko linia 40 |
| `-10:` | ostatnie 10 linii |
| `30:+10` | od 30 do 40 |
| `35::5` | linia 35 z pięcioma liniami kontekstu po obu stronach |
| `30:40:2` | zakres 30–40 z kontekstem 2 |

Zakres `N::K` pasuje wprost do zapisu `plik:linia` z komunikatów kompilatorów i linterów. Kilka miejsc naraz: `bat -n -r 10::2 -r 50::2 plik`.

## Komponenty stylu

Opcja `--style` przyjmuje listę: `default`, `full`, `auto`, `plain`, `changes`, `header` (lub `header-filename`, `header-filesize`), `grid`, `rule`, `numbers`, `snip`. Znak `+` dodaje, a `-` odejmuje komponent od bieżącego zestawu.

## Potok a dekoracje

- Gdy wyjście nie jest terminalem, bat działa jak `cat`: bez kolorów, numerów, nagłówków i pagera.
- Same komponenty `--style=numbers,header` w potoku niczego nie zmieniają.
- Pełny wygląd w potoku wymusza `--decorations=always`, kolory `--color=always`.
- Numery w potoku daje samo `-n`; przy numerach tabulatory są rozwijane do spacji, a `--tabs=0` zachowuje oryginalny tabulator.

## Motywy

- W wersji 0.26.1 jest 28 motywów wbudowanych (`--list-themes`), m.in. GitHub, Monokai Extended, Nord, Dracula, gruvbox, Solarized, base16, ansi.
- Motyw `ansi` dopasowuje się do schematu kolorów terminala odbiorcy; jasne motywy (GitHub, OneHalfLight, Solarized light) nadają się do zrzutów na białe tło.
- Stały motyw na sesję: zmienna `BAT_THEME`.

## Konfiguracja i zmienne

- Plik konfiguracji to lista opcji wiersza poleceń, po jednej w linii; `#` zaczyna komentarz.
- Domyślna lokalizacja pliku to `~/.config/bat/config` (nie istnieje); wskazuj własny zmienną `BAT_CONFIG_PATH`.
- Zmienne: `BAT_STYLE`, `BAT_THEME`, `BAT_TABS`, `BAT_PAGER`, `BAT_PAGING`, `BAT_OPTS`, `BAT_CONFIG_PATH`, `BAT_CACHE_PATH`.
- Pierwszeństwo stylu: wiersz poleceń przed `BAT_STYLE`, a ta zmienna przed plikiem konfiguracji.
- Cache składni leży w `/danaco-nexus/danaco-cache/accounts/$USER/xdg/bat` i nie istnieje, dopóki go nie zbudujesz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bat` · danaco-id-0637 · plik `references/options-ranges-and-style.md`
