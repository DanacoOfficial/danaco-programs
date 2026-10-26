---
skill: yt-dlp
danaco-id: danaco-id-1175
program: yt-dlp
plik: references/opcje-i-konfiguracja.md
temat: "Konfiguracja projektu, pliki tymczasowe, tabele opcji, kody wyjścia, logowanie, HLS i DASH"
---

# yt-dlp — opcje i konfiguracja

Kiedy czytać ten plik: gdy zadanie wykracza poza przepisy z `SKILL.md` — pobieranie wsadowe do
projektu z konfiguracją, listy i filtry, napisy, serwisy wymagające logowania, manifesty HLS i DASH,
diagnoza błędów pobierania albo kodów wyjścia w skrypcie.

## Konfiguracja projektu

yt-dlp wczytuje warstwy: `--config-locations`, `yt-dlp.conf` obok binarki (brak), **`yt-dlp.conf`
w bieżącym katalogu** (`-v` pokazuje go jako `Home config`), `~/.config/yt-dlp/` (brak), `/etc/yt-dlp.conf`
(brak). Gdy w wierszu poleceń jest `-P home:KATALOG`, plik z bieżącego katalogu jest pomijany.
Konfigurację trzymaj w katalogu projektu, nigdy w `~`:

```text
--restrict-filenames
-P "home:materialy/zrodla"
-P "temp:$TMPDIR/yt-dlp-czesci"
-o "%(upload_date>%Y-%m-%d)s_%(title).60B_%(id)s.%(ext)s"
--download-archive materialy/pobrane.txt
```

Zmienne środowiskowe w pliku są rozwijane. `--ignore-config` pomija wszystkie pliki poza
`--config-locations`.

## Pliki tymczasowe i sekrety

- Każdy start rozpakowuje binarkę do `$TMPDIR/_MEIxxxxxx` (ok. 85 MB); katalog zostaje po `kill -9`.
- Pliki `.part`, fragmenty i strumienie przed połączeniem (`nazwa.f0.mp4`) powstają w katalogu
  docelowym; `-P "temp:…"` przenosi je do `$TMPDIR`. `-P` nie działa, gdy `-o` jest bezwzględne.
- Pamięć podręczna: `$XDG_CACHE_HOME/yt-dlp`; `--no-cache-dir`, `--rm-cache-dir`.
- Ciasteczka (`--cookies`) w pliku 0600 poza repozytorium; yt-dlp zapisuje do niego zaktualizowane
  ciasteczka, więc plik musi być zapisywalny. Nie wypisuj go na ekran; obecność sprawdzaj `test -s`.

## Opcje według grup

| Grupa | Opcje |
|---|---|
| ogólne | `-t mp3/aac/mp4/mkv/sleep` (gotowe zestawy), `-a PLIK` (adresy z pliku), `--abort-on-error`, `--alias` |
| sieć | `--cookies`, `--cookies-from-browser` (na serwerze brak profili przeglądarek), `--netrc-cmd`, `--proxy`, `--impersonate chrome`, `--add-headers 'Referer:…'`, `--sleep-requests`, `--sleep-interval`, `--extractor-args` |
| listy | `-I 1:5,8`, `--flat-playlist`, `--no-playlist`, `--match-filters 'duration < 600 & license'`, `--dateafter today-2weeks`, `--download-archive`, `--break-on-existing`, `--max-downloads N` |
| pobieranie | `-r 500K`, `-N 4` (równoległe fragmenty HLS/DASH), `-R`, `--fragment-retries`, `--download-sections`, `--downloader aria2c`, `--http-chunk-size 10M` |
| pliki | `-o`, `-P home:/temp:`, `--restrict-filenames`, `--windows-filenames`, `--trim-filenames N`, `--write-info-json`, `--load-info-json` |
| formaty | `-F`, `-f`, `-S`, `--merge-output-format`, `--remux-video`, `--recode-video` |
| napisy | `--list-subs`, `--write-subs`, `--write-auto-subs`, `--sub-langs 'pl,en.*'`, `--convert-subs srt`, `--embed-subs` |
| dźwięk | `-x`, `--audio-format mp3/wav/opus`, `--audio-quality 0` (najlepsza VBR), `-k`, `--postprocessor-args 'ExtractAudio:-ar 16000 -ac 1'` |
| metadane | `--embed-metadata`, `--embed-chapters`, `--parse-metadata`, `--replace-in-metadata`, `--split-chapters` |
| wyjście | `--print`, `-O after_move:filepath`, `--print-to-file SZABLON PLIK`, `-j`, `-J`, `-q`, `--newline`, `-v` |

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | sukces; także pozycje pominięte filtrem lub archiwum |
| 1 | błąd przy którymkolwiek adresie; pozostałe adresy z listy są pobierane |
| 2 | błędna opcja |
| 101 | `--max-downloads` albo `--break-on-existing` — nie awaria |

## YouTube i Vimeo

Bez ciasteczek: YouTube `Sign in to confirm you’re not a bot`, Vimeo `The web client only works
when logged-in` (klient `android` też zawodzi). Procedura: plik ciasteczek w formacie Netscape
wyeksportowany z zalogowanej przeglądarki, prawa 0600, najpierw test `--print`:

```bash
install -m 600 /dev/null "$KATALOG_SEKRETOW/youtube-cookies.txt"
yt-dlp --cookies "$KATALOG_SEKRETOW/youtube-cookies.txt" --print '%(title)s | %(duration)s' 'https://www.youtube.com/watch?v=ID'
```

Ciasteczka konta firmowego wiążą pobrania z tym kontem — pobieraj tylko to, na co jest zgoda.

## HLS i DASH

Manifest `.m3u8` lub `.mpd` pod adresem HTTP obsługuje ekstraktor `generic` (ostrzeżenie „Falling
back on generic information extractor” jest normalne). `-N 4` przyspiesza pobieranie fragmentów,
`-f 'bv*+ba/b' --merge-output-format mp4` łączy osobny obraz i dźwięk DASH. Adresy `file://`
manifestów nie działają (`url must be a string`) — do prób lokalnych serwuj katalog przez
`python3 -m http.server PORT --bind 127.0.0.1` i zatrzymaj serwer po teście.

## Uprzejme pobieranie

- `--limit-rate 500K` utrzymuje prędkość (zmierzone 486–500 KiB/s).
- `-t sleep` = `--sleep-subtitles 5 --sleep-requests 0.75 --sleep-interval 10 --max-sleep-interval 20`
  — przy dłuższych listach z jednego serwisu.
- `--downloader aria2c --downloader-args 'aria2c:-x4 -s4'` pomaga tylko przy dużych plikach z serwera
  ograniczającego pojedyncze połączenie.
- Wiele adresów: jeden proces z `-a lista.txt` zamiast pętli (każdy start to 0,5 s i 85 MB zapisu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `yt-dlp` · danaco-id-1175 · plik `references/opcje-i-konfiguracja.md`
