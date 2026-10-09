---
name: yt-dlp
description: "yt-dlp 2026.08.19 na serwerze Danaco: pobieranie wideo i audio z serwisów (Wikimedia Commons, archive.org i ponad 1700 innych) oraz z manifestów HLS/DASH, wybór formatu i jakości (-f, -S), sam dźwięk (mp3, wav 16 kHz do whisperx), napisy SRT, metadane i licencja bez pobierania, archiwum pobranych, wycinki czasu. YouTube i Vimeo wymagają tu ciasteczek zalogowanej sesji, a HLS i wycinki działają tylko z ffmpeg 9 (od 02.10.2026 domyślny w PATH; --ffmpeg-location dla pewności). Sięgaj, gdy pada: pobierz z YouTube/Vimeo, ściągnij nagranie z linku, wyciągnij dźwięk z filmu online, lista formatów, napisy z filmu, yt-dlp."
---

# yt-dlp — pobieranie wideo i audio z serwisów na serwerze Danaco

yt-dlp 2026.08.19 (kanał stable) to gotowa binarka z wbudowanym Pythonem 3.14.7. Rozpoznaje stronę
z materiałem (w tej wersji 1744 ekstraktory), odczytuje listę dostępnych formatów i pobiera wybrany
wariant. Potem przez ffmpeg łączy ścieżki, zmienia kontener, wyciąga dźwięk i osadza napisy oraz
metadane. Przez ekstraktor ogólny (`generic`) obsługuje też zwykłe manifesty HLS (`.m3u8`)
i DASH (`.mpd`).

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (host `danaco-nexus`).
Materiał testowy to zwiastun „Big Buck Bunny” z Wikimedia Commons na licencji CC BY 3.0, a do testów
HLS/DASH posłużyły manifesty wygenerowane lokalnie przez ffmpeg.

## Do czego służy i kiedy sięgać

W rejestrze programów zakres użycia opisano jako „pobranie własnego nagrania z serwisu”. Chodzi
o materiały własnych kanałów Danaco i materiały, do których klient przysłał link i dał prawo użycia.

Sięgaj po yt-dlp, gdy:

- materiał źródłowy do montażu, transkrypcji albo analizy leży w serwisie wideo, a potrzebny jest plik
  na dysku;
- potrzebny jest sam dźwięk: mp3 do odsłuchu albo wav 16 kHz mono do `whisperx`;
- trzeba sprawdzić czas trwania, formaty, autora i licencję, zanim cokolwiek zostanie pobrane;
- serwis udostępnia napisy i chcesz je dostać jako SRT albo osadzone w pliku;
- trzeba cyklicznie dociągać nowe pozycje z listy bez ponownego pobierania starych (archiwum);
- masz adres manifestu HLS/DASH, np. materiał klienta w CDN, i chcesz dostać jeden plik MP4;
- potrzebny jest tylko fragment długiego nagrania (`--download-sections`).

### Kiedy nie używać

- **Materiał bez prawa do użycia.** Masowe pobieranie cudzych kanałów wykracza poza zakres z rejestru.
  Licencję i autora sprawdzisz przepisem 14.
- **Plik pod bezpośrednim adresem**, np. link do `.mp4` albo `.zip` na serwerze klienta. Wystarczy
  `curl -fLO`, a yt-dlp i tak użyłby tylko ekstraktora ogólnego.
- **YouTube i Vimeo bez ciasteczek zalogowanej sesji.** Oba serwisy kończą się błędem, szczegóły
  w przepisie 16. Wikimedia Commons i archive.org działają bez logowania.
- **Plik jest już na dysku.** Do zmiany formatu służą `ffmpeg9` (skill `ffmpeg-9`) i `mkvmerge`
  (skill `mkvtoolnix`). yt-dlp nie przetwarza plików lokalnych.

### Czym różni się od podobnych narzędzi na serwerze

| Narzędzie | Do czego służy | Różnica wobec yt-dlp |
|---|---|---|
| `curl`, `wget` | pojedynczy plik pod znanym adresem | nie rozumieją stron serwisów ani manifestów; nie wybiorą formatu, nie złożą fragmentów HLS/DASH, nie połączą ścieżek |
| `aria2c` 1.37.0 | wiele połączeń naraz, torrent, metalink | sam nie wyciąga adresów ze stron; można go podpiąć pod yt-dlp jako `--downloader aria2c` (przepis 17) |
| `rclone` | magazyny w chmurze (S3, Dysk Google, WebDAV) | synchronizuje pliki z magazynów; serwisów wideo nie obsługuje |
| `ffmpeg9 -i URL.m3u8` | odczyt strumienia z natychmiastowym transkodowaniem | nie ponawia pobierania fragmentów, nie prowadzi archiwum i nie zapisuje metadanych; dawny `ffmpeg` 7 (usunięty 02.10.2026) padał przy adresach z nazwą hosta |
| `lychee` | sprawdzanie, czy linki działają | tylko kody odpowiedzi, niczego nie zapisuje |
| `whisperx`, `auto-editor`, `python-wideo`, `mkvtoolnix` | obróbka po pobraniu | yt-dlp dostarcza im plik wejściowy (sekcja „Integracja”) |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/yt-dlp`, w PATH po `. /danaco-nexus/danaco-programs/katalog/sciezki.sh` |
| Plik programu | dowiązanie do `/danaco-nexus/danaco-programs/wideo/yt-dlp/program/yt-dlp`, binarki PyInstaller typu onefile (40 446 224 B, właściciel root) |
| Wersja | `stable@2026.08.19 from yt-dlp/yt-dlp (linux_exe)` |
| Wbudowane | Python 3.14.7, OpenSSL 3.5.7, curl_cffi 0.16.0, mutagen 1.48.1, requests 2.34.2, websockets 17.0.1, brotli, Cryptodome, secretstorage, sqlite3, yt_dlp_ejs 0.8.0 |
| Obsługa żądań | urllib, requests, websockets, curl_cffi (podszywanie się pod przeglądarkę: `--list-impersonate-targets` pokazuje m.in. Chrome i Safari) |
| Środowisko JS | deno 2.9.7, jedyne włączone domyślnie; node i bun można włączyć przez `--no-js-runtimes --js-runtimes node` |
| ffmpeg domyślny | 9.0.2 z PATH: `/danaco-nexus/danaco-programs/bin/ffmpeg` → ffmpeg 9 (od 02.10.2026; sprawdzone: `[debug] exe versions: ffmpeg n9.0.2-…`) |
| ffmpeg jawnie | 9.0.2 w `/danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin` (w `bin` także jako `ffmpeg9` i `ffprobe9`) |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/wideo.json`: status „dziala”, zweryfikowano 2026-09-29 |
| Opis katalogu | `/danaco-nexus/danaco-programs/wideo/yt-dlp/README.md` |

