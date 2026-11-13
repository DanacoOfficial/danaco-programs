---
name: musescore
description: "Składa, eksportuje i konwertuje partytury bez okna (MuseScore Studio 4.7.5 w trybie wsadowym przez xvfb-run -a): MusicXML, MXL, MSCZ i MIDI do PDF, PNG, SVG, MIDI, MP3, WAV, FLAC, OGG, MusicXML i wideo MP4 z kursorem, transpozycja, głosy jako osobne PDF, metadane partytury w JSON, jedna strona, wiele plików plikiem zadań -j. Używaj zawsze, gdy trzeba złożyć nuty z music21 albo innego edytora do PDF, zrobić odsłuch zapisu nutowego, transponować utwór, wyciągnąć partie dla muzyków, odczytać tytuł, instrumenty i takty albo zamienić MIDI na nuty. Skład tekstowy z kodu robi lilypond, generowanie nut music21 w python-dzwiek, inne brzmienie MIDI fluidsynth."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0513
  program: musescore
  dziedzina: dzwiek
  plik: SKILL.md
  wersja-programu: "4.7.5"
---

# MuseScore Studio 4.7.5 — skład, eksport i konwersja partytur bez okna

`musescore` uruchamia pełny MuseScore Studio 4.7.5 (Portable AppImage) w trybie konwertera. Program
wczytuje MusicXML (`.musicxml`, `.xml`, `.mxl`), natywne MSCZ/MSCX i MIDI. Eksportuje do PDF, PNG, SVG,
MIDI, MP3, WAV, FLAC, OGG, MusicXML, MSCZ, a nawet do wideo MP4 z kursorem odtwarzania. Skład i dźwięk
pochodzą z tego samego silnika co w edytorze. Tryb wsadowy obejmuje też pliki zadań (`-j`),
transpozycję, metadane w JSON, osobne PDF głosów i eksport pojedynczej strony.

Na serwerze bez ekranu **każde uruchomienie programu, łącznie z `-v`, wymaga `xvfb-run -a`**. W
skryptach wstawiaj też `timeout` między `xvfb-run -a` a `musescore`, bo uszkodzony plik wejściowy
zawiesza program (przepis 6).

Wszystkie wyniki w tym skillu sprawdzono 29.09.2026 na serwerze Danaco (`danaco-nexus`) w
`$TMPDIR/rozb/ms*`. Plik testowy `kanon.musicxml` powstał w przepisie 1: tytuł „Kanon Danaco”, partie
Flet i Fortepian, 3 takty.

## Do czego służy i kiedy sięgać

- MusicXML z generatora (music21) albo z innego edytora do PDF do druku oraz PNG/SVG na stronę WWW
  i do dokumentów;
- szybki odsłuch zapisu nutowego (MP3, WAV, FLAC, OGG) wbudowanym bankiem brzmień;
- transpozycja utworu do innej tonacji, na przykład pod skalę wokalisty albo instrument transponujący;
- głosy (partie) jako osobne PDF dla muzyków;
- metadane partytury w JSON do katalogów i skryptów: tytuł, partie, instrumenty, takty, tonacja,
  czas trwania;
- wideo z przewijaną partyturą i dźwiękiem do materiałów edukacyjnych;
- MSCZ do dalszej ręcznej edycji przez człowieka w MuseScore;
- import MIDI do zapisu nutowego, na przykład nagrania z klawiatury albo wyniku generatora.

## Czym różni się od podobnych narzędzi na serwerze

