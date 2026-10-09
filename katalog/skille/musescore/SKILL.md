---
name: musescore
description: "MuseScore Studio 4.7.5 w trybie wsadowym (bez okna, przez xvfb-run -a): konwersja i eksport partytur MusicXML/MXL, MSCZ i MIDI do PDF, PNG, SVG, MIDI, MP3, WAV, FLAC, OGG, MusicXML oraz wideo MP4 z kursorem. Używaj, gdy trzeba złożyć nuty z music21 lub innego edytora, zrobić odsłuch, transponować utwór do innej tonacji, wyciągnąć głosy (partie) do osobnych PDF, odczytać metadane partytury w JSON (tytuł, instrumenty, takty), wyeksportować jedną stronę albo przetworzyć wiele plików plikiem zadań -j. Opisuje pułapki: segfault przy audio w zadaniu, PNG w 1200 dpi, -P bez pliku, zawieszenie na uszkodzonym XML."
---

# MuseScore Studio 4.7.5 — skład, eksport i konwersja partytur bez okna

`musescore` uruchamia pełny MuseScore Studio 4.7.5 (Portable AppImage) w trybie konwertera. Program
wczytuje MusicXML (`.musicxml`, `.xml`, `.mxl`), natywne MSCZ/MSCX i MIDI. Eksportuje do PDF, PNG, SVG,
MIDI, MP3, WAV, FLAC, OGG, MusicXML, MSCZ, a nawet do wideo MP4 z kursorem odtwarzania. Skład i dźwięk
pochodzą z tego samego silnika co w edytorze. Tryb wsadowy obejmuje też pliki zadań (`-j`),
transpozycję, metadane w JSON, osobne PDF głosów i eksport pojedynczej strony.

Na serwerze bez ekranu **każde uruchomienie programu, łącznie z `-v`, wymaga `xvfb-run -a`**. W
skryptach wstawiaj też `timeout` między `xvfb-run -a` a `musescore`, bo uszkodzony plik wejściowy
zawiesza program (przepis 16).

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
| partytura jako tekst w gicie, skład z kodu | `lilypond` (skill) | LilyPond składa z `.ly`, a MuseScore działa na XML i MSCZ. `musicxml2ly` przenosi nuty między nimi (przepis 14) |
| generowanie i analiza nut w Pythonie | `music21` w `python-dzwiek` | tworzy MusicXML, a MuseScore go składa i renderuje (przepis 1) |
| brzmienie z wybranego SoundFontu | `fluidsynth` na MIDI z MuseScore | MuseScore gra tylko wbudowanym `MS Basic.sf3` (przepis 13) |
| muzyka z opisu słownego (AI) | `acestep-cpp`, `ace-step` | dają nagranie audio bez zapisu nutowego |
| interaktywna edycja | GUI MuseScore na stacji roboczej | na serwerze działa tylko tryb wsadowy |

## Instalacja i ścieżki na serwerze

| Element | Wartość |
|---|---|
| Polecenie | `/danaco-nexus/danaco-programs/bin/musescore` → `/danaco-nexus/danaco-programs/dzwiek/muzyka/musescore/program/app/AppRun` (skrypt powłoki rozpakowanego AppImage) |
| Program | `…/program/app/bin/mscore4portable` (146 MB, właściciel root); `--help`, `man` i podobne obsługuje `bin/portable-utils` |
| Wersja | `xvfb-run -a musescore -v`: `MuseScore4 4.7.5`; `--long-version`: `Version 4.7.5; Build 3654226`; PDF: `Producer: Qt 6.10.2` |
| Bank dźwięku | `…/app/share/mscore4portable-4.7/sound/MS Basic.sf3` (51 MB) |
| Wirtualny ekran | `/usr/bin/xvfb-run`, `/usr/bin/Xvfb` |
| Rejestr | `/danaco-nexus/danaco-programs/katalog/rejestr/dzwiek.json`, status „dziala”, próba `xvfb-run -a musescore --version` |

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
- przykład `"transposeInterval": 12`: to kwarta zwiększona, a nie oktawa (przepis 6);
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
  `/usr/bin/Xvfb :99` z `/etc/danaco/ekran`, bo to wspólny ekran serwera.