Wszystkie wartości z tabeli wypisuje nagłówek diagnostyczny:
`yt-dlp -v --simulate URL 2>&1 | grep '^\[debug\]'`.
Linie `exe versions` i `JS runtimes` pokazują, którego ffmpeg i którego środowiska JS program użyje.

Aktualizacja: `yt-dlp -U` odpowiada „yt-dlp is up to date (stable@2026.08.19 …)”. Plik należy do roota,
więc nowszą wersję instaluje właściciel serwera. Nie kopiuj binarki do `~` ani do projektu.

### ffmpeg: która wersja z czym działa

| Operacja yt-dlp | ffmpeg 7.0.2 (domyślny do 01.10.2026, usunięty 02.10.2026) | ffmpeg 9.0.2 (dziś domyślny) |
|---|---|---|
| łączenie `bv*+ba` z DASH, `-x`, `--recode-video`, `--embed-subs`, `--convert-subs` | działa | działa |
| HLS (`.m3u8`), naprawa kontenera po pobraniu | `ERROR: Expecting value: line 1 column 1 (char 0)`; plik zostaje jako MPEG-TS z rozszerzeniem `.mp4` | poprawne MP4 |
| `--download-sections` | `ERROR: ffmpeg exited with code -11` | działa |
| `--downloader ffmpeg` | pada przy adresie z nazwą hosta | działa |

Przyczyna: statycznie zbudowane `ffmpeg` i `ffprobe` 7.0.2 (usunięte 02.10.2026) kończyły się naruszeniem ochrony pamięci
(kod 139) w dwóch sytuacjach. Pierwsza to rozwiązywanie nazwy hosta: `http://localhost:8765/…` pada,
a `http://127.0.0.1:8765/…` działa. Druga to każde wejście MPEG-TS, także lokalny plik `.ts`.
Od 02.10.2026 `bin/ffmpeg` i `bin/ffprobe` wskazują ffmpeg 9, a 7.0.2 usunięto; tabela zostaje jako
objaw, gdy sesja ma stary PATH. Konfiguracja projektu (przepis 1) nadal jawnie wskazuje katalog ffmpeg 9. `--ffmpeg-location` przyjmuje
katalog z `ffmpeg` i `ffprobe` albo ścieżkę do binarki. Wybór potwierdza linia
`[debug] exe versions: ffmpeg n9.0.2-…`.

### Pliki konfiguracyjne

yt-dlp wczytuje konfigurację warstwami:

1. pliki z `--config-locations`;
2. `yt-dlp.conf` obok binarki (katalog roota, pliku nie ma);
3. **`yt-dlp.conf` w bieżącym katalogu**, pokazywany przez `-v` jako `Home config`. Gdy w wierszu
   poleceń podasz `-P home:KATALOG`, yt-dlp szuka tego pliku w KATALOGU, a plik z bieżącego katalogu
   pomija. Sprawdzone: z `-P home:inny` zniknęła linia `Home config` i wrócił ffmpeg 7;
4. konfiguracja użytkownika w `~/.config/yt-dlp/` (na koncie admin jej nie ma);
5. `/etc/yt-dlp.conf` (na serwerze go nie ma).

Konfigurację trzymaj w projekcie (warstwa 3), a nie w `~`. Plik w `~` działałby niejawnie we wszystkich
projektach, a plik projektu widać w repozytorium. Linia `[debug] Home config "yt-dlp.conf": [...]`
pokazuje, co zostało wczytane. `--ignore-config` pomija wszystkie pliki poza tymi z `--config-locations`.
Wtedy wraca domyślny szablon nazwy `%(title)s [%(id)s].%(ext)s`.

W plikach konfiguracyjnych i w `-P` działają zmienne środowiskowe. Wpis `-P "temp:$TMPDIR/…"`
rozwinął się do pełnej ścieżki.

## Pliki tymczasowe, pamięć podręczna i sekrety

1. **Rozpakowanie programu.** Przy każdym starcie binarka rozpakowuje się do `$TMPDIR/_MEIxxxxxx`.
   Według strace zapisuje około 85 MB (85 660 382 B) w 0,54 s (`hyperfine`: 541,6 ms ± 13,9 ms dla
   `--version`). Katalog znika przy normalnym zakończeniu, ale zostaje po `kill -9`. Sesja
   ze starym `TMPDIR` rozpakowuje program do `~/tmp`. Dlatego przed pracą ustaw
   `export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`. Osierocone katalogi znajdziesz przez
   `find "$TMPDIR" -maxdepth 1 -name '_MEI*' -mmin +120 -print`, a po dwóch dniach usuwa je
   `systemd-tmpfiles`.
2. **Pliki pośrednie pobierania.** Pliki `.part`, fragmenty HLS/DASH i osobne strumienie przed
   połączeniem (`nazwa.f0.mp4`, `nazwa.f1.m4a`) powstają w katalogu docelowym. Z opcją
   `-P "temp:$TMPDIR/yt-dlp-czesci"` trafiają do `$TMPDIR`, a do `-P home:` przenoszony jest tylko
   gotowy plik. Sprawdzone przez strace: `…/czesci/4171566.webm.part`, wynik w `…/dom/4171566.webm`.
   Uwaga: `-P` nie działa, gdy `-o` jest ścieżką bezwzględną.
3. **Pamięć podręczna** leży w `$XDG_CACHE_HOME/yt-dlp`, czyli `/danaco-nexus/danaco-cache/konta/admin/xdg/yt-dlp`.
   Powstaje dopiero wtedy, gdy ekstraktor coś w niej zapisuje, np. identyfikatory klientów albo sygnatury.
   `--rm-cache-dir` wypisuje „Removing cache dir /danaco-nexus/danaco-cache/konta/admin/xdg/yt-dlp ..”.
   `--no-cache-dir` wyłącza pamięć podręczną, a `--cache-dir DIR` ją przenosi.