| Potrzeba | Narzędzie | Różnica |
|---|---|---|
| partytura jako tekst w gicie, skład z kodu | `lilypond` (skill) | LilyPond składa z `.ly`, a MuseScore działa na XML i MSCZ. `musicxml2ly` przenosi nuty między nimi (`references/przepisy-zaawansowane.md`, przepis 14) |
| generowanie i analiza nut w Pythonie | `music21` w `python-dzwiek` | tworzy MusicXML, a MuseScore go składa i renderuje (przepis 1) |
| brzmienie z wybranego SoundFontu | `fluidsynth` na MIDI z MuseScore | MuseScore gra tylko wbudowanym `MS Basic.sf3` (`references/przepisy-zaawansowane.md`, przepis 13) |
| muzyka z opisu słownego (AI) | `acestep-cpp`, `ace-step` | dają nagranie audio bez zapisu nutowego |
| interaktywna edycja | GUI MuseScore na stacji roboczej | na serwerze działa tylko tryb wsadowy |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/musescore` → `/danaco-nexus/danaco-programs/audio/muzyka/musescore/program/app/AppRun` (skrypt powłoki rozpakowanego AppImage) |
| Program | `…/program/app/bin/mscore4portable` (146 MB, właściciel root); `--help`, `man` i podobne obsługuje `bin/portable-utils` |
| Wersja | `xvfb-run -a musescore -v`: `MuseScore4 4.7.5`; `--long-version`: `Version 4.7.5; Build 3654226`; PDF: `Producer: Qt 6.10.2` |
| Bank dźwięku | `…/app/share/mscore4portable-4.7/sound/MS Basic.sf3` (51 MB) |
| Wirtualny ekran | `/usr/bin/xvfb-run`, `/usr/bin/Xvfb` |
| Rejestr | `/danaco-nexus/danaco-programs/catalog/registry/audio.json`, status „dziala”, próba `xvfb-run -a musescore --version` |

Podpoleceń nakładki AppImage `install`, `update` i `remove` nie używaj: program jest zainstalowany
centralnie, a jego katalog należy do roota. `musescore man` wyświetla podręcznik i działa bez
`xvfb-run`.

### Dlaczego `xvfb-run -a`

| Wariant | Wynik |
|---|---|
| `musescore -o bez-x.pdf kanon.musicxml` | `qt.qpa.xcb: could not connect to display` → `no Qt platform plugin could be initialized`, kod **134**, brak pliku |
| `musescore -v` bez ekranu | kod 134 |
| `QT_QPA_PLATFORM=offscreen musescore …` | kod 134, skrypt uruchamiający nie przekazuje tej zmiennej |
| `musescore -platform offscreen -o pl.pdf …` | `Option: -o multiple input files specified; processing only the first one`, kod 1, brak pliku |
| `musescore --help` bez ekranu | tylko nagłówek z wersją, lista urywa się na „Ordinary MuseScore options:” |
| `xvfb-run -a musescore …` | działa |

`xvfb-run -a` uruchamia na czas polecenia niewidoczny serwer X na wolnym numerze ekranu. Cztery
równoległe konwersje z osobnymi `xvfb-run -a` zakończyły się poprawnie. Przy każdym starcie skrypt
uruchamiający wypisuje na **stderr** cztery ścieżki bibliotek (`libjack.so.0`, `libnss3.so`,
`libOpenGL.so.0`, `libpipewire-0.3.so.0`). To nie są błędy. Stdout zostaje czysty, więc JSON z opcji
`--score-*` można od razu przekazać do `jq`, o ile nie łączysz strumieni przez `2>&1`.

### Podręcznik jest częściowo nieaktualny

`musescore man` opisuje też MuseScore 3. Te twierdzenia sprawdzono i dla 4.7.5 okazały się **nieprawdziwe**:

- „domyślnie 360 DPI” dla PNG: strona A4 wyszła 9924x14028 px, czyli około 1200 DPI;
- `-P` „dołącza głosy do PDF”: przy MusicXML bez zdefiniowanych głosów kod 0 i **brak jakiegokolwiek pliku**;
- rozszerzenia `metajson` i `mlog`: brak pliku, kod 30 albo 5 (metadane daje `--score-meta`);
- przykład `"transposeInterval": 12`: to kwarta zwiększona, a nie oktawa (`references/przepisy-zaawansowane.md`, przepis 6);
- ścieżki `MuseScore3.ini` i `MuseScore3/`: w 4.7 to `MuseScore4.ini` i `MuseScore4/`.

Wiarygodne pozostają opis formatu pliku zadań `-j` i lista zmiennych środowiska.

## Pliki tymczasowe, ustawienia i logi

- Wyniki trafiają tam, gdzie wskazuje `-o` albo `out` w pliku zadań. Ścieżki względne liczą się od
  bieżącego katalogu.
- `xvfb-run` zakłada katalog `xvfb-run.XXXXXX` przez `mktemp -t`, czyli w `$TMPDIR`, i usuwa go po
  zakończeniu programu. Przy `xvfb-run -a timeout 20 musescore …` przerwanie po 20 s dało kod 124 i nie
  zostawiło ani katalogu, ani procesów. `timeout 20 xvfb-run -a musescore …` też zakończył `Xvfb` i
  MuseScore (sygnał trafia do całej grupy procesów), ale katalog `xvfb-run.*` został. Pozostałe katalogi
  usuwa `systemd-tmpfiles` po 2 dniach.
- Osierocony `Xvfb` (rodzic 1, argument `-auth …/xvfb-run.XXXXXX/Xauthority`) zostaje, gdy `xvfb-run`
  wypisze `xvfb-run: error: problem while cleaning up temporary directory` i zwróci kod 5. Jego funkcja
  `clean_up` kończy się wtedy `exit 5` przed `kill $XVFBPID`. Zdarzyło się to trzy razy przy
  nieobsługiwanych rozszerzeniach `.mlog` i `.metajson`. Po takim komunikacie znajdź proces przez
  `ps -eo pid,ppid,etimes,args | grep '[X]vfb'` i zakończ `kill PID`. Kończ tylko procesy, które sam
  uruchomiłeś (pasujący czas startu), bo z konta i `$TMPDIR` korzystają też inne sesje. Nie ruszaj
  `/usr/bin/Xvfb :99` z `/etc/danaco/xvfb`, bo to wspólny ekran serwera.
- Uruchamiaj z `TMPDIR=/danaco-nexus/danaco-cache/accounts/$USER/tmp`, a nie ze starym `TMPDIR`.
- Ustawienia są w `~/.config/MuseScore/MuseScore4.ini` (istniejący, zapisywalny plik). Zawiera
  `ffmpegLibsDir=/usr/lib/x86_64-linux-gnu`. Log eksportu wideo potwierdza, że stamtąd ładuje się FFmpeg
  (`FFmpegLibHandler::loadLib | FFmpeg loaded: …libavcodec.so.62`), więc nie usuwaj tej linii.
- `-F` przywraca wszystkie ustawienia fabryczne, a `-R` tylko preferencje (skróty i rozszerzenia
  zostają). Oba zmieniają zapisane ustawienia, więc po ich użyciu sprawdź, czy linia `ffmpegLibsDir`
  nadal jest w pliku.
- Dane i logi są w `~/.local/share/MuseScore/MuseScore4/` (przez dowiązanie w
  `/danaco-nexus/danaco-cache/accounts/$USER/local/share`). Każde uruchomienie zapisuje `logs/MuseScore_RRMMDD_GGMMSS.log`:
  po dniu testów było ich 79 (1 MB). Log wymienia każdą konwersję
  (`ConverterController::convertFile | in: …, out: …`), a poprawny przebieg kończy się wierszem
  `Goodbye!! code: 0`.
- Wpisy `crash handler not exists` i `failed scan files … ~/Documents/MuseScore4/Plugins` w logu są
  stałe i nieszkodliwe. Katalogu `~/Documents` nie zakładaj, bo `~` jest zamknięty do zapisu.
- Próby rób w `$TMPDIR`, a gotowe partytury zapisuj w katalogu projektu.

## Formaty wyjścia (format według rozszerzenia w `-o`)

| Rozszerzenie | Wynik dla `kanon.musicxml` (3 takty, 2 partie) |
|---|---|
| `.pdf` | 18 751 B, A4, 1 strona, tytuł w metadanych |
| `.png` | `wynik-1.png` (numer strony w nazwie), bez `-r` 9924x14028 px |
| `.svg` | `wynik-1.svg`, 46 437 B |
| `.mid` / `.midi` | 368 B |
| `.mp3` | 128 kb/s (zmiana przez `-b`), 44,1 kHz stereo, 9,06 s |
| `.wav` | **32-bit float** (`pcm_f32le`), 44,1 kHz, 3,17 MB na 9 s |
| `.flac` | 16 bit, 44,1 kHz, 440 KB |
| `.ogg` | kodek **Opus**, 48 kHz, około 129 kb/s |
| `.mscz` / `.mscx` | natywny zapis (ZIP z `.mscx`, `score_style.mss` i miniaturą) albo sam XML |
| `.musicxml` / `.xml` / `.mxl` | MusicXML (12 647 B) albo spakowany MXL (2 246 B) |
| `.mpos` / `.spos` | XML z pozycjami taktów i segmentów na stronie, do synchronizacji podświetlania z dźwiękiem |
| `.mp4` z `--score-video` | wideo H.264 i AAC (`references/przepisy-zaawansowane.md`, przepis 12) |
| `.metajson`, `.mlog` | nie działa: brak pliku, w logu `Goodbye!! code: 1310`, kod wyjścia 30 albo 5 |

## Przegląd opcji

Pełną listę pokazuje `xvfb-run -a musescore --help`.

### Eksport

| Opcja | Działanie |
|---|---|
| `-o, --export-to PLIK` | eksport do formatu według rozszerzenia; jedno `-o` na uruchomienie |
| `-j, --job PLIK.json` | wiele wejść i wyjść w jednym procesie (przepisy 4–5) |
| `-r, --image-resolution DPI` | rozdzielczość PNG |
| `-T, --trim-image MARGINES` | przycięcie PNG/SVG do nut z marginesem w pikselach (SVG tylko dla partytur jednostronicowych) |
| `--page N` | tylko strona N, numerowana od 1; SVG, PNG, PDF, MSCZ (`references/przepisy-zaawansowane.md`, przepis 9) |
| `-b, --bitrate KBPS` | bitrate MP3 (`-b 192` dało 192 kb/s) |
| `--sound-profile "MuseScore Basic"` | profil brzmienia; `"MuseSounds"` jest przyjmowany, ale MuseSounds nie jest zainstalowany i wynik jest identyczny bajt w bajt |
| `--transpose JSON` | transpozycja przed eksportem `-o` (`references/przepisy-zaawansowane.md`, przepis 6) |
| `--unroll-repeats` | rozpisanie powtórzeń, np. przed eksportem MIDI |
| `-S, --style PLIK.mss` | styl: format strony, marginesy, wielkość nut (`references/przepisy-zaawansowane.md`, przepis 10) |
| `-M, --midi-operations PLIK` | plik ustawień importu MIDI |
| `-P, --export-score-parts` | partytura z głosami w PDF; przy braku zdefiniowanych głosów nie tworzy pliku |
| `-f, --force` | pomija ostrzeżenia o uszkodzonym pliku albo pliku ze złej wersji; nie pomaga przy uszkodzonym XML (przepis 6) |
| `--musicxml-use-default-font` | czcionka domyślna (Edwin) zamiast czcionek z importowanego MusicXML |
| `--musicxml-infer-text-type` | rozpoznawanie rodzaju tekstu (tytuł, kompozytor) z treści |
| `--gp-linked`, `--gp-experimental` | import Guitar Pro: pięciolinia sprzężona z tabulaturą, funkcje eksperymentalne |

### Dane w JSON na stdout

| Opcja | Zawartość (sprawdzona) |
|---|---|
| `--score-meta` | `{"metadata": {...}}`: `title`, `composer`, `measures`, `duration` (s), `keysig`, `timesig`, `pages`, `pageFormat` (mm), `parts[]` z `name`, `instrumentId`, `program` |
| `--score-parts-pdf` | `parts` (nazwy), `partsBin` (PDF głosów w base64), `score`, `scoreBin`, `scoreFullBin` (partytura z głosami), `scoreFullPostfix` |
| `--score-parts` | `parts`, `partsBin` z MSCZ każdego głosu w base64; plików na dysku nie zapisuje, choć tak twierdzi pomoc |
| `--score-transpose JSON` | `mscz` i `pdf` po transpozycji, w base64 |
| `--score-media` | `pdf`, `pngs[]`, `svgs[]`, `midi`, `mxml`, `metadata`, `mposXML`, `sposXML`, `devinfo` (bez MP3); 1,19 MB dla jednej strony |
| `--score-elements` | tablica partii: `partId`, `instrumentId`, `elements[]` z `type`, `name`, `measureIdx`, `beat`, `staffIdx`, `voiceIdx` |

### Wideo i rzadziej potrzebne opcje

- `--score-video` z `-o plik.mp4`: `--resolution` (2160p, 1440p, 1080p, 720p, 480p, 360p), `--fps`
  (60, 30, 24), `--ls` i `--ts` (pauza na początku i końcu, domyślnie 3 s), `--no-audio`.
- `--highlight-config`, `--tracks-diff`, `--source-update`, `--region` (fragment do osobnego MSCZ;
  pomoc nie opisuje formatu argumentu), `--template-mode`, `-t` (tryb testowy), `-d` (debug),
  `-D DPI` (rozdzielczość monitora), `--migration`, opcje `--diagnostic-*` i `--test-case*`, rejestracja
  wtyczek audio. W typowej pracy wsadowej nie są potrzebne.

## Kody wyjścia

| Kod | Znaczenie |
|---|---|
| 0 | zakończono bez błędu, **co nie oznacza, że plik powstał** (`-P`, nieprawidłowe `--page`, pominięte głosy w `-j`) |
| 1 | błąd argumentów, np. `-platform offscreen` |
| 5 | błąd sprzątania `xvfb-run` („problem while cleaning up temporary directory”); `Xvfb` zostaje uruchomiony, zakończ go |
| 30 | błąd MuseScore: kod wewnętrzny 1310 (z logu) obcięty do 8 bitów, np. przy rozszerzeniu `.mlog` albo `.metajson` |
| 124 | przerwane przez `timeout`, najczęściej przy uszkodzonym pliku wejściowym (przepis 6) |
| 134 | SIGABRT: brak ekranu, czyli uruchomienie bez `xvfb-run -a` |
| 139 | SIGSEGV: eksport audio w pliku zadań nie jako pierwszy (przepis 5) |

## Przepisy krok po kroku

Na początku: `. /danaco-nexus/danaco-programs/catalog/paths.sh`, praca w `$TMPDIR`.

### 1. Nuty z Pythona: music21 → MusicXML → PDF

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/kanon.py" kanon.musicxml 'Kanon Danaco'
xvfb-run -a timeout 120 musescore -o wynik.pdf kanon.musicxml 2>/dev/null
pdfinfo wynik.pdf | grep -E 'Title|Pages'
# oczekiwane: Title:           Kanon Danaco
# oczekiwane: Pages:           1
# limit: 300
```

