---
skill: lilypond
danaco-id: danaco-id-0507
program: lilypond
plik: references/opcje-i-polecenia.md
temat: "Opcje wiersza poleceń lilypond, opcje -d, narzędzia towarzyszące, kody wyjścia i pliki wynikowe"
---

# Opcje, narzędzia towarzyszące i kody wyjścia

## Kiedy czytać ten plik

Czytaj go, gdy `SKILL.md` nie wystarcza do doboru opcji: trzeba zmienić format lub rozdzielczość wyniku, ukryć ścieżki serwera
w PDF, składać wiele plików naraz, ustawić poziom logu w CI albo ocenić, czy wynik składu jest poprawny po kodzie wyjścia.
Zawiera tabele opcji sprawdzonych 29 września 2026 na LilyPond 2.24.4.

## Spis treści

1. Wiersz poleceń
2. Opcje -d
3. Narzędzia towarzyszące
4. Kody wyjścia
5. Gdzie powstają pliki

## 1. Wiersz poleceń

| Opcja | Działanie |
|---|---|
| `-o PLIK` lub `-o KATALOG` | przedrostek wyniku (rozszerzenie dopisuje program) albo istniejący katalog, do którego trafiają pliki z nazwą źródła |
| `--pdf` (domyślnie), `--svg`, `--png`, `--ps`, `-E` lub `--eps`, `-f pdf,png` | formaty wyjścia |
| `-d OPCJA[=WARTOŚĆ]`, `-dno-OPCJA` | opcje Scheme (tabela w punkcie 2); `-dhelp` wypisuje wszystkie |
| `-s`, `--silent` | tylko błędy, równoważne `--loglevel=ERROR`, więc **ukrywa ostrzeżenia** |
| `-l`, `--loglevel=NONE`, `ERROR`, `WARNING`, `BASIC`, `PROGRESS`, `INFO`, `DEBUG` | poziom logu (domyślnie INFO) |
| `-V`, `--verbose` | log DEBUG, w tym ustawiane zmienne środowiska i wczytywane pliki |
| `-I KATALOG` | dodatkowy katalog dla `\include` |
| `-H POLE` | zapis pola `\header` do pliku `NAZWA.POLE` |
| `-e WYRAŻENIE`, `-i PLIK` | kod Scheme przed składem, własny plik startowy |
| `-O size`, `TeX`, `TeX-GS` | optymalizacja PS i PDF |
| `-j UŻYTKOWNIK,GRUPA,WIĘZIENIE,KATALOG` | chroot, tylko dla roota; nie zastępuje piaskownicy |

Opcja `-o` z plikiem zamiast katalogu przy wielu plikach wejściowych za każdym razem nadpisuje ten sam wynik. Przy wielu
plikach podawaj istniejący katalog.

## 2. Opcje -d

Wartości domyślne pochodzą z `-dhelp`.

| Opcja | Domyślnie | Działanie |
|---|---|---|
| `backend` | `'ps` | `'svg` albo `cairo`; `-dbackend=cairo` daje PDF bez Ghostscriptu |
| `resolution` | 101 | DPI dla PNG |
| `png-width`, `png-height`, `anti-alias-factor` | 0, 0, 1 | rozmiar PNG w pikselach, wygładzanie |
| `crop` | `#f` | dodatkowy plik `.cropped.*` przycięty do nut |
| `preview` | `#f` | dodatkowy podgląd pierwszego systemu (`.preview.*`) |
| `point-and-click` | `#t` | linki `textedit://` z pełną ścieżką źródła w PDF i SVG |
| `paper-size` | `"a4"` | domyślny format strony |
| `job-count` | `#f` | równoległe przetwarzanie wielu plików |
| `log-file`, `separate-log-files` | `#f` | log do pliku, osobny log na każdy plik |
| `include-settings` | `#f` | wspólny plik ustawień wczytywany przed każdą partyturą |
| `embed-source-code` | `#f` | osadzenie źródeł `.ly` w PDF |
| `warning-as-error` | `#f` | ostrzeżenia jako błędy, przydatne w CI |
| `midi-extension` | `"midi"` | rozszerzenie pliku MIDI, na przykład `"mid"` |
| `clip-systems`, `aux-files`, `delete-intermediate-files` | `#f`, `#t`, `#t` | wycinki, pliki pomocnicze dla lilypond-book, sprzątanie |
| `safe` | — | usunięte w wersji 2.23.12; użycie kończy się błędem |

## 3. Narzędzia towarzyszące

Leżą w `/usr/bin` razem z pakietem `lilypond` i są dostępne po nazwie.

| Polecenie | Działanie |
|---|---|
| `convert-ly plik.ly` | aktualizacja składni ze starszych wersji; wynik na standardowym wyjściu |
| `convert-ly -e plik.ly` | zmiana w miejscu, kopia pozostaje jako `plik.ly~` |
| `musicxml2ly -o wy.ly we.musicxml` | MusicXML do `.ly` |
| `midi2ly -o wy.ly we.midi` | MIDI do `.ly` z kwantyzacją rytmu |
| `abc2ly -o wy.ly we.abc` | notacja ABC do `.ly` |
| `lilypond-book --format=html`, `latex`, `texinfo --output=KAT dok` | nuty wstawione w dokumenty |
| `etf2ly`, `lilymidi`, `lilysong` | Finale ETF, analiza MIDI, odsłuch tekstu; nie testowane w tej paczce |

Szczegóły konwersji i przykłady: `references/konwersje-i-odsluch.md`.

## 4. Kody wyjścia

| Kod | Sytuacja |
|---|---|
| 0 | skład bez błędów, także z ostrzeżeniami (brak `\version` daje tylko ostrzeżenie) |
| 1 | błąd składni (`fatal error: failed files`), nieistniejący katalog z `-o` (`unable to change directory to`), użycie `-dsafe`, ostrzeżenie przy `-dwarning-as-error` |

Po błędzie składni PDF i tak może powstać, z poprawną częścią utworu. Dlatego decyduj po kodzie wyjścia, a nie po obecności pliku.
Ostrzeżenia widać dopiero od poziomu `--loglevel=WARNING`, bo `-s` je ukrywa.

## 5. Gdzie powstają pliki

- Pośrednie pliki składu: `$TMPDIR/lilypond-tmp-NNN` (PostScript), `$TMPDIR/gs_XXXX` (Ghostscript) oraz `lilypond-tmp-NNN.pdf`
  w katalogu wyniku, zamieniany na docelową nazwę. Po udanym składzie wszystko jest usuwane. `TMPDIR` musi być zapisywalny.
- Pamięć czcionek: w katalogu konta, przez plik `fonts.conf` tworzony przez nakładkę (`references/srodowisko-i-bezpieczenstwo.md`).
- Guile nie buduje pamięci podręcznej: LilyPond ustawia `GUILE_AUTO_COMPILE=0`.
- Wyniki zapisuj w katalogu projektu, na przykład `nuty/pdf/`. Nigdy nie zapisuj ich w katalogu domowym.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lilypond` · danaco-id-0507 · plik `references/opcje-i-polecenia.md`