- Uruchamiaj z `TMPDIR=/danaco-nexus/danaco-cache/konta/$USER/tmp`, a nie ze starym `TMPDIR`.
- Ustawienia są w `~/.config/MuseScore/MuseScore4.ini` (istniejący, zapisywalny plik). Zawiera
  `ffmpegLibsDir=/usr/lib/x86_64-linux-gnu`. Log eksportu wideo potwierdza, że stamtąd ładuje się FFmpeg
  (`FFmpegLibHandler::loadLib | FFmpeg loaded: …libavcodec.so.62`), więc nie usuwaj tej linii.
- `-F` przywraca wszystkie ustawienia fabryczne, a `-R` tylko preferencje (skróty i rozszerzenia
  zostają). Oba zmieniają zapisane ustawienia, więc po ich użyciu sprawdź, czy linia `ffmpegLibsDir`
  nadal jest w pliku.
- Dane i logi są w `~/.local/share/MuseScore/MuseScore4/` (przez dowiązanie w
  `/danaco-nexus/danaco-cache/konta/$USER/local/share`). Każde uruchomienie zapisuje `logs/MuseScore_RRMMDD_GGMMSS.log`:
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
| `.mp4` z `--score-video` | wideo H.264 i AAC (przepis 12) |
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
| `--page N` | tylko strona N, numerowana od 1; SVG, PNG, PDF, MSCZ (przepis 9) |
| `-b, --bitrate KBPS` | bitrate MP3 (`-b 192` dało 192 kb/s) |
| `--sound-profile "MuseScore Basic"` | profil brzmienia; `"MuseSounds"` jest przyjmowany, ale MuseSounds nie jest zainstalowany i wynik jest identyczny bajt w bajt |
| `--transpose JSON` | transpozycja przed eksportem `-o` (przepis 6) |
| `--unroll-repeats` | rozpisanie powtórzeń, np. przed eksportem MIDI |
| `-S, --style PLIK.mss` | styl: format strony, marginesy, wielkość nut (przepis 10) |
| `-M, --midi-operations PLIK` | plik ustawień importu MIDI |
| `-P, --export-score-parts` | partytura z głosami w PDF; przy braku zdefiniowanych głosów nie tworzy pliku |
| `-f, --force` | pomija ostrzeżenia o uszkodzonym pliku albo pliku ze złej wersji; nie pomaga przy uszkodzonym XML (przepis 16) |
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
| 124 | przerwane przez `timeout`, najczęściej przy uszkodzonym pliku wejściowym (przepis 16) |
| 134 | SIGABRT: brak ekranu, czyli uruchomienie bez `xvfb-run -a` |
| 139 | SIGSEGV: eksport audio w pliku zadań nie jako pierwszy (przepis 5) |

## Przepisy krok po kroku

Na początku: `. /danaco-nexus/danaco-programs/katalog/sciezki.sh`, praca w `$TMPDIR`.

### 1. Nuty z Pythona: music21 → MusicXML → PDF