Wynik: 0,89 s, 247 MB RAM, `Title: Kanon Danaco`, `Pages: 1`, `Page size: 595 x 842 pts (A4)`.
Ćwierćnuty z kropką w partii fortepianu MuseScore sam rozpisał na nuty połączone łukami przez kreski
taktowe. Tytuł z polskimi znakami („Etiuda długa”) przechodzi poprawnie do PDF i na stronę.

### 2. PNG i SVG: rozdzielczość, przycięcie, numery stron

```bash
xvfb-run -a musescore -o wynik.png kanon.musicxml             # wynik-1.png, 9924x14028, 5,67 s, 1,33 GB RAM
xvfb-run -a musescore -r 100 -T 10 -o maly.png kanon.musicxml   # maly-1.png, 711x243, 21 875 B, 1,2 s
xvfb-run -a musescore -o wynik.svg kanon.musicxml             # wynik-1.svg
```

Bez `-r` strona A4 renderuje się w około 1200 DPI, co zajmuje 1,33 GB RAM i ponad 5 s. `-r 100 -T 10`
daje podgląd przycięty do samych nut z marginesem 10 px, dobry do WWW i dokumentów. Do druku lepszy jest
PDF albo SVG. Dla PNG `-r 300` wystarcza nawet do dużego wydruku. Każda strona to osobny plik
`nazwa-N.png`, więc wyniki zbieraj wzorcem `nazwa-*.png`.