4. **Wyniki** zapisuj w katalogu projektu (np. `materialy/zrodla/`), nigdy w `~`.
5. **Ciasteczka i hasła** trzymaj w `~/.sekrety/` (katalog 0700), plik z prawami 0600, poza
   repozytorium. yt-dlp **zapisuje ciasteczka z powrotem** do pliku z `--cookies` („read cookies from
   and dump cookie jar in”). Plik musi więc być zapisywalny, a jego zawartość się zmienia. Nie wypisuj
   go na ekran: blokuje to hook „Straż sekretów”, a obecność sprawdzisz przez `test -s`.

## Przegląd opcji

yt-dlp nie ma podkomend. Wszystko robi się opcjami, a pełna lista (`yt-dlp --help`, 895 linii) dzieli się
na grupy.

### Ogólne i konfiguracja

| Opcja | Działanie |
|---|---|
| `--ignore-config`, `--config-locations PLIK` | pominięcie konfiguracji albo wskazanie pliku (`-` oznacza stdin) |
| `-t, --preset-alias mp3/aac/mp4/mkv/sleep` | gotowe zestawy opcji; np. `-t mp4` to `--merge-output-format mp4 --remux-video mp4 -S vcodec:h264,…,acodec:aac` |
| `--alias NAZWY OPCJE` | własne skróty opcji (w konfiguracji projektu) |
| `-a, --batch-file PLIK` | adresy z pliku, jeden na linię; linie od `#`, `;` i `]` są pomijane |
| `-i`, `--abort-on-error` | przy błędzie przejście do następnego adresu (zachowanie domyślne) albo zatrzymanie |
| `--js-runtimes`, `--no-js-runtimes` | wybór środowiska JS (deno, node, quickjs, bun) |
| `--remote-components ejs:npm/ejs:github` | pobieranie zewnętrznych skryptów JS; przy oficjalnej binarce zbędne, bo ma yt_dlp_ejs |
| `--list-extractors`, `--use-extractors` | lista ekstraktorów i ograniczenie do wybranych |
| `--compat-options` | przywrócenie zachowań z youtube-dl |
| `--plugin-dirs` | katalogi wtyczek (tu: „Plugin directories: none”) |
| `-U`, `--update-to` | aktualizacja; na serwerze wyłącznie właściciel |

### Sieć i uwierzytelnianie

| Opcja | Działanie |
|---|---|
| `--cookies PLIK` | ciasteczka w formacie Netscape; plik jest też nadpisywany |
| `--cookies-from-browser NAZWA` | odczyt ciasteczek z profilu przeglądarki (brave, chrome, chromium, edge, firefox…) |
| `-n, --netrc`, `--netrc-location`, `--netrc-cmd` | login i hasło z `.netrc` albo z polecenia |
| `--proxy URL`, `--socket-timeout S` | pośrednik i limit czasu połączenia (zmiennych proxy na serwerze nie ma) |
| `--impersonate KLIENT`, `--list-impersonate-targets` | podszycie się pod przeglądarkę (curl_cffi) |
| `--add-headers POLE:WARTOŚĆ` | własne nagłówki, np. `--add-headers 'Referer:https://…'` (osobnych opcji `--referer` i `--user-agent` ta wersja nie pokazuje w pomocy) |
| `--sleep-requests S`, `--sleep-interval S`, `--max-sleep-interval S` | przerwy między żądaniami i pobraniami |
| `--extractor-args KLUCZ:ARGS` | ustawienia ekstraktora, np. `vimeo:client=web` (obsługiwane klienty: android, web) |

### Wybór materiałów z listy

| Opcja | Działanie |
|---|---|
| `-I, --playlist-items 1:5,8` | wybrane pozycje listy |
| `--flat-playlist`, `--lazy-playlist` | lista bez wchodzenia w każdą pozycję; przetwarzanie w trakcie pobierania listy |
| `--no-playlist`, `--yes-playlist` | adres z parametrem listy traktowany jako pojedynczy materiał albo jako cała lista |
| `--match-filters 'duration < 600 & license'` | warunek na polach metadanych; pozycje, które go nie spełniają, są pomijane z kodem 0 |
| `--date`, `--dateafter`, `--datebefore` | filtr po `upload_date`: RRRRMMDD albo zapis względny, np. `today-2weeks` |
| `--min-filesize`, `--max-filesize` | filtr po rozmiarze |
| `--download-archive PLIK` | zapis `ekstraktor id` po pobraniu, pomijanie przy kolejnym uruchomieniu |
| `--break-on-existing` | koniec przy pierwszej pozycji z archiwum (kod 101) |
| `--max-downloads N` | koniec po N pozycjach (kod 101) |
| `--live-from-start`, `--wait-for-video MIN` | transmisje na żywo od początku (YouTube, Twitch i kilka innych) i czekanie na zaplanowane |

### Pobieranie

| Opcja | Działanie |
|---|---|
| `-r, --limit-rate 500K` | górny limit prędkości |
| `--throttled-rate 100K` | dolny próg; wolniejsze pobieranie wywołuje ponowne odczytanie adresów |
| `-N, --concurrent-fragments N` | równoległe fragmenty HLS/DASH (domyślnie 1); na pojedynczy plik HTTP nie wpływa |
| `-R`, `--fragment-retries`, `--retry-sleep` | ponowienia (domyślnie po 10) i odstęp między nimi, np. `--retry-sleep fragment:exp=1:20` |
| `--download-sections '*0:05-0:10'` | tylko fragment czasu (`*`) albo rozdziały pasujące do wyrażenia; wymaga ffmpeg |
| `--downloader [PROTO:]NAZWA`, `--downloader-args` | zewnętrzny program pobierający: `aria2c`, `ffmpeg`, `curl`, `wget` |
| `--http-chunk-size 10M` | pobieranie kawałkami, gdy serwer dławi długie połączenia |
| `--hls-use-mpegts`, `--keep-fragments` | kontener MPEG-TS dla HLS i zachowanie fragmentów |

### Pliki wyjściowe

| Opcja | Działanie |
|---|---|
| `-o [TYP:]SZABLON` | szablon nazwy; typy `subtitle:`, `thumbnail:`, `chapter:`, `infojson:` |
| `-P [TYP:]ŚCIEŻKA` | katalogi `home:` (wynik) i `temp:` (pliki pośrednie) |
| `--restrict-filenames`, `--windows-filenames`, `--trim-filenames N` | bezpieczne nazwy: ASCII, bez spacji i znaków `&`; nazwy zgodne z Windows; skracanie nazw |
| `--output-na-placeholder TEKST` | wstawka dla brakującego pola (domyślnie `NA`) |
| `-w`, `--force-overwrites`, `-c`, `--no-continue`, `--no-part` | zasady nadpisywania i wznawiania |
| `--mtime` | ustawia datę pliku według nagłówka `Last-Modified` (domyślnie wyłączone, `--no-mtime`) |
| `--write-info-json`, `--load-info-json PLIK` | zapis pełnych metadanych i późniejsze pobranie na ich podstawie |
| `--write-description`, `--write-thumbnail`, `--write-comments` | opis (`.description`) i miniatura obok pliku; komentarze trafiają do `info.json` |