```bash
/danaco-nexus/danaco-programs/dzwiek/python-dzwiek/srodowisko/bin/python - <<'EOF'
import music21 as m
s = m.stream.Score()
s.metadata = m.metadata.Metadata(title="Kanon Danaco", composer="Test")
p1 = m.stream.Part(); p1.partName = "Flet"; p1.insert(0, m.instrument.Flute())
p2 = m.stream.Part(); p2.partName = "Fortepian"; p2.insert(0, m.instrument.Piano())
for n in "C5 D5 E5 F5 G5 A5 G5 F5 E5 D5 C5 C5".split(): p1.append(m.note.Note(n, quarterLength=1))
for n in "C3 G3 C3 G3 F3 C3 G3 C3".split(): p2.append(m.note.Note(n, quarterLength=1.5))
s.insert(0, p1); s.insert(0, p2)
s.write("musicxml", fp="kanon.musicxml")
EOF
xvfb-run -a musescore -o wynik.pdf kanon.musicxml 2>/dev/null
pdfinfo wynik.pdf | grep -E 'Title|Pages|Page size'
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

```bash
xvfb-run -a musescore -o wynik.mp3 kanon.musicxml          # 3,38 s, 436 MB RAM, 128 kb/s
xvfb-run -a musescore -b 192 -o b192.mp3 kanon.musicxml    # 192 kb/s
xvfb-run -a musescore -o wynik.wav kanon.musicxml          # 3,10 s, pcm_f32le
ffmpeg9 -v error -i wynik.wav -c:a pcm_s16le wynik16.wav     # 3,17 MB → 1,59 MB, 16 bit
```

WAV jest 32-bitowy zmiennoprzecinkowy. Większość programów go czyta, ale dla narzędzi oczekujących
16 bitów przekonwertuj go `ffmpeg9`. Do dalszej obróbki (miks w `python-dzwiek`) bierz WAV albo FLAC,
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

### 6. Transpozycja

```bash
# do tonacji: targetKey = liczba znaków przykluczowych (dodatnia = krzyżyki, ujemna = bemole)
xvfb-run -a musescore --transpose '{"mode":"by_key","direction":"up","targetKey":2,"transposeKeySignatures":true,"transposeChordNames":true,"useDoubleAccidentals":false}' -o d-dur.mscz kanon.musicxml
xvfb-run -a musescore --transpose '{"mode":"by_key","direction":"down","targetKey":-3,"transposeKeySignatures":true}' -o es.mscz kanon.musicxml
# o interwał: transposeInterval to numer interwału na liście MuseScore, nie liczba półtonów
xvfb-run -a musescore --transpose '{"mode":"by_interval","direction":"up","transposeInterval":4,"transposeKeySignatures":true}' -o iv4.mscz kanon.musicxml
xvfb-run -a musescore --score-meta d-dur.mscz 2>/dev/null | jq '.metadata.keysig'
```

Pierwsze polecenie dało `keysig: 2` (D-dur). Na podglądzie obie partie mają dwa krzyżyki, a nuty
przesunęły się o sekundę wielką w górę. Drugie dało `-3` (Es-dur). Dla `by_interval` w górę od C-dur
sprawdzono te numery:

| `transposeInterval` | Interwał | Tonacja wyniku (`keysig`) |
|---|---|---|
| 4 | sekunda wielka | D-dur (2) |
| 7 | tercja mała | Es-dur (−3) |
| 12 | kwarta zwiększona | Fis-dur (6) |
| 14 | kwinta czysta | G-dur (1) |

Podręcznik opisuje też tryb `"diatonically"` i klucz `useDoubleSharpsFlats`. Wynik transpozycji możesz
od razu zapisać jako PDF. `--score-transpose` zwraca zamiast plików MSCZ i PDF w JSON.

### 7. Metadane partytury w JSON

```bash
xvfb-run -a musescore --score-meta kanon.musicxml 2>/dev/null > meta.json
jq -c '.metadata | {title, measures, duration, keysig, timesig}' meta.json
jq -r '.metadata.parts[] | [.name, .instrumentId, .program] | @tsv' meta.json
```

Wynik: `{"title":"Kanon Danaco","measures":3,"duration":6,"keysig":0,"timesig":"4/4"}` oraz wiersze
`Flet flute 73` i `Fortepian piano 0`, czyli numery programów General MIDI liczone od 0. `pageFormat`
podaje wymiary strony w mm (210x297). `tempo: 0` i pusty `tempoText` oznaczają brak oznaczenia tempa w
pliku, a `duration` liczy się wtedy przy 120 ćwierćnutach na minutę. W pętli po zbiorze nut daje to
katalog (tytuły, liczba stron, instrumenty) bez otwierania plików.

### 8. Głosy jako osobne PDF oraz partytura z głosami

```bash
xvfb-run -a musescore --score-parts-pdf kanon.musicxml 2>/dev/null > glosy.json
python3 - <<'EOF'
import json, base64
d = json.load(open('glosy.json'))
for i, (nazwa, b64) in enumerate(zip(d['parts'], d['partsBin']), 1):
    open(f'glos-{i}.pdf', 'wb').write(base64.b64decode(b64)); print(nazwa, f'glos-{i}.pdf')