### 3. Odsłuch i formaty audio

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/kanon.py" kanon.musicxml
xvfb-run -a timeout 120 musescore -b 192 -o odsluch.mp3 kanon.musicxml 2>/dev/null
ffprobe -v error -show_entries stream=bit_rate,sample_rate -of csv=p=0 odsluch.mp3
xvfb-run -a timeout 120 musescore -o odsluch.wav kanon.musicxml 2>/dev/null
ffprobe -v error -show_entries stream=codec_name -of csv=p=0 odsluch.wav
# oczekiwane: 44100,192000
# oczekiwane: pcm_f32le
# limit: 300
```

Domyślnie MP3 ma 128 kb/s (`-b` zmienia). WAV jest 32-bitowy zmiennoprzecinkowy. Większość programów go czyta, ale dla narzędzi oczekujących
16 bitów przekonwertuj go `ffmpeg`. Do dalszej obróbki (miks w `python-dzwiek`) bierz WAV albo FLAC,
bo są bezstratne. Nagranie trwa 9 s przy 6 s nut: MuseScore dodaje 3 s na wybrzmienie (log wideo podaje
`totalPlayTime: 9 sec`).

### 4. Wiele partytur jednym procesem: plik zadań `-j`

```bash
ls *.musicxml | jq -R -s 'split("\n") | map(select(length > 0)) | map({in: ., out: [sub("\\.musicxml$"; ".pdf"), sub("\\.musicxml$"; ".mid")]})' > zadanie.json
xvfb-run -a timeout 600 musescore -j zadanie.json 2>/dev/null
ls *.pdf *.mid | wc -l
```

Osiem partytur dało 16 plików (PDF i MIDI) w 1,03 s. Pętla z osobnym `xvfb-run` dla każdego pliku
potrzebowała 7,35 s na samo 8 PDF. Pole `out` przyjmuje jedną nazwę albo listę nazw. Element listy
w postaci pary `["przedrostek-", ".pdf"]` zapisuje głosy zdefiniowane w partyturze. Gdy partytura nie ma
głosów, para jest pomijana bez ostrzeżenia (sprawdzone na `kanon.musicxml`). Opcjonalne pole
`"transpose"` przyjmuje ten sam obiekt co `--transpose`: zadanie z `targetKey: 1` dało wersję w G-dur.

### 5. Audio w pliku zadań: jedno, zawsze pierwsze

| Zadanie | Kod | Powstało |
|---|---|---|
| `[{"in": "kanon.musicxml", "out": ["j2.pdf", "j2.mp3"]}]` | **139** | tylko `j2.pdf` |
| `[{"in": "kanon.musicxml", "out": ["j4.pdf", "j4.wav"]}]` | **139** | tylko `j4.pdf` |
| `[{"in": "kanon.musicxml", "out": ["j5.mp3", "j5.pdf"]}, {"in": "drugi.musicxml", "out": "j5-drugi.mp3"}]` | **139** | `j5.mp3`, `j5.pdf` |
| `[{"in": "kanon.musicxml", "out": "j3.mp3"}, {"in": "drugi.musicxml", "out": "j3-drugi.pdf"}]` | 0 | oba pliki |

Proces wykonuje poprawnie **tylko jeden eksport audio (MP3, WAV i inne) i tylko wtedy, gdy jest to jego
pierwszy eksport**. W logu nieudanego przebiegu ostatni wiersz to
`SynthResolver::resolveSynth | invalid audio source params for trackId: 0`, bez `Goodbye`. Audio dla
wielu plików rób osobnymi wywołaniami:

```bash
for f in *.musicxml; do
  xvfb-run -a timeout 120 musescore -o "${f%.musicxml}.mp3" "$f" 2>/dev/null || echo "BŁĄD $?: $f"