### Formaty, napisy i obróbka po pobraniu

| Opcja | Działanie |
|---|---|
| `-F`, `-f WYRAŻENIE`, `-S KLUCZE` | lista formatów, wybór, sortowanie (składnia niżej) |
| `--merge-output-format mp4/mkv` | kontener **tylko przy łączeniu** dwóch formatów |
| `--video-multistreams`, `--audio-multistreams` | kilka ścieżek tego samego rodzaju w jednym pliku |
| `--list-subs`, `--write-subs`, `--write-auto-subs`, `--sub-langs 'en,pl.*'` | napisy: lista, zapis, automatyczne, wybór języków |
| `--convert-subs srt/ass/vtt/lrc`, `--embed-subs` | konwersja i osadzenie (mp4, webm, mkv) |
| `--convert-thumbnails`, `--embed-thumbnail` | miniatura: konwersja i osadzenie |
| `-x`, `--audio-format`, `--audio-quality 0-10` | wyciągnięcie dźwięku; `0` to najlepsza jakość VBR, domyślnie `5` |
| `-k, --keep-video` | zachowanie pliku źródłowego po `-x` albo konwersji |
| `--remux-video FORMAT`, `--recode-video FORMAT` | zmiana kontenera bez kodowania albo pełne przekodowanie |
| `--postprocessor-args NAZWA:ARGS` | argumenty dla ffmpeg w danym kroku, np. `ExtractAudio:-ar 16000 -ac 1` |
| `--embed-metadata`, `--embed-chapters` | tagi i rozdziały w pliku |
| `--parse-metadata`, `--replace-in-metadata` | przekształcanie pól metadanych przed zapisem |
| `--split-chapters`, `--force-keyframes-at-cuts` | podział według rozdziałów; dokładne cięcie kosztem przekodowania (wolniejsze) |
| `--sponsorblock-mark/remove KATEGORIE` | znaczniki SponsorBlock (tylko YouTube) |
| `--exec [KIEDY:]POLECENIE` | polecenie po pobraniu; `{}` to ścieżka pliku |
| `--ffmpeg-location ŚCIEŻKA` | wybór ffmpeg (na tym serwerze zawsze ffmpeg 9) |

### Wyjście i diagnostyka

| Opcja | Działanie |
|---|---|
| `-s`, `--skip-download`, `--no-simulate` | nic nie pobiera / bez pliku głównego / wymusza pobranie mimo `--print` |
| `-O, --print [KIEDY:]SZABLON` | wypisuje pola; samo `--print` włącza symulację, `-O after_move:filepath` podaje ścieżkę gotowego pliku |
| `--print-to-file SZABLON PLIK` | dopisuje linie do pliku, np. dziennik TSV |
| `-j`, `-J` | metadane JSON pojedynczego materiału albo całej listy |
| `-q`, `--no-warnings`, `--newline`, `--progress-template` | ciche wyjście i postęp nadający się do logów |
| `-v`, `--print-traffic`, `--write-pages` | diagnostyka: konfiguracja, wersje, ruch HTTP, zapis stron |

### Składnia wyboru formatu

- `b` (najlepszy z obrazem i dźwiękiem), `w` (najgorszy), `bv`/`ba` (najlepszy sam obraz/dźwięk),
  `bv*` (najlepszy obraz, także z dźwiękiem).
- `+` łączy formaty przez ffmpeg, `/` wybiera zapasowy, `,` pobiera kilka plików.
- Filtry w nawiasach: `[height<=1080]`, `[ext=mp4]`, `[vcodec^=avc1]`, `[acodec!=none]`, `[filesize<50M]`.
- `-S` sortuje zamiast filtrować: `-S 'res:720'` wybiera najbliższy 720p, `-S '+size'` najmniejszy plik.
  Na materiale testowym oba warianty, `-S 'res:300'` i `-S '+size'`, wybrały format 426x236.
- **Pułapka:** przy `A+B`, gdy oba formaty mają obraz, B jest odrzucany w całości, razem z dźwiękiem.
  `-f '1+0'` dało „Downloading 1 format(s): 1” i niemy plik `.mov`, a `--merge-output-format`
  zostało pominięte, bo nie było czego łączyć. Pomaga `bv*+ba/b` albo sprawdzenie `-F`.

### Szablon nazwy pliku

`%(pole)s` wstawia pole metadanych, `%(pole).20B` ucina je do 20 bajtów, `%(upload_date>%Y-%m-%d)s`
formatuje datę. `%(a|domyślna)s` podaje wartość zapasową, a `%(a&tekst|inaczej)s` wstawia tekst, gdy
pole istnieje. Sprawdzone:

```bash
yt-dlp -f 0 --restrict-filenames --print filename \
  -o '%(upload_date>%Y-%m-%d)s_%(title).20B_%(uploader|brak)s_%(channel|brak-kanalu)s_%(license&CC|bez-licencji)s.%(ext)s' URL
# 2008-06-06_Big_Buck_Bunny_Trail_Kimse_brak-kanalu_CC.webm
```

### Kody wyjścia (sprawdzone)

| Kod | Znaczenie |
|---|---|
| 0 | sukces; także pozycje pominięte przez `--match-filters` albo archiwum |
| 1 | błąd przy którymkolwiek adresie; przy liście pozostałe adresy są mimo to pobierane |
| 2 | błędna opcja, np. literówka w nazwie |
| 101 | osiągnięto `--max-downloads` albo zadziałało `--break-on-existing` (to nie awaria) |

Uwaga: `yt-dlp … | tail -1` zwraca kod `tail`. Kod yt-dlp odczytasz z `${PIPESTATUS[0]}`.

## Przepisy krok po kroku

W przepisach `U='https://commons.wikimedia.org/wiki/File:Big_Buck_Bunny_Trailer_400p.ogv'`.
Czasy pochodzą z łącza serwera.

### 1. Konfiguracja projektu (zrób najpierw)