open('partytura-z-glosami.pdf', 'wb').write(base64.b64decode(d['scoreFullBin']))
EOF
pdfinfo glos-1.pdf | grep Title          # Kanon Danaco - Flet
qpdf --empty --pages glos-*.pdf -- glosy.pdf
```

MuseScore sam utworzył głosy, choć MusicXML ich nie definiował. Powstały `glos-1.pdf` (Flet),
`glos-2.pdf` (Fortepian) i trzystronicowy `partytura-z-glosami.pdf`. To działający zamiennik `-P`, które
dla tego samego pliku nie zapisało nic. `qpdf` na tym serwerze przyjmuje tylko pliki `.pdf` w
dozwolonych katalogach, m.in. w `$TMPDIR` (szczegóły w skillu `qpdf`).

### 9. Jedna strona

```bash
xvfb-run -a musescore --page 1 -o strona1.pdf dluga.musicxml     # 1 strona z tytułem
xvfb-run -a musescore --page 2 -r 50 -o strona.png dluga.musicxml  # strona.png, bez numeru w nazwie
```

Dla trzystronicowej partytury `--page 1` dało pierwszą stronę z tytułem, a `--page 3` ostatnią, więc
strony liczą się od 1. `--page 0` i `--page '{"page":1}'` są ignorowane **bez ostrzeżenia** i powstaje
pełny, trzystronicowy PDF. Przy eksporcie jednej strony PNG nie dostaje przyrostka `-N`.

### 10. Styl: format strony i wielkość nut

```bash
cat > poziomo.mss <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<museScore version="4.70">
  <Style>
    <pageWidth>11.69</pageWidth>
    <pageHeight>8.27</pageHeight>
    <pagePrintableWidth>10.5088</pagePrintableWidth>
    <spatium>2.2</spatium>
  </Style>