done
```

### 6. Kontrola wejścia i metadane w JSON

```bash przepis
python-dzwiek "$SKILL_DIR/scripts/kanon.py" kanon.musicxml
head -c 600 kanon.musicxml > uciety.musicxml
xmllint --noout uciety.musicxml 2>/dev/null || echo "uszkodzony XML"
xvfb-run -a timeout 120 musescore --score-meta kanon.musicxml 2>/dev/null | jq -c '.metadata | {title, measures, timesig}'
# oczekiwane: uszkodzony XML
# oczekiwane: {"title":"Kanon Danaco","measures":3,"timesig":"4/4"}
# limit: 300
```

**Uszkodzony MusicXML zawiesza MuseScore bez końca**, także z `-f`. Obcięty plik testowy wisiał ponad
400 s. W logu było okno pytania, którego nikt nie może kliknąć: `45 error(s) found, import may be
incomplete. Do you want to try to load this file anyway?`. `xmllint --noout` wykrył błąd od razu
(`parser error : expected '>'`, kod 4), więc sprawdzaj nim obce pliki przed konwersją. `timeout`
wstawiaj między `xvfb-run -a` a `musescore`: wtedy przerwany przebieg kończy się kodem 124 i nie
zostawia procesów ani katalogów tymczasowych. Kod 0 też nie wystarcza (tabela kodów wyjścia). Sprawdzaj istnienie i rozmiar pliku, liczbę stron, czas trwania
audio, a przy wątpliwościach koniec najnowszego logu (`Goodbye!! code: 0`).

## Integracja z innymi programami serwera

- **music21 (`python-dzwiek`):** generowanie i analiza nut, a MuseScore składa i renderuje (przepis 1; `references/przepisy-zaawansowane.md`, przepis 14).
- **lilypond:** `musicxml2ly` dla składu tekstowego (`references/przepisy-zaawansowane.md`, przepis 14).
- **fluidsynth:** inne SoundFonty dla MIDI (`references/przepisy-zaawansowane.md`, przepis 13).
- **ffmpeg i ffprobe:** zmiana formatu i kontrola audio i wideo. MP4 z `--score-video` przytniesz lub
  przeskalujesz jak każde wideo.
- **pdfinfo, pdftotext, mutool, qpdf:** kontrola PDF, łączenie głosów w śpiewnik (`references/przepisy-zaawansowane.md`, przepis 8).
- **jq i xmllint:** metadane, generowanie plików zadań, kontrola wejścia (przepisy 4, 6).
- **magick, pngquant, oxipng:** miniatury i zmniejszanie PNG z eksportu `-r`.

## Wydajność

| Operacja | Czas | Szczyt RAM |
|---|---|---|
| PDF, MIDI, SVG, MSCZ (pojedyncze wywołanie) | 0,85–0,96 s | ok. 246 MB |
| PNG bez `-r` | 5,67 s | 1,33 GB |
| PNG `-r 100 -T 10` | 1,2 s | — |
| MP3 / WAV | 3,38 s / 3,10 s | 436 / 433 MB |
| `-j`: 8 partytur, 16 plików | 1,03 s | — |
| pętla: 8 PDF | 7,35 s | — |
| wideo 360p bez dźwięku / z dźwiękiem (pod `nice`) | 1,84 s / 13,3 s | 565 / 604 MB |

- Start Qt i Xvfb kosztuje prawie cały czas pojedynczej konwersji. Przy wielu plikach generuj plik
  zadań (przepis 4), a audio rób osobno (przepis 5).
- Zawsze podawaj `-r` przy PNG.
- Kilka równoległych `xvfb-run -a` działa (sprawdzono cztery). Pod `nice -n 19` przy obciążeniu
  serwera około 68 te same eksporty trwały 3–13 s.

## Bezpieczeństwo i obce pliki

- Plik zadań może wskazać wtyczkę QML (`"plugin"`), która wykona się przed eksportem. Uruchamiaj tylko
  własne pliki zadań.
- Obce partytury sprawdzaj `xmllint` i uruchamiaj z `timeout` (przepis 6).
- PDF z MuseScore nie zawiera ścieżek z dysku ani linków do plików, w przeciwieństwie do LilyPond
  z linkami `textedit`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `could not connect to display`, kod 134 | brak ekranu | `xvfb-run -a musescore …` |
| `-o multiple input files specified`, kod 1 | dodatkowa flaga, np. `-platform offscreen` | tylko `xvfb-run -a` i poprawne argumenty |
| proces wisi bez końca, brak pliku | uszkodzony XML, program czeka na okno pytania | `xmllint --noout`, `xvfb-run -a timeout 120 musescore …` |
| brak `wynik.png` | numer strony w nazwie | szukaj `wynik-*.png` |
| PNG 9924x14028 i 1,3 GB RAM | domyślne około 1200 DPI | `-r 100…300`, `-T 10` |
| kod 139 przy `-j` | audio nie jako pierwszy eksport procesu | audio osobno albo jako pierwsze (przepis 5) |
| `-P`: kod 0 i brak pliku | brak zdefiniowanych głosów | `--score-parts-pdf` (`references/przepisy-zaawansowane.md`, przepis 8) |
| pełny PDF mimo `--page` | numer 0 albo zły format argumentu | `--page N`, liczone od 1 |
| `jq: parse error` | stderr dołączony do stdout (`2>&1`) | `2>/dev/null` albo `2>plik` |
| WAV odrzucany przez inne narzędzie | WAV 32-bit float | `ffmpeg -i x.wav -c:a pcm_s16le y.wav` |
| MIDI po imporcie ma dziwny rytm | kwantyzacja nagrania | przejrzyj PNG, dobierz `-M`, popraw w music21 |
| katalogi `xvfb-run.*` w `$TMPDIR` | `timeout` przed `xvfb-run` | `xvfb-run -a timeout N musescore …`; katalogi usunie `systemd-tmpfiles` |
| `problem while cleaning up temporary directory`, kod 5 | `xvfb-run` wyszedł przed zakończeniem `Xvfb` | znajdź osierocony `Xvfb` (`ps`) i zakończ `kill` |
| wideo nie powstaje, w logu brak `FFmpeg loaded` | brak linii `ffmpegLibsDir` (mogą ją usunąć `-F` i `-R`) | dopisz `ffmpegLibsDir=/usr/lib/x86_64-linux-gnu` w sekcji `[application]` |

## Checklista

- [ ] Każde wywołanie w postaci `xvfb-run -a timeout N musescore …`, `TMPDIR` ustawiony na `/danaco-nexus/danaco-cache/accounts/$USER/tmp`.
- [ ] Obce MusicXML sprawdzone `xmllint --noout`.
- [ ] PNG z `-r` (i `-T` na stronę), do druku PDF albo SVG.
- [ ] Wiele plików: `-j` bez audio. Audio osobno albo jako pierwszy i jedyny eksport procesu.
- [ ] Po eksporcie sprawdzone istnienie plików, `pdfinfo` (tytuł, strony), `ffprobe` dla audio.
- [ ] JSON z `--score-*` czytany bez `2>&1`.
- [ ] Głosy przez `--score-parts-pdf`, nie przez `-P`.
- [ ] Transpozycja sprawdzona przez `keysig` w `--score-meta` albo na podglądzie PNG.

## Ścieżka nauki

1. **Podstawy:** `xvfb-run -a`, eksport PDF, MIDI i MP3, kontrola wejścia i wyniku (przepisy 1, 3, 6).
2. **Obrazy i strony:** `-r`, `-T`, SVG, `--page` (przepis 2; `references/przepisy-zaawansowane.md`, przepis 9).
3. **Automatyzacja:** pliki `-j`, reguła audio, pętle z `timeout` i kody wyjścia (przepisy 4–5).
4. **Zmiany muzyczne:** transpozycja po tonacji i interwale, style `.mss`, `--unroll-repeats`
   (`references/przepisy-zaawansowane.md`, przepisy 6, 10).
5. **Dane i wydawnictwo:** `--score-meta`, głosy z `--score-parts-pdf`, śpiewnik przez `qpdf`
   (przepis 6; `references/przepisy-zaawansowane.md`, przepisy 7–8).
6. **Zaawansowane:** import MIDI z `-M`, wideo, inne SoundFonty, LilyPond i music21, praca na wnętrzu
   MSCZ (`references/przepisy-zaawansowane.md`, przepisy 11–15).

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| `scripts/kanon.py` | gdy potrzebny jest plik MusicXML do prób albo wzór budowy partytury w music21 (przepisy 1, 3, 6) |
| `references/przepisy-zaawansowane.md` | gdy zadanie to transpozycja, głosy jako osobne PDF, metadane, jedna strona, styl strony, import MIDI, wideo z kursorem, inny SoundFont, LilyPond albo wnętrze MSCZ |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `musescore` · danaco-id-0513 · plik `SKILL.md`