```bash
cd /sciezka/projektu
cat > yt-dlp.conf <<'EOF'
# yt-dlp.conf: wczytywany automatycznie z bieżącego katalogu (Home config)
--ffmpeg-location /danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin
--restrict-filenames
-P "home:materialy/zrodla"
-P "temp:$TMPDIR/yt-dlp-czesci"
-o "%(upload_date>%Y-%m-%d)s_%(title).60B_%(id)s.%(ext)s"
--download-archive materialy/pobrane.txt
EOF
yt-dlp -v --simulate "$U" 2>&1 | grep -E 'Home config|exe versions'
```

Wynik próby z dokładnie tym plikiem: `[debug] Home config "yt-dlp.conf": ['--ffmpeg-location', …]`
i `exe versions: ffmpeg n9.0.2-3-ga5923073bf-20260923`. Potem `yt-dlp -f 0 -O after_move:filepath "$U"`
zapisało `materialy/zrodla/2008-06-06_Big_Buck_Bunny_Trailer_400p_4171566.webm`, archiwum dostało linię
`wikimedia 4171566`, a `$TMPDIR/yt-dlp-czesci` został pusty. Każde uruchomienie z tego katalogu korzysta
z tych ustawień, o ile w wierszu poleceń nie ma `-P home:` (sekcja „Pliki konfiguracyjne”). Diagnozując
problem, porównaj wynik z `--ignore-config`.

### 2. Metadane bez pobierania

```bash
yt-dlp --print '%(title)s | %(duration)s s | %(ext)s | %(extractor)s' "$U"
```

Wynik: `Big Buck Bunny Trailer 400p | 32.996875 s | ogv | wikimedia.org` w 1,29 s. Samo `--print`
włącza symulację, więc nie jest pobierany ani jeden bajt materiału. Pełne dane zwraca `-j`:
`yt-dlp -j "$U" | jq -c '{duration, formaty: (.formats|length)}'` wypisało
`{"duration":32.996875,"formaty":4}`.

### 3. Lista formatów i czytanie kolumn

```bash
yt-dlp -F "$U"
```

```text
ID     EXT  RESOLUTION | FILESIZE   TBR PROTO | VCODEC   VBR ACODEC
0      webm 426x236    | ≈1.14MiB  289k https | vp9          opus
1      mov  640x356    | ≈3.75MiB  954k https | mp4v    954k video only
2      ogv  720x400    | ≈4.16MiB 1057k https | theora       vorbis
source ogv  720x400    |  4.16MiB       https | unknown      unknown
```

Zawsze sprawdzaj kolumnę `ACODEC`: format `1` to „video only”, czyli plik bez dźwięku. Znak `≈` oznacza
rozmiar szacowany z bitrate. `source` to oryginał wgrany do serwisu.

### 4. Szybki test na najmniejszym formacie

```bash
yt-dlp -f worst -o 'test.%(ext)s' "$U" && ffprobe -v error -show_entries format=duration -of csv=p=0 test.webm
```

Wynik: 2,00 s, plik 1 192 745 B (426x236, vp9/opus), a `ffprobe` pokazał 33,02 s. `worst` służy do
testowania potoku. Do montażu pobieraj najlepszą jakość.

### 5. Selektor z rejestru: co naprawdę wybiera

```bash
yt-dlp -f 'bv*[height<=1080]+ba/b' --merge-output-format mp4 -o 'r.%(ext)s' "$U"
```

- Wikimedia Commons: wybrany został pojedynczy format `source`, czyli `.ogv` (4 360 399 B). **MP4 nie
  powstał**, bo `--merge-output-format` działa tylko przy łączeniu dwóch formatów.
- Manifest DASH z osobnym obrazem i dźwiękiem (przepis 11): „Downloading 1 format(s): 0+1”, potem
  „[Merger] Merging formats into "dash.mp4"”. Wynik to h264 + aac, 10,005 s, w 0,94 s, także z domyślnym
  ffmpeg 7, bo łączenie plików lokalnych działa.

Jeśli MP4 jest wymagane, zastosuj przepis 6.

### 6. Gwarantowane MP4: remux albo przekodowanie

```bash
yt-dlp -f 0 --recode-video mp4 -o 'klip.%(ext)s' "$U"      # przekodowanie: działa zawsze
yt-dlp -t mp4 -o 'p4.%(ext)s' "$U"                         # tylko zmiana kontenera
yt-dlp -t mkv -o 'pk.%(ext)s' "$U"                         # MKV przyjmuje prawie każdy kodek
```

- `--recode-video mp4` dało h264/aac, 1 261 452 B w 3,35 s.
- `-t mp4` wybrało format `2` (theora/vorbis) i przerwało się na `[VideoRemuxer]` błędem
  „ERROR: Postprocessing: Conversion failed!”. Zostały `p4.ogv` i **pusty `p4.mp4` (0 B)**, który trzeba
  usunąć przed ponowną próbą. Tak samo kończy się `--remux-video mp4` na `.ogv`.
- `-t mkv` połączyło theora i vorbis w `pk.mkv` (4 334 632 B) bez strat.

Zasada: remux jest szybki i bezstratny, ale tylko wtedy, gdy kodeki pasują do kontenera. MP4 nie
przyjmuje theora ani vorbis.

### 7. Sam dźwięk jako MP3 z tagami

```bash
yt-dlp -f worst -x --audio-format mp3 -o 'audio.%(ext)s' "$U"
yt-dlp -f 0 -x --audio-format mp3 --audio-quality 5 --embed-metadata -o 'tag.%(ext)s' "$U"
ffprobe -v error -show_entries format_tags -of compact tag.mp3
```

Pierwsze polecenie w 1,30 s dało `audio.mp3` (474 884 B), a pobrany `.webm` zniknął („Deleting original
file… (pass -k to keep)”). Dodaj `-k`, jeśli źródło ma zostać. Drugie polecenie zapisało tagi `title`,
`date`, `purl` (adres strony) i `artist` przy średnio 115 kb/s. `-t mp3` to skrót dla
`-f 'ba[acodec^=mp3]/ba/b' -x --audio-format mp3`.

### 8. Dźwięk do transkrypcji w whisperx

```bash
yt-dlp -f 0 -x --audio-format wav --postprocessor-args 'ExtractAudio:-ar 16000 -ac 1' -o 'asr.%(ext)s' "$U"
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels -of compact asr.wav
```