</museScore>
EOF
xvfb-run -a musescore -S poziomo.mss -o poziomo.pdf dluga.musicxml
pdfinfo poziomo.pdf | grep 'Page size'     # 842 x 595 pts (A4)
```

Plik stylu może zawierać tylko zmieniane znaczniki, a resztę MuseScore bierze z ustawień domyślnych.
Wymiary podaje się w calach (A4: 8.27x11.69, domyślne marginesy 0.590551). `pagePrintableWidth` to
szerokość strony minus oba marginesy. `spatium` (domyślnie 1.75 mm) skaluje nuty. Pełny styl ze
wszystkimi znacznikami (103 KB) wyciągniesz z dowolnego MSCZ:
`unzip -p wynik.mscz score_style.mss > pelny.mss`.

### 11. MIDI do zapisu nutowego

```bash
xvfb-run -a musescore -o z-midi.pdf kotek.midi       # kod 0, 1 strona
```

Melodię „Wlazł kotek” MuseScore zapisał w metrum 3/4 z oznaczeniem tempa ♩ = 100. Na stronie nie ma
tytułu, a pod pięciolinią pojawił się pusty napis „creator:”. W metadanych PDF tytułem jest nazwa pliku
(`kotek.midi`). Import kwantyzuje rytm, więc zawsze obejrzyj wynik (PNG). Przy zbiorze plików o jednym
stylu gry przygotuj plik ustawień dla `-M`. Tytuł i opisy łatwiej poprawić po eksporcie do MusicXML, na
przykład w music21.

### 12. Wideo z partyturą i kursorem

```bash
xvfb-run -a musescore --score-video --resolution 360p --fps 24 -o film.mp4 kanon.musicxml
xvfb-run -a musescore --score-video --resolution 360p --fps 24 --ls 1 --ts 1 --no-audio -o film2.mp4 kanon.musicxml
ffprobe -v error -show_entries stream=codec_name,width,height:format=duration -of compact film.mp4
```

Pierwsze polecenie: 640x360, H.264 i AAC 44,1 kHz, 15,05 s (3 s pauzy, 9 s muzyki, 3 s pauzy), 559 KB,
13,3 s pracy przy 604 MB RAM pod `nice` na obciążonym serwerze. Klatka pokazuje stronę partytury z
niebieskim kursorem odtwarzania. Drugie: tylko wideo, 7,96 s (1 s, 6 s nut bez wybrzmienia, 1 s), 1,84 s
pracy. Do filmu w wyższej jakości podaj `--resolution 1080p`.

### 13. Inne brzmienie: MIDI z MuseScore do fluidsynth

```bash
xvfb-run -a musescore -o kanon.mid kanon.musicxml
fluidsynth -ni -F fluid.wav -r 44100 /usr/share/sounds/sf2/FluidR3_GM.sf2 kanon.mid
```

Wynik: `fluid.wav`, 16 bit, 44,1 kHz, 8,57 s. Na serwerze są też `FluidR3_GS.sf2`, `sf_GMbank.sf2` i
`default-GM.sf3` (w `/usr/share/sounds/sf2` i `sf3`). Tak zmienisz brzmienie, którego wbudowany eksport
nie pozwala wybrać.

### 14. Do LilyPond i z powrotem do music21

```bash
musicxml2ly kanon.musicxml -o kanon.ly
FONTCONFIG_FILE=/danaco-nexus/danaco-cache/konta/$USER/lilypond/fonts.conf lilypond -o kanon-ly kanon.ly
```

`musicxml2ly` (`/usr/bin`) przeniósł tytuł, kompozytora i nazwy instrumentów. Tytuł wpisał też jako
`subtitle`, więc usuń ten wiersz z `.ly`. LilyPond złożył plik bez błędów (`kanon-ly.pdf`), a
`FONTCONFIG_FILE` skraca kompilację z około 10 s do 1 s (skill `lilypond`). MusicXML wyeksportowany z
MuseScore (`-o x.xml`) music21 wczytuje z partiami i taktami: `analyze('key')` rozpoznało C-dur.

### 15. Zajrzyj do MSCZ bez uruchamiania MuseScore

```bash
unzip -l wynik.mscz            # score_style.mss, wynik.mscx, Thumbnails/thumbnail.png, audiosettings.json, …
unzip -p wynik.mscz Thumbnails/thumbnail.png > miniatura.png     # 362x512 PNG
unzip -p wynik.mscz wynik.mscx | grep -c '<Measure'             # 6 = 3 takty × 2 pięciolinie
```

MSCZ to ZIP z partyturą w XML (`.mscx`), stylem i miniaturą pierwszej strony. Miniatury do galerii i
proste statystyki dostaniesz w milisekundach, bez startu Qt.

### 16. Kontrola wejścia i wyniku

```bash
xmllint --noout utwor.musicxml || echo "uszkodzony XML"
xvfb-run -a timeout 120 musescore -o wynik.pdf utwor.musicxml 2>/dev/null; echo "kod $?"
test -s wynik.pdf && pdfinfo wynik.pdf | grep -E 'Title|Pages'
ffprobe -v error -show_entries format=duration,bit_rate -of default=nw=1 wynik.mp3
```

**Uszkodzony MusicXML zawiesza MuseScore bez końca**, także z `-f`. Obcięty plik testowy wisiał ponad
400 s. W logu było okno pytania, którego nikt nie może kliknąć: `45 error(s) found, import may be
incomplete. Do you want to try to load this file anyway?`. `xmllint --noout` wykrył błąd od razu
(`parser error : expected '>'`, kod 4), więc sprawdzaj nim obce pliki przed konwersją. `timeout`
wstawiaj między `xvfb-run -a` a `musescore`: wtedy przerwany przebieg kończy się kodem 124 i nie
zostawia procesów ani katalogów tymczasowych. Kod 0 też nie wystarcza (tabela kodów wyjścia). Sprawdzaj istnienie i rozmiar pliku, liczbę stron, czas trwania
audio, a przy wątpliwościach koniec najnowszego logu (`Goodbye!! code: 0`).

## Integracja z innymi programami serwera

- **music21 (`python-dzwiek`):** generowanie i analiza nut, a MuseScore składa i renderuje (przepisy 1, 14).
- **lilypond:** `musicxml2ly` dla składu tekstowego (przepis 14).
- **fluidsynth:** inne SoundFonty dla MIDI (przepis 13).
- **ffmpeg9 i ffprobe:** zmiana formatu i kontrola audio i wideo. MP4 z `--score-video` przytniesz lub
  przeskalujesz jak każde wideo.
- **pdfinfo, pdftotext, mutool, qpdf:** kontrola PDF, łączenie głosów w śpiewnik (przepis 8).
- **jq i xmllint:** metadane, generowanie plików zadań, kontrola wejścia (przepisy 4, 7, 16).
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
- Obce partytury sprawdzaj `xmllint` i uruchamiaj z `timeout` (przepis 16).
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
| `-P`: kod 0 i brak pliku | brak zdefiniowanych głosów | `--score-parts-pdf` (przepis 8) |
| pełny PDF mimo `--page` | numer 0 albo zły format argumentu | `--page N`, liczone od 1 |
| `jq: parse error` | stderr dołączony do stdout (`2>&1`) | `2>/dev/null` albo `2>plik` |
| WAV odrzucany przez inne narzędzie | WAV 32-bit float | `ffmpeg9 -i x.wav -c:a pcm_s16le y.wav` |
| MIDI po imporcie ma dziwny rytm | kwantyzacja nagrania | przejrzyj PNG, dobierz `-M`, popraw w music21 |
| katalogi `xvfb-run.*` w `$TMPDIR` | `timeout` przed `xvfb-run` | `xvfb-run -a timeout N musescore …`; katalogi usunie `systemd-tmpfiles` |
| `problem while cleaning up temporary directory`, kod 5 | `xvfb-run` wyszedł przed zakończeniem `Xvfb` | znajdź osierocony `Xvfb` (`ps`) i zakończ `kill` |
| wideo nie powstaje, w logu brak `FFmpeg loaded` | brak linii `ffmpegLibsDir` (mogą ją usunąć `-F` i `-R`) | dopisz `ffmpegLibsDir=/usr/lib/x86_64-linux-gnu` w sekcji `[application]` |

## Checklista

- [ ] Każde wywołanie w postaci `xvfb-run -a timeout N musescore …`, `TMPDIR` ustawiony na `/danaco-nexus/danaco-cache/konta/$USER/tmp`.
- [ ] Obce MusicXML sprawdzone `xmllint --noout`.
- [ ] PNG z `-r` (i `-T` na stronę), do druku PDF albo SVG.
- [ ] Wiele plików: `-j` bez audio. Audio osobno albo jako pierwszy i jedyny eksport procesu.
- [ ] Po eksporcie sprawdzone istnienie plików, `pdfinfo` (tytuł, strony), `ffprobe` dla audio.
- [ ] JSON z `--score-*` czytany bez `2>&1`.
- [ ] Głosy przez `--score-parts-pdf`, nie przez `-P`.
- [ ] Transpozycja sprawdzona przez `keysig` w `--score-meta` albo na podglądzie PNG.

## Ścieżka nauki

1. **Podstawy:** `xvfb-run -a`, eksport PDF, MIDI i MP3, kontrola wejścia i wyniku (przepisy 1, 3, 16).
2. **Obrazy i strony:** `-r`, `-T`, SVG, `--page` (przepisy 2, 9).
3. **Automatyzacja:** pliki `-j`, reguła audio, pętle z `timeout` i kody wyjścia (przepisy 4–5).
4. **Zmiany muzyczne:** transpozycja po tonacji i interwale, style `.mss`, `--unroll-repeats`
   (przepisy 6, 10).
5. **Dane i wydawnictwo:** `--score-meta`, głosy z `--score-parts-pdf`, śpiewnik przez `qpdf`
   (przepisy 7–8).
6. **Zaawansowane:** import MIDI z `-M`, wideo, inne SoundFonty, LilyPond i music21, praca na wnętrzu
   MSCZ (przepisy 11–15).

## Licencja

MuseScore Studio jest wydany na licencji **GPL-3.0**. Oficjalne kompilacje, jak ta AppImage, podlegają
też zasadom znaku towarowego MuseScore. Bank `MS Basic.sf3` ma licencję **MIT**: plik
`MS Basic_License.md` mówi, że „MuseScore_General.sf2 is shared under the MIT license…”, a sam bank
powstał na bazie FluidR3. Eksportowane nuty, nagrania i filmy należą do autora utworu i nie podlegają
licencji programu.
