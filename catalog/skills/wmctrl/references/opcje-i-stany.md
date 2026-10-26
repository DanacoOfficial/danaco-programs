---
skill: wmctrl
danaco-id: danaco-id-0366
program: wmctrl
plik: references/opcje-i-stany.md
temat: "Wszystkie działania i opcje wmctrl 1.07, stany okna dla -b, format list okien i pulpitów"
---

# wmctrl: działania, opcje i stany okna

Kiedy czytać ten plik: gdy potrzebujesz działania spoza przepisów `SKILL.md` (minimalizacja, zmiana
pulpitu, liczba pulpitów, tryb pokazania pulpitu, ikona), pełnej listy stanów dla `-b` albo
dokładnego formatu wyjścia `-l` i `-d` do parsowania w skrypcie.

## Działania

| Działanie | Składnia | Uwagi z serwera |
|---|---|---|
| informacja o menedżerze | `-m` | `Name: Openbox`; kod 1 bez menedżera |
| lista okien | `-l` (+ `-G` geometria, `-p` PID, `-x` klasa, `-S` kolejność stosu) | pada, gdy żadne okno nie ma `WM_CLIENT_MACHINE` |
| lista pulpitów | `-d` | bieżący oznaczony `*`; openbox: 4 pulpity „pulpit 1…4” |
| bieżący pulpit | `-j` | numer od zera |
| przełącz pulpit | `-s N` | |
| aktywuj okno | `-a OKNO` | przełącza na jego pulpit i podnosi |
| zamknij okno | `-c OKNO` | prośba `WM_DELETE_WINDOW`, jak przycisk X |
| przenieś na bieżący pulpit i aktywuj | `-R OKNO` | |
| zminimalizuj | `-Y OKNO` | okno wprost, bez `-r` |
| przenieś na pulpit | `-r OKNO -t N` | |
| pozycja i rozmiar | `-r OKNO -e G,X,Y,W,H` | `-1` = bez zmiany; `-y` to samo i ponowna aktywacja |
| stan okna | `-r OKNO -b add|remove|toggle,STAN[,STAN2]` | dwa stany naraz, np. maksymalizacja w obu osiach |
| tytuł | `-r OKNO -N TEKST`, `-I TEKST`, `-T TEKST` | długi tytuł, tytuł ikony, oba |
| informacje o oknie | `-r OKNO -L` | pada jak `-l` przy oknach bez `WM_CLIENT_MACHINE` |
| ikona | `-r OKNO -M PLIK.xpm` | |
| tryb pokazania pulpitu | `-k on|off|toggle` | openbox obsługuje |
| widok, liczba, rozmiar pulpitów | `-o X,Y`, `-n N`, `-g W,H` | menedżer może zignorować |

## Wskazanie okna

| Zapis | Znaczenie |
|---|---|
| `TEKST` | fragment tytułu, bez wielkości liter, pierwsze trafienie |
| `-F TEKST` | pełny tytuł, z wielkością liter |
| `-i 0x0060001a` albo `-i 6291482` | identyfikator okna (szesnastkowo albo dziesiętnie) |
| `-x KLASA` | fragment `WM_CLASS` (okna Tk: `tk`, `Tk`); zalecane razem z `-F` |
| `:ACTIVE:` | okno aktywne |
| `:SELECT:` | wybór kliknięciem — bez człowieka przy ekranie nieprzydatne |

Identyfikator okna daje `xdotool search --name …` (dziesiętnie) albo `scripts/lista-okien.sh`
(szesnastkowo).

## Stany dla `-b`

`modal`, `sticky`, `maximized_vert`, `maximized_horz`, `shaded`, `skip_taskbar`, `skip_pager`,
`hidden`, `fullscreen`, `above`, `below`. Stan po zmianie odczytasz:
`xprop -id ID _NET_WM_STATE` (np. `_NET_WM_STATE_MAXIMIZED_VERT, _NET_WM_STATE_MAXIMIZED_HORZ`).
Zrzut aplikacji na pełnym ekranie: `-b add,fullscreen`, potem `import -window root`.

## Format list

```
okna:    <ID> <pulpit> [<PID>] [<x> <y> <szer> <wys>] [<klasa>] <host> <tytuł>
pulpity: <nr> [-*] DG: <rozmiar> VP: <widok> WA: <obszar roboczy> <nazwa>
```

Pulpit `-1` oznacza okno przyklejone (`sticky`) widoczne na wszystkich pulpitach. Host `N/A` mają
okna bez `WM_CLIENT_MACHINE`. Tytuł jest ostatnią kolumną i może zawierać spacje — w `awk` składaj
go od kolumny wynikającej z użytych opcji, nie bierz `$NF`, jeśli tytuł ma kilka słów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wmctrl` · danaco-id-0366 · plik `references/opcje-i-stany.md`