Wynik: `pcm_s16le`, 16000 Hz, 1 kanał, 33,012 s, 1 056 462 B w 1,19 s. Taki plik przyjmuje `whisperx`
bez dodatkowej konwersji. Polecenie ze skilla `whisperx`:
`HF_HOME=/danaco-nexus/danaco-programs/modele/muzyka/hf whisperx asr.wav --model medium --language pl --compute_type int8 --device cpu --output_dir wynik --model_cache_only True`.
Najpierw sprawdź napisy serwisu (przepis 9), bo mogą oszczędzić transkrypcję.

### 9. Napisy: lista, SRT, osadzenie

```bash
yt-dlp --list-subs "$U"
yt-dlp --write-subs --sub-langs 'en,sv' --convert-subs srt --skip-download -o 'napisy.%(ext)s' "$U"
yt-dlp -f 0 --sub-langs en --embed-subs -o 'e.%(ext)s' "$U"
ffprobe -v error -show_entries stream=index,codec_type,codec_name:stream_tags=language -of compact e.webm
```

- Lista pokazała 7 języków (ar, en, es, id, ro, ru, sv), wszystkie jako vtt. Polskich napisów nie ma.
- Konwersja utworzyła `napisy.en.srt` i `napisy.sv.srt` i usunęła pliki `.vtt`.
- Osadzenie dodało strumień `codec_name=webvtt|codec_type=subtitle|tag:language=eng`. Samo
  `--embed-subs` usuwa plik `.vtt` po osadzeniu, a razem z `--write-subs` plik zostaje obok.
- Sprawdzaj treść: w testowym SRT czas kończy się na `00:33:00,000` (33 minuty zamiast 33 sekund).
  Tak podaje dane serwis, a yt-dlp tego nie poprawia.

### 10. Tylko fragment nagrania

```bash
F9=/danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin
yt-dlp -f 0 --download-sections '*0:05-0:10' --force-keyframes-at-cuts --ffmpeg-location $F9 -o 'frag.%(ext)s' "$U"
ffprobe -v error -show_entries format=duration -of csv=p=0 frag.webm
```

- Z `--force-keyframes-at-cuts` powstało 5,007 s w 2,8 s. Opcja wymusza przekodowanie, dzięki czemu
  cięcie wypada dokładnie w podanym miejscu.
- Bez tej opcji powstało 10,014 s, bo cięcie trafia w klatki kluczowe.
- Z domyślnym ffmpeg 7: `ERROR: ffmpeg exited with code -11`.
- Liczenie od końca: `'*-3-inf'` dało ostatnie 3,007 s. Kilka fragmentów podajesz, powtarzając opcję.

### 11. Manifest HLS/DASH z własnego serwera albo CDN

Test lokalny: manifesty z ffmpeg udostępnione przez `python3 -m http.server 8765 --bind 127.0.0.1`.

```bash
yt-dlp -F http://127.0.0.1:8765/dash/manifest.mpd        # 0: mp4 1280x720 video only, 1: m4a audio only
yt-dlp -N 4 -f 'bv*+ba/b' --merge-output-format mp4 -o 'dash.%(ext)s' http://127.0.0.1:8765/dash/manifest.mpd
yt-dlp --ffmpeg-location /danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin -o 'hls9.%(ext)s' http://127.0.0.1:8765/hls/index.m3u8
file hls9.mp4
```

- DASH: połączone MP4 w 0,94 s. Pojawiło się ostrzeżenie `WARNING: [generic] Falling back on generic
  information extractor`, które jest tu normalne.
- HLS z ffmpeg 9: `hls9.mp4: ISO Media, MP4 Base Media v1` w 1,0 s.
- HLS z ffmpeg 7: `ERROR: Expecting value: line 1 column 1 (char 0)`, a `file` pokazuje
  „MPEG transport stream data” mimo rozszerzenia `.mp4`.

Serwer testowy zatrzymasz przez `ps -eo pid,args | grep '[h]ttp.server 8765'` i `kill PID`, a nie
przez `pkill -f`.

### 12. Cykliczne dociąganie z archiwum, filtrem i dziennikiem

```bash
yt-dlp -f 0 --download-archive pobrane.txt --match-filters 'duration < 600 & license' \
  --print-to-file $'%(id)s\t%(duration)s\t%(title)s' lista.tsv \
  --exec 'echo PO_POBRANIU {}' -o '%(id)s.%(ext)s' "$U"
cat pobrane.txt
```

- Archiwum zawiera linię `wikimedia 4171566`. Drugie uruchomienie wypisuje „has already been recorded
  in the archive” i kończy się kodem 0.
- `--break-on-existing` kończy pracę przy pierwszej znanej pozycji z kodem 101. Przydaje się przy
  listach posortowanych od najnowszych.
- `--match-filters 'duration > 60'` wypisało „does not pass filter (duration > 60), skipping ..”.
- `--exec` dostał pełną ścieżkę: `PO_POBRANIU /…/x.webm`. W `lista.tsv` pojawiła się linia
  `4171566`, `32.996875` i `Big Buck Bunny Trailer 400p` rozdzielone tabulatorami.

### 13. Wiele adresów w jednym procesie

```bash
printf '%s\n' '# materiały testowe' "$U" 'https://archive.org/details/BigBuckBunny_124' > lista.txt
yt-dlp -a lista.txt --print $'%(extractor)s\t%(id)s\t%(duration)s'
```

Wynik w 1,88 s:

```text
wikimedia.org    4171566           32.996875
archive.org      BigBuckBunny_124  596.46
```

Każdy start kosztuje 0,54 s i około 85 MB zapisu do `$TMPDIR`, więc pętla `for url in …; do yt-dlp …`
jest wolniejsza niż `-a`. Błędny adres na liście (`example.invalid`) daje kod 1, ale pozostałe pozycje
zostają pobrane. Z `--abort-on-error` praca kończy się na pierwszym błędzie.

### 14. Audyt praw i metadanych przed użyciem materiału

```bash
yt-dlp --write-info-json --skip-download -o 'm' "$U"
jq -r '[.id,.title,.license,.uploader,.upload_date,.webpage_url,.duration]|@tsv' m.info.json
duckdb -c "select id, license, uploader, round(duration,1) s from read_json_auto('*.info.json')"
yt-dlp --load-info-json m.info.json -f 0 --print '%(title)s %(format_id)s'
```

- `m.info.json` ma 6745 B i 38 kluczy. W wierszu TSV: `Creative Commons Attribution 3.0`, `Kimse`,
  `20080606` i adres strony.
