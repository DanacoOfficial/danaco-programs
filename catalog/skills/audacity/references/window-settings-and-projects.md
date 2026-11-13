---
skill: audacity
danaco-id: danaco-id-0483
program: audacity
plik: references/window-settings-and-projects.md
temat: "Audacity 4.0 na serwerze: ścieżki, uruchamianie na Xvfb, zrzut okna, brak mod-script-pipe, brak karty dźwiękowej, projekty aup3 i aup4"
---

# Okno Audacity, ustawienia i projekty

## Kiedy czytać ten plik

Czytaj go, gdy człowiek ma poprawić nagranie w oknie Audacity, gdy potrzebny jest zrzut okna, gdy ktoś pyta o
automatyzację przez `mod-script-pipe`, gdy start programu zgłasza błędy dźwięku lub biblioteki albo gdy trzeba
otworzyć projekt `.aup3`.

## Wersja i brak automatyzacji

Na serwerze jest Audacity 4.0.0 (pierwsze wydanie nowej generacji na Qt 6 i QML) w postaci rozpakowanego
AppImage. Interfejs jest po polsku (menu: Plik, Edycja, Zaznacz, Widok, Nagrywaj, Ścieżki, Generuj, Efekt,
Analizuj, Narzędzia, Pomoc).

Audacity 4.0 nie ma trybu wsadowego ani sterowania skryptem. Wtyczka `mod-script-pipe` (nazwane potoki
`/tmp/audacity_script_pipe.to.<uid>`), znana z Audacity 3.x, w wersji 4.0 nie istnieje: w programie nie ma ani
jednego odwołania do niej. Wcześniejszy wpis katalogu, obiecujący automatyzację przez `mod-script-pipe`, był
błędny. Każdą operację wsadową wykonuj programami `sox` i `ffmpeg` (patrz `references/menu-equivalents-sox-ffmpeg.md`).

## Ścieżki

| Co | Gdzie |
|---|---|
| nakładka | `/danaco-nexus/danaco-programs/bin/audacity` → `program/app/AppRun` |
| program (rozpakowany AppImage) | `/danaco-nexus/danaco-programs/audio/audacity/program/app/` |
| README programu | `/danaco-nexus/danaco-programs/audio/audacity/README.md` |
| ustawienia konta | `~/.config/audacity4/` (zapisywalne) |
| dane konta | `$XDG_DATA_HOME/audacity4/`, na koncie `danaco-official` `/danaco-nexus/danaco-cache/accounts/danaco-official/local/share/` |
| pamięć podręczna | `$XDG_CACHE_HOME/Audacity` (`/danaco-nexus/danaco-cache/accounts/<konto>/xdg/Audacity`) |

`AppRun` przy starcie sprawdza biblioteki systemu i w razie braku dokłada zapasowe; na stderr wypisuje ścieżki
`libjack.so.0` i `libnss3.so`, co nie jest błędem.

## Wersja i opcje bez okna

```bash
QT_QPA_PLATFORM=offscreen audacity --version
QT_QPA_PLATFORM=offscreen audacity --help-all
```

Pierwsze polecenie zwraca `Audacity4 4.0.0`. Ważne opcje: `-F` lub `--factory-settings` (ustawienia fabryczne po
zepsuciu konfiguracji), `--session-type`, `--register-audio-plugin <ścieżka>` (sprawdzenie wtyczki VST3 lub LV2),
`--plugin-registration-self-test`. Nie ma opcji eksportu, makr ani wykonania skryptu.

## Okno na prywatnym Xvfb

Wspólny ekran serwera `:99` nie jest przeznaczony dla agenta, a w piaskownicy Nexusa zmienne `DISPLAY` i
`XAUTHORITY` są usuwane. Uruchamiaj własny ekran skryptem `scripts/zrzut-okna-audacity.sh` albo ręcznie:

```bash
xvfb-run -a -s "-screen 0 1600x1000x24" timeout 40 audacity nagranie.wav
```

Kod 124 oznacza, że program działał do końca limitu, co dla programu okienkowego jest oczekiwane. Okno główne
pojawia się po około 1 s, interfejs QML dorysowuje się do 5 s, a proces pracuje stabilnie (kilkaset MB pamięci).

Przy pierwszym starcie konta widać ekran „Projekty” i okno „Zweryfikuj wtyczki dźwiękowe” z przyciskami „Pomiń
tym razem” i „Zweryfikuj”. Plik z wiersza poleceń nie otwiera się, dopóki to okno nie zostanie zamknięte: w
pracy z człowiekiem poproś o kliknięcie „Zweryfikuj” (jednorazowo dla konta). Klikanie za niego `xdotool` jest
możliwe, ale kruche.

## Dźwięk i dziennik

- Serwer nie ma karty dźwiękowej: dziennik zawiera komunikaty `ALSA lib ... cannot find card '0'` i `Unknown PCM
  default`. Są nieszkodliwe; odtwarzanie i nagrywanie nie działają. Odsłuch przez plik (eksport do MP3).
- Przy starcie: `Could not find the tokens file: .../Audacity4/audiocom_cred.dat`. To informacja o braku
  logowania do chmury audio.com; nie loguj się z serwera.
- Pierwsze uruchomienie zgłasza brak `pluginsettings.cfg`, `plugins.json` i `~/Documents`: nieszkodliwe.
- Brak biblioteki `libavformat.so.63`: import i eksport M4A, AAC i Opus przez FFmpeg nie działa. Przed
  otwarciem skonwertuj plik: `ffmpeg -i plik.m4a plik.wav`.

## Przekazanie człowiekowi

1. Przygotuj pliki (na przykład `oryginal.wav`, `po-odszumieniu.wav`) w katalogu projektu.
2. Uruchom pulpit według skilla `pulpit-zdalny-x11` (własny Xvfb i serwer VNC na porcie lokalnym, tunel SSH po
   stronie użytkownika).
3. Na tym ekranie uruchom `audacity oryginal.wav po-odszumieniu.wav`.
4. Po pracy człowiek eksportuje wynik (Plik → Eksportuj audio); Ty sprawdzasz go pomiarem (`loudnorm` z
   `print_format=json`, `sox --i`, `ffprobe`).
5. Zamknij procesy (`kill`) i usuń zrzuty, jeśli nie są potrzebne.

## Projekty .aup3 i .aup4

Projekt Audacity nie jest plikiem dźwiękowym. `.aup3` (Audacity 3.x) jest bazą SQLite (tabele między innymi
`project` i `sampleblocks`); Audacity 4.0 otwiera `.aup3` i zapisuje nowy format `.aup4`. Dźwięku z projektu nie
wyciągniesz zwykłym `ffmpeg`. Postępowanie:

1. Poproś użytkownika o eksport ścieżek do WAV lub FLAC (Plik → Eksportuj audio albo Eksportuj wiele).
2. Jeśli to niemożliwe, otwórz projekt w Audacity na pulpicie i wyeksportuj z okna.
3. Tabele bazy możesz obejrzeć `sqlite3 projekt.aup3 '.tables'`; samodzielne składanie dźwięku z bloków
   `sampleblocks` nie było sprawdzane, więc nie obiecuj tego użytkownikowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audacity` · danaco-id-0483 · plik `references/window-settings-and-projects.md`