- DuckDB czyta wiele plików naraz, co przydaje się do zestawienia licencji całej paczki.
- `--load-info-json` użyło zapisanych metadanych bez ponownego wyciągania strony (kod 0).
- `--write-thumbnail` na tym materiale: „There are no video thumbnails to download”.

### 15. Porządkowanie metadanych i nazw

```bash
yt-dlp -f 0 --replace-in-metadata title ' ' '_' --parse-metadata 'title:(?P<krotki>.{8})' \
  -o '%(title)s|%(krotki)s.%(ext)s' --print filename "$U"
```

Wynik: `Big_Buck_Bunny_Trailer_400p|Big_Buck.webm`. `--parse-metadata` tworzy nowe pole z wyrażenia
regularnego, a `--replace-in-metadata` zmienia istniejące. Obie opcje działają także z
`--embed-metadata`, więc poprawione pola trafiają do tagów pliku.

### 16. Serwisy wymagające logowania: YouTube i Vimeo

Wynik 29.09.2026 bez ciasteczek:

- YouTube: `ERROR: [youtube] jNQXAC9IVRw: Sign in to confirm you’re not a bot. Use --cookies-from-browser
  or --cookies for the authentication.` Ten sam błąd daje samo `-j` i samo `--print title`.
- Vimeo (`https://vimeo.com/76979871`, przykład z rejestru): `ERROR: [vimeo] 76979871: The web client
  only works when logged-in.` Z `--extractor-args 'vimeo:client=android'` pojawia się błąd „The android
  client is unable to fetch new OAuth tokens”.

Procedura z plikiem ciasteczek wyeksportowanym z zalogowanej przeglądarki, w formacie Netscape:

```bash
install -m 600 /dev/null ~/.sekrety/youtube-cookies.txt   # potem wklej zawartość edytorem, nie przez echo
test -s ~/.sekrety/youtube-cookies.txt && echo "plik jest"
yt-dlp --cookies ~/.sekrety/youtube-cookies.txt --print '%(title)s | %(duration)s' 'https://www.youtube.com/watch?v=ID'
```

Najpierw testuj przez `--print`. yt-dlp zapisuje zaktualizowane ciasteczka z powrotem do pliku.
Ciasteczka z konta firmowego wiążą pobrania z tym kontem, dlatego pobieraj tylko to, na co jest zgoda.
Na koncie admin nie ma profili przeglądarek (`~/.config/google-chrome`, `~/.config/chromium`,
`~/.mozilla`), więc `--cookies-from-browser` nie ma skąd czytać. Hasła podawaj przez `--netrc-cmd`,
nigdy w wierszu poleceń.

### 17. Uprzejme pobieranie i zewnętrzny program pobierający

```bash
yt-dlp -f worst --limit-rate 500K -o 'wolno.%(ext)s' "$U"
yt-dlp -t sleep -a lista.txt -o '%(id)s.%(ext)s'
yt-dlp -f 2 --downloader aria2c --downloader-args 'aria2c:-x4 -s4 -k1M' -o 'a2.%(ext)s' "$U"
```

- `--limit-rate 500K` utrzymało 486–500 KiB/s: 3,30 s zamiast 2,00 s.
- `-t sleep` rozwija się do `--sleep-subtitles 5 --sleep-requests 0.75 --sleep-interval 10
  --max-sleep-interval 20`. Stosuj go przy dłuższych listach z jednego serwisu.
- aria2c pobrał identyczny plik (4 360 399 B) w 1,86 s, a pobieranie wbudowane zajęło 1,73 s. Przy
  małych plikach aria2c nic nie daje. Ma sens przy dużych plikach z serwera, który ogranicza prędkość
  pojedynczego połączenia.

## Integracja z innymi programami serwera

- **ffprobe9 i ffprobe:** kontrola każdego wyniku, czyli czasu, obecności obrazu i dźwięku oraz kodeków.
  Pliki MPEG-TS sprawdzaj wyłącznie `ffprobe9`, bo `ffprobe` 7 kończy się na nich kodem 139.
- **ffmpeg-9:** dalsza obróbka, np. normalizacja, skalowanie i wypalanie napisów (`drawtext` jest tylko
  w wersji 9).
- **mkvtoolnix:** dokładanie własnych ścieżek, np. polskiego SRT z whisperx, do pobranego pliku.
  `mkvmerge -o wynik.mkv wsub.webm napisy.en.srt` dało plik z vp9, opus, osadzonym webvtt
  i dodanym subrip.
- **whisperx:** transkrypcja pliku z przepisu 8. **auto-editor:** wycinanie ciszy z nagrań mowy.
  **python-wideo** (PySceneDetect): wykrywanie cięć w pobranym materiale.
- **exiftool:** odczyt i porządkowanie tagów po `--embed-metadata`.
- **jq, duckdb:** raporty z `*.info.json` (przepis 14).
- **parallel** (skill `shell-potoki-rownolegle`): równoległość tylko między różnymi serwisami. Przy
  jednym serwisie lepszy jest jeden proces z `-a` i `-t sleep`.
- **tmux:** długie pobrania i transmisje uruchamiaj w sesji tmux z `--newline` i logiem
  (`yt-dlp … 2>&1 | tee pobieranie.log`), bo narzędzia sesji mają limity czasu.

## Wydajność

- Start procesu to 0,54 s i około 85 MB zapisu. Przy wielu adresach używaj jednego procesu z `-a`.
- Do samych metadanych (`--print`, `-J`) nie trzeba pobierać materiału. Zapytanie trwa około 1,3 s
  na adres.
- `-N 4` przyspiesza tylko materiały dzielone na fragmenty (HLS/DASH). Na pojedynczy plik HTTP nie
  wpływa.
- Remux i łączenie kopiują strumienie i trwają ułamki sekundy. `--recode-video` i
  `--force-keyframes-at-cuts` kodują i obciążają CPU: 3,35 s dla 33 s w rozdzielczości 426x236.
  Czas rośnie z rozdzielczością i długością nagrania.
- Przy długich zadaniach ogranicz obciążenie serwera: `nice -n 19 ionice -c3 yt-dlp …`.
- `--limit-rate` i `-t sleep` zmniejszają ryzyko blokady po stronie serwisu przy dłuższych listach.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Sign in to confirm you’re not a bot` | YouTube blokuje anonimowe zapytania z serwera | `--cookies ~/.sekrety/…txt` (przepis 16) |
| `The web client only works when logged-in` | Vimeo wymaga logowania | ciasteczka albo `--netrc-cmd`; przykład z rejestru bez nich nie działa |
| `Unsupported API client "ios" requested` | złe `--extractor-args` | dla Vimeo tylko `android` albo `web` |
| `ERROR: ffmpeg exited with code -11` | `--download-sections` z ffmpeg 7 (awaria przy nazwie hosta) | `--ffmpeg-location /danaco-nexus/danaco-programs/wideo/ffmpeg-9/program/bin` |
| `ERROR: Expecting value: line 1 column 1 (char 0)` po HLS, plik to MPEG-TS | `ffprobe` 7 kończy się awarią na MPEG-TS | ffmpeg 9 w konfiguracji projektu |
| `ERROR: Postprocessing: Conversion failed!`, pusty `.mp4` | remux kodeków, których MP4 nie przyjmuje (theora/vorbis) | `--recode-video mp4` albo `-t mkv`; usuń plik 0 B |
| niemy plik po `-f 'A+B'` | oba formaty mają obraz, więc B jest odrzucany | `bv*+ba/b`, sprawdź `-F` |
| brak MP4 mimo `--merge-output-format mp4` | wybrany jeden format, nie było łączenia | przepis 6 |
| `does not pass filter (…), skipping` | `--match-filters` | popraw warunek; kod 0 |
| `has already been recorded in the archive` | wpis w `--download-archive` | usuń linię `ekstraktor id` z archiwum |
| `There are no video thumbnails to download` | serwis nie ma miniatury | ostrzeżenie informacyjne |
| `-P` bez efektu | `-o` z bezwzględną ścieżką | ścieżka w `-P home:`, a w `-o` sama nazwa |
| `exe versions: ffmpeg 7.0.2` albo `8.0.1` mimo `yt-dlp.conf` w projekcie | `-P home:` w wierszu poleceń, start z innego katalogu albo PATH bez `/danaco-nexus/danaco-programs/bin` na początku | uruchamiaj z katalogu projektu bez `-P home:` albo dodaj `--config-locations /ścieżka/yt-dlp.conf` |
| opcje, których nie podano | `yt-dlp.conf` w bieżącym katalogu | `-v` pokazuje `Home config`; `--ignore-config` |
| katalogi `_MEI*` w `~/tmp` | sesja ze starym `TMPDIR` | `export TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp` |
| kod 101 | `--max-downloads` albo `--break-on-existing` | to nie błąd; skrypty powinny traktować 101 jako sukces |
| kod 2 | nieznana opcja | `yt-dlp --help \| grep -- '--nazwa'` |
| `Failed to resolve '…' ([Errno -2] Name or service not known)` | błędna domena albo DNS | `curl -sI URL`; zmiennych proxy na serwerze nie ma |
| `HTTP Error 403: Forbidden` (w testach nie wystąpił) | serwis odrzuca klienta HTTP | `--impersonate chrome` (na serwerze działa, np. z Commons), ciasteczka, `-t sleep` |

## Checklista

- [ ] Wiadomo, że jest prawo do materiału (własny kanał, zgoda klienta, licencja w `info.json`).
- [ ] `TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp` jest ustawione, a w katalogu projektu leży `yt-dlp.conf`
  z ffmpeg 9, `-P temp:` i archiwum.
- [ ] Przed pobraniem sprawdzono `--print` i `-F`: czas, kodeki, czy format ma dźwięk.
- [ ] Selektor `-f` i `-S` wybiera to, czego potrzeba. Kontener docelowy to recode albo mkv, jeśli
  kodeki nie pasują do MP4.
- [ ] Wynik sprawdzono przez `ffprobe9`: czas, strumienie, napisy.
- [ ] Ciasteczka leżą w `~/.sekrety/` z prawami 0600, poza repozytorium, i nigdy nie są wypisywane.
- [ ] Skrypty obsługują kody 0, 1 i 101 oraz czytają kod przez `${PIPESTATUS[0]}`.
- [ ] Po pracy w `$TMPDIR` nie zostały katalogi `_MEI*`, pusty `yt-dlp-czesci` ani pliki `.part`.

## Ścieżka nauki

1. **Podstawy:** `--print`, `-F`, `-f worst`, `-o` z prostym szablonem (przepisy 2–4).
2. **Formaty:** składnia `-f` i `-S`, pułapka `A+B`, remux a recode (przepisy 5–6).
3. **Dźwięk i napisy:** `-x`, `--postprocessor-args`, `--write-subs`, `--convert-subs`, `--embed-subs`
   (przepisy 7–9).
4. **Konfiguracja projektu:** `yt-dlp.conf`, `-P home:/temp:`, `--restrict-filenames`, rola ffmpeg 9
   (przepis 1).
5. **Praca wsadowa:** `-a`, archiwum, `--match-filters`, `--print-to-file`, `--exec`, kody wyjścia
   (przepisy 12–13).
6. **Zaawansowane:** wycinki, manifesty HLS/DASH, `-N`, zewnętrzny program pobierający, metadane
   (przepisy 10–11, 14–15, 17).
7. **Logowanie:** ciasteczka i `--netrc-cmd`, `--impersonate`, `--extractor-args` (przepis 16).
   Diagnostyka przez `-v` i `--print-traffic`.

## Licencja

Kod yt-dlp jest wydany na licencji **Unlicense** (domena publiczna). Binarka PyInstaller zawiera
komponenty na innych licencjach, wymienione w dołączonym `THIRD_PARTY_LICENSES.txt` (4693 linie,
widoczny w `$TMPDIR/_MEI…/` w czasie działania). Są wśród nich GNU Readline (GPL-3.0-or-later),
mutagen (GPL-2.0-or-later), libidn2 i libunistring (LGPL-3.0-or-later), certifi (MPL-2.0), curl_cffi
i brotli (MIT) oraz requests (Apache-2.0). Przy pracy wewnętrznej nie ma to znaczenia. Przy
przekazywaniu binarki dalej obowiązują warunki GPL. **Pobierany materiał podlega własnym prawom autorskim** niezależnie od licencji
programu. Przed użyciem w projekcie sprawdź uprawnienie: własny kanał, pisemna zgoda klienta albo jawna
licencja, jak CC BY 3.0 materiału testowego (pole `license` w `info.json`). Przy licencji CC BY podaj
autora (`uploader`) i źródło (`webpage_url`).
