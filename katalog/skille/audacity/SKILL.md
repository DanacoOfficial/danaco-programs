---
name: audacity
description: "Audacity 4.0 (AppImage, Qt 6) na serwerze bez ekranu — kiedy w ogóle sięgać po okienkowy edytor dźwięku, jak go uruchomić na własnym wirtualnym ekranie (Xvfb), zrobić zrzut okna i przekazać projekt człowiekowi, gdzie trzyma ustawienia i wtyczki, oraz — przede wszystkim — jak każdą typową operację z menu Audacity (przytnij, wycisz początek, odszumianie, normalizacja głośności, kompresor, korektor, zmiana tempa bez zmiany wysokości, podział po ciszy, eksport MP3/FLAC/WAV, spektrogram) wykonać wsadowo i powtarzalnie programami sox, ffmpeg, flac, lame, rubberband, deep-filter i audiowaveform. Użyj, gdy pada „otwórz to w Audacity”, „zrób to jak w Audacity”, „odszum nagranie jak Audacity”, „usuń szum tła”, „wyrównaj głośność podcastu”, „przytnij ciszę”, „podziel nagranie na utwory”, „wyeksportuj do MP3”, „projekt .aup3”, „mod-script-pipe”. Audacity 4.0 NIE ma mod-script-pipe ani trybu wsadowego — automatyzację robi się innymi programami z katalogu (opisane niżej)."
license: Audacity — GPL-2.0-or-later (część kodu GPL-3.0); kodery LAME (LGPL), FLAC (BSD), FFmpeg w wersji z AppImage (LGPL). Użycie komercyjne dozwolone; dystrybucja zmodyfikowanego programu wymaga udostępnienia źródeł.
---

# Audacity — edytor dźwięku z oknem i jego wsadowe odpowiedniki

## 1. Do czego służy, kiedy sięgać, a kiedy nie

Audacity to okienkowy, wielościeżkowy edytor dźwięku: cięcie i sklejanie, efekty (odszumianie,
kompresor, korektor, pogłos), analiza (spektrogram, widmo), nagrywanie i eksport do WAV, MP3, FLAC,
OGG i innych. Na tym serwerze jest **Audacity 4.0.0** (pierwsze wydanie nowej generacji na Qt 6 i QML,
przebudowany interfejs) w postaci rozpakowanego AppImage:

- polecenie: `/danaco/programy/bin/audacity` → `/danaco/programy/dzwiek/audacity/program/app/AppRun`;
- wersja: `QT_QPA_PLATFORM=offscreen audacity --version` → `Audacity4 4.0.0`;
- interfejs w języku polskim (menu: Plik, Edycja, Zaznacz, Widok, Nagrywaj, Ścieżki, Generuj, Efekt,
  Analizuj, Narzędzia, Pomoc).

Najważniejsze dla agenta: **serwer nie ma ekranu ani karty dźwiękowej, a Audacity 4.0 nie ma żadnego
trybu wsadowego ani sterowania skryptem**. Wtyczka `mod-script-pipe` (nazwane potoki
`/tmp/audacity_script_pipe.to.<uid>`), znana z Audacity 3.x, w wersji 4.0 nie istnieje — w programie
nie ma ani jednego odwołania do niej (`strings …/audacity4portable | grep -c mod-script-pipe` → 0).
Wcześniejszy wpis katalogu, który obiecywał „automatyzację przez mod-script-pipe”, był błędny.

Wniosek praktyczny: Audacity uruchamiasz tylko wtedy, gdy **człowiek** ma coś zrobić w oknie (przez
zdalny pulpit) albo gdy trzeba pokazać, jak wygląda nagranie w edytorze (zrzut ekranu). Każdą operację,
którą użytkownik opisuje słowami z Audacity, wykonujesz wsadowo programami z katalogu — szybciej,
powtarzalnie i z pomiarem efektu.

Kiedy sięgać po Audacity:
- użytkownik chce sam poprawić nagranie w oknie — przygotowujesz pliki i pulpit (skill
  `pulpit-zdalny-x11`), a on pracuje;
- trzeba pokazać zrzut okna z przebiegiem (np. do dokumentacji) — choć zwykle lepszy jest obraz
  z `audiowaveform` albo spektrogram z `sox`;
- sprawdzenie, czy plik otwiera się w popularnym edytorze (zgodność formatu).

Kiedy NIE — i czym to zrobić:

| Zadanie użytkownika (język Audacity) | Program na serwerze | Uwagi |
|---|---|---|
| Przytnij, wytnij fragment, wycisz | `sox … trim`, `ffmpeg -ss/-to` | dokładność do próbki, bez okna |
| Wzmocnienie/zanikanie (Fade In/Out) | `sox … fade t 0.5 -0 1.0` | kształt krzywej: `t`, `q`, `h`, `l`, `p` |
| Redukcja szumów (Noise Reduction) | `deep-filter` (DeepFilterNet), `sox noiseprof/noisered` | mowa: deep-filter wyraźnie lepszy |
| Normalizacja / Loudness Normalization | `ffmpeg -af loudnorm` (EBU R128), `ffmpeg-normalize` | podcast: −16 LUFS, YouTube: −14 LUFS |
| Kompresor, limiter | `sox compand`, `ffmpeg -af acompressor,alimiter` | |
| Korektor (Filter Curve EQ, Bass and Treble) | `ffmpeg -af equalizer,highpass,lowpass`, `sox bass/treble` | |
| Zmiana tempa bez zmiany wysokości | `rubberband`, `sox tempo -s` | rubberband: najlepsza jakość |
| Zmiana wysokości | `rubberband -p`, `sox pitch` | |
| Podział po ciszy (Label Sounds + Export Multiple) | `sox … silence … : newfile : restart` | |
| Eksport MP3/FLAC/OGG/Opus | `ffmpeg -c:a libmp3lame`, `lame`, `flac`, `oggenc`, `opusenc` | skill `kodeki-dzwieku` |
| Spektrogram, widmo | `sox … spectrogram`, `audiowaveform` | obraz PNG |
| Pogłos, efekty LV2/LADSPA | `sox reverb`, `lv2apply`, `carla-single` | skille `lv2apply`, `carla` |
| Rozdzielenie wokalu i podkładu | `demucs`, `audio-separator` | skill `demucs` |
| Transkrypcja nagrania | `whisperx` | skill `whisperx` |

## 2. Ścieżki na serwerze

| Co | Gdzie |
|---|---|
| Nakładka (dowiązanie) | `/danaco/programy/bin/audacity` → `program/app/AppRun` |
| Program (rozpakowany AppImage) | `/danaco/programy/dzwiek/audacity/program/app/` (`bin/audacity4portable`, `lib/`, `qml/`, `plugins/`) |
| README programu | `/danaco/programy/dzwiek/audacity/README.md` |
| Ustawienia konta | `~/.config/audacity4/` (np. `pluginsettings.cfg`) — `~/.config` jest zapisywalny |
| Dane konta (wtyczki, projekty w chmurze) | `$XDG_DATA_HOME/audacity4/` i `$XDG_DATA_HOME/Audacity/Audacity4/` — na koncie admin `/danaco/cache/konta/admin/local/share/…` |
| Pamięć podręczna | `$XDG_CACHE_HOME/Audacity` (`/danaco/cache/konta/<konto>/xdg/Audacity`) |
| Biblioteki kodeków w paczce | `program/app/lib/libmp3lame.so*` i FFmpeg z AppImage |

AppRun przy starcie sprawdza biblioteki systemu (`findlib`) i w razie braku dokłada zapasowe z
`fallback/` — wypisuje przy tym na stderr ścieżki `libjack.so.0` i `libnss3.so`; to nie są błędy.

## 3. Pliki tymczasowe i cache

- Pracuj w katalogu zadania albo w `$TMPDIR` (`/danaco/cache/konta/<konto>/tmp`); nigdy w `~`.
- Audacity zakłada katalog sesji i pliki tymczasowe projektu w danych konta; przy zamkniętym domu
  ścieżki XDG kierują je do `/danaco/cache/konta/<konto>/…`, więc start nie kończy się błędem
  uprawnień.
- Usługa chmury audio.com: przy starcie w dzienniku pojawia się
  `Could not find the tokens file: …/Audacity4/audiocom_cred.dat` — informacja, nie błąd. Nie
  loguj się do chmury z serwera.

## 4. Uruchamianie bez ekranu

### 4.1. Wersja programu (bez okna)

```bash
QT_QPA_PLATFORM=offscreen audacity --version      # Audacity4 4.0.0
QT_QPA_PLATFORM=offscreen audacity --help-all     # opcje Qt i programu
```

Ważne opcje programu: `-F/--factory-settings` (start z ustawieniami fabrycznymi — przydatne po
zepsuciu konfiguracji), `--session-type`, `--register-audio-plugin <ścieżka>` (sprawdzenie wtyczki
VST3/LV2), `--plugin-registration-self-test`. Nie ma opcji eksportu, makr ani wykonania skryptu.

### 4.2. Okno na prywatnym Xvfb (sprawdzone 01.10.2026)

Wspólny ekran serwera `:99` nie jest przeznaczony dla agenta; w piaskownicy Nexusa zmienne
`DISPLAY`/`XAUTHORITY` są usuwane. Uruchamiaj więc własny ekran:

```bash
cd "$TMPDIR/aud"
Xvfb :77 -screen 0 1600x1000x24 -nolisten tcp >/dev/null 2>&1 & XP=$!
sleep 1
DISPLAY=:77 audacity nagranie.wav > audacity.log 2>&1 & AP=$!
sleep 6                                   # okno pojawia się po ok. 1 s, interfejs QML dorysowuje się do 5 s
DISPLAY=:77 xwininfo -root -tree | grep -i audacity   # "Audacity 4.0": 1150x800
DISPLAY=:77 import -window root ekran.png             # zrzut całego ekranu (ImageMagick)
kill $AP; sleep 2; kill $XP
```

Zmierzone: okno główne po ok. 1 s, proces pracuje stabilnie, pamięć ok. 6 MB RSS samego
`AppRun` (właściwy proces Qt kilkaset MB). Prościej, z automatycznym numerem ekranu:

```bash
xvfb-run -a -s "-screen 0 1600x1000x24" timeout 40 audacity nagranie.wav
# kod 124 = program działał do końca limitu (oczekiwane dla programu okienkowego)
```

Co zobaczysz przy pierwszym starcie konta: ekran „Projekty” (Nowy i ostatnie / Projekty w chmurze /
Pliki audio w chmurze) i okno dialogowe **„Zweryfikuj wtyczki dźwiękowe”** z przyciskami „Pomiń tym
razem” i „Zweryfikuj”. Plik podany w wierszu poleceń **nie** otwiera się automatycznie jako projekt,
dopóki to okno nie zostanie zamknięte — w pracy z człowiekiem poproś go o kliknięcie „Zweryfikuj”
(jednorazowo dla konta). Klikanie za niego `xdotool` jest możliwe, ale kruche: położenie przycisków
zależy od rozmiaru ekranu i wersji interfejsu.

### 4.3. Dźwięk: brak karty

Serwer nie ma urządzenia audio, więc dziennik zawiera dziesiątki komunikatów `ALSA lib … cannot find
card '0'` i `Unknown PCM default`. Są nieszkodliwe: odtwarzanie i nagrywanie po prostu nie działają.
Odsłuch zawsze przez plik (np. eksport do MP3 i przesłanie użytkownikowi) — nie przez głośnik.

### 4.4. Przekazanie człowiekowi

1. Przygotuj pliki (np. `oryginal.wav`, `po-odszumieniu.wav`) w katalogu projektu.
2. Uruchom pulpit według skilla `pulpit-zdalny-x11` (własny Xvfb + serwer VNC na porcie lokalnym,
   tunel SSH po stronie użytkownika).
3. Na tym ekranie uruchom `audacity oryginal.wav po-odszumieniu.wav`.
4. Po pracy człowiek eksportuje wynik (Plik → Eksportuj audio); Ty sprawdzasz go pomiarem
   (`ffmpeg -af loudnorm=print_format=json`, `sox --i`, `ffprobe`).

## 5. Przepisy wsadowe — operacje Audacity bez okna (sprawdzone 01.10.2026)

Pomiary na nagraniu testowym 8 s, 48 kHz, mono; każda operacja trwała poniżej 0,25 s.
Zawsze zapisuj wynik do NOWEGO pliku — `sox` i `ffmpeg` nie robią kopii zapasowej.

### Przepis 1. Informacja o pliku (Audacity: właściwości ścieżki)

```bash
sox --i nagranie.wav                  # częstotliwość, kanały, długość, kodowanie
ffprobe -hide_banner nagranie.mp3     # kontener, kodek, bitrate, metadane
```

### Przepis 2. Przytnij i wytnij (Edycja → Przytnij audio / Usuń)

```bash
sox nagranie.wav fragment.wav trim 1.5 3          # od 1,5 s, długość 3 s
sox nagranie.wav bez-poczatku.wav trim 2.0        # usuń pierwsze 2 s
sox nagranie.wav bez-konca.wav trim 0 -1.0        # usuń ostatnią sekundę (sox_ng: ujemny koniec)
ffmpeg -y -ss 00:01:05 -to 00:02:10 -i dlugie.wav -c copy fragment.wav   # szybkie cięcie bez dekodowania (WAV/FLAC)
```

Wycięcie środka i sklejenie: dwa `trim` i `sox a.wav b.wav wynik.wav` (pliki muszą mieć tę samą
częstotliwość i liczbę kanałów — inaczej `sox FAIL … must have the same sample-rate`; wyrównaj
`sox wejscie.wav -r 48000 -c 1 wyjscie.wav`).

### Przepis 3. Narastanie i zanikanie (Fade In / Fade Out)

```bash
sox nagranie.wav fade.wav fade t 0.5 -0 1.0
# t = trójkątna (liniowa), q = ćwiartka sinusa, h = połowa sinusa, l = logarytmiczna, p = paraboliczna
# 0.5 s narastania; "-0" = do końca pliku; 1.0 s zanikania
```

### Przepis 4. Redukcja szumów (Efekt → Redukcja szumów)

Mowa (podcast, dyktafon, wideokonferencja) — DeepFilterNet usuwa szum tła i pogłos lepiej niż
klasyczny profil szumu:

```bash
deep-filter --help                                   # opcje (skill deepfilternet)
deep-filter nagranie.wav -o wynik/                   # 48 kHz; wynik w katalogu wynik/
```

Klasyczne podejście Audacity (profil szumu z fragmentu samej ciszy, potem odjęcie):

```bash
sox nagranie.wav -n trim 0 0.5 noiseprof szum.prof   # 0,5 s samego szumu z początku nagrania
sox nagranie.wav czyste.wav noisered szum.prof 0.21  # 0.21 = siła (0.1–0.3 bezpiecznie; >0.3 "metaliczny" dźwięk)
```

Pułapka: profil musi pochodzić z fragmentu BEZ mowy i muzyki; zły fragment wycina użyteczny sygnał.
Odsłuchaj (eksport MP3) i porównaj widma (przepis 11) przed i po.

### Przepis 5. Normalizacja głośności (Efekt → Normalizacja głośności)

Normy: podcast i mowa −16 LUFS (stereo) / −19 LUFS (mono), YouTube/Spotify ok. −14 LUFS,
radio EBU R128 −23 LUFS; szczyt prawdziwy (True Peak) ≤ −1,0…−1,5 dBTP.

Pomiar (zmierzone na nagraniu testowym: −11,75 LUFS, TP −7,96 dBTP, LRA 2,0):

```bash
ffmpeg -hide_banner -i nagranie.wav -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 \
  | grep -E '"input_(i|tp|lra|thresh)"|"target_offset"'
```

Dwa przebiegi (dokładniej niż jeden): wartości z pomiaru podajesz w drugim przebiegu.

```bash
ffmpeg -y -i nagranie.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-11.75:measured_TP=-7.96:measured_LRA=2.00:measured_thresh=-24.07:offset=-0.01:linear=true" -ar 48000 znormalizowane.wav
```

Hurtem: `ffmpeg-normalize *.wav -nt ebu -t -16 -tp -1.5 -of wynik -ext wav` (skill `ffmpeg-9`).
Uwaga: `loudnorm` przelicza dźwięk wewnętrznie na 192 kHz — zawsze podawaj `-ar 48000` (albo
częstotliwość oryginału), inaczej plik wyjściowy ma 192 kHz.

### Przepis 6. Kompresor i limiter (Efekt → Kompresor, Limiter)

```bash
sox nagranie.wav kompr.wav compand 0.02,0.20 -60,-60,-30,-15,-20,-10,0,-3 -3 -90 0.1
# atak 20 ms, zwolnienie 200 ms; krzywa: -30 dB→-15 dB, -20→-10, 0→-3; wzmocnienie -3 dB
ffmpeg -y -i nagranie.wav -af "acompressor=threshold=-18dB:ratio=3:attack=20:release=250,alimiter=limit=-1dB" wynik.wav
```

Kolejność dla mowy: odszumianie → korektor → kompresor → normalizacja głośności → limiter.

### Przepis 7. Korektor (Filter Curve EQ, Bass and Treble, High-Pass)

```bash
ffmpeg -y -i mowa.wav -af "highpass=f=80,equalizer=f=3000:t=q:w=1:g=3,lowpass=f=16000" eq.wav
# 80 Hz górnoprzepustowy usuwa dudnienie; +3 dB przy 3 kHz poprawia zrozumiałość mowy
sox muzyka.wav cieplej.wav bass +3 treble -2
```

### Przepis 8. Tempo i wysokość (Zmień tempo / Zmień wysokość)

```bash
rubberband -T 1.1 mowa.wav szybciej.wav     # 10% szybciej, ta sama wysokość (najlepsza jakość)
rubberband -p 2 piosenka.wav wyzej.wav      # +2 półtony, to samo tempo
sox mowa.wav tempo.wav tempo -s 1.1         # szybki odpowiednik; -s = tryb mowy
```

Skill `rubberband` opisuje tryby `--fine`, `--formant` (zachowanie barwy głosu przy zmianie wysokości).

### Przepis 9. Podział po ciszy (Etykiety dźwięków + Eksport wielu plików)

```bash
sox nagranie.wav czesc.wav silence 1 0.1 1% 1 0.5 1% : newfile : restart
# czesc001.wav, czesc002.wav, …: nowy plik po każdej ciszy ≥0,5 s poniżej 1% amplitudy
```

Próg ciszy dobierz do szumu tła (1% ≈ −40 dBFS; nagrania z szumem: 2–3%). Dla nagrań mowy
z naturalnymi pauzami lepszy podział według transkrypcji (`whisperx` → znaczniki czasu → `trim`).

### Przepis 10. Eksport do formatów (Plik → Eksportuj audio)

```bash
ffmpeg -y -i master.wav -c:a libmp3lame -q:a 2 wynik.mp3      # VBR ok. 190 kb/s
lame -V 2 master.wav wynik.mp3                                  # to samo programem lame
flac -f -8 -o wynik.flac master.wav                             # bezstratnie, najmocniejsza kompresja
oggenc -q 6 -o wynik.ogg master.wav
opusenc --bitrate 96 master.wav wynik.opus                      # mowa: 32–48 kb/s wystarcza
ffmpeg -y -i master.wav -ar 44100 -sample_fmt s16 cd.wav        # 16 bit / 44,1 kHz (CD)
```

Metadane (tytuł, wykonawca) przy eksporcie: `ffmpeg … -metadata title="…" -metadata artist="…"`;
FLAC: `metaflac --set-tag=TITLE=… plik.flac`.

### Przepis 11. Spektrogram i przebieg (Analizuj → Wykres widma)

```bash
sox nagranie.wav -n spectrogram -o spektrogram.png              # domyślnie 800 px szerokości
sox nagranie.wav -n spectrogram -x 1600 -y 513 -z 90 -t "Nagranie" -o spektrogram.png
audiowaveform -i nagranie.wav -o fala.png --width 1200 --height 200   # przebieg jak w Audacity
```

Porównanie przed/po odszumianiu: dwa spektrogramy obok siebie (`magick a.png b.png +append por.png`).

### Przepis 12. Miks wielu ścieżek (Ścieżki → Miksuj)

```bash
sox -m glos.wav podklad.wav miks.wav                     # suma (uwaga na przesterowanie)
sox -m -v 1.0 glos.wav -v 0.3 podklad.wav miks.wav       # podkład ciszej
ffmpeg -y -i glos.wav -i podklad.wav -filter_complex "[1]volume=0.3[p];[0][p]amix=inputs=2:normalize=0" miks.wav
```

Automatyczne ściszanie podkładu pod głosem (ducking): `ffmpeg … sidechaincompress` (skill `ffmpeg-9`).

### Przepis 13. Generowanie sygnałów (Generuj → Ton, Szum, Cisza)

```bash
sox -n -r 48000 -c 1 ton.wav synth 3 sine 440 vol 0.5          # 3 s, 440 Hz
sox -n -r 48000 -c 1 szum.wav synth 8 pinknoise vol 0.03        # szum różowy
sox -n -r 48000 -c 2 cisza.wav trim 0 2                         # 2 s ciszy stereo
```

### Przepis 14. Projekty `.aup3` i `.aup4`

Projekt Audacity to nie plik dźwiękowy. `.aup3` (Audacity 3.x) jest bazą SQLite (tabele m.in.
`project`, `sampleblocks`); Audacity 4.0 otwiera `.aup3` i zapisuje nowy format `.aup4`. Dźwięku
z projektu nie wyciągniesz zwykłym `ffmpeg`. Postępowanie:

1. Poproś użytkownika o eksport ścieżek do WAV/FLAC (Plik → Eksportuj audio / Eksportuj wiele).
2. Jeśli to niemożliwe: otwórz projekt w Audacity na pulpicie (punkt 4.4) i wyeksportuj z okna.
3. Zawartość bazy możesz obejrzeć `sqlite3 projekt.aup3 '.tables'` — surowe próbki w `sampleblocks`
   są w formacie wewnętrznym (float/int z nagłówkiem bloku); samodzielne składanie dźwięku z bloków
   jest możliwe, ale nie było sprawdzane na tym serwerze — nie obiecuj tego użytkownikowi.

## 6. Integracja z innymi programami serwera

- `sox` (`sox_ng`) — cięcie, efekty, spektrogram, podział po ciszy, generowanie sygnałów.
- `ffmpeg` (9.0.2 w `bin`, to samo co `ffmpeg9`) — `loudnorm`, korektor, kompresor, miks, eksport; skill
  `ffmpeg-9`.
- `ffmpeg-normalize` — normalizacja głośności hurtem.
- `deep-filter` — odszumianie mowy siecią neuronową (skill `deepfilternet`).
- `rubberband` — tempo i wysokość najwyższej jakości.
- `flac`, `metaflac`, `lame`, `oggenc`, `opusenc`, `opusdec` — kodeki (skill `kodeki-dzwieku`).
- `audiowaveform` — obraz przebiegu i dane do odtwarzaczy WWW.
- `demucs`, `audio-separator` — rozdzielanie źródeł (wokal, perkusja, bas).
- `whisperx` — transkrypcja z czasem słów (podział nagrania według treści).
- `lv2apply`, `carla-single` — efekty LV2 bez okna; `airwindows` — wtyczki Airwindows.
- `pulpit-zdalny-x11` (skill) — gdy człowiek ma pracować w oknie Audacity.

## 7. Wydajność

- Operacje wsadowe na 8 s nagrania: 0,00–0,22 s (najwolniejszy `loudnorm` z pomiarem). Czas rośnie
  liniowo z długością; godzina mowy to zwykle kilka–kilkanaście sekund na operację.
- `deep-filter` działa na CPU w czasie rzeczywistym lub szybciej (zależnie od obciążenia serwera).
- Audacity z oknem zajmuje kilkaset MB pamięci i rdzeń CPU na rysowanie interfejsu na Xvfb — nie
  zostawiaj uruchomionych instancji; zawsze `kill` po zrzucie lub po pracy człowieka.

## 8. Typowe błędy: objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `qt.qpa.xcb: could not connect to display` | brak ekranu | `xvfb-run -a …` albo własny `Xvfb :NN` |
| Dziesiątki `ALSA lib … cannot find card '0'` | serwer nie ma karty dźwiękowej | ignoruj; odsłuch przez plik |
| Plik z wiersza poleceń się nie otworzył | okno „Zweryfikuj wtyczki dźwiękowe” blokuje start | człowiek klika „Zweryfikuj” lub „Pomiń tym razem” |
| Szukasz `/tmp/audacity_script_pipe…` | Audacity 4.0 nie ma mod-script-pipe | operacje wsadowe: przepisy z punktu 5 |
| `sox FAIL … must have the same sample-rate` | łączenie plików o różnych częstotliwościach | wyrównaj: `sox in.wav -r 48000 out.wav` |
| Po `loudnorm` plik ma 192 kHz | filtr pracuje wewnętrznie na 192 kHz | dodaj `-ar 48000` |
| Mowa po `noisered` brzmi „metalicznie” | za duża siła redukcji albo zły profil | siła 0.1–0.25; profil z fragmentu samej ciszy; dla mowy `deep-filter` |
| `Could not find the tokens file … audiocom_cred.dat` | brak logowania do chmury audio.com | informacja, nie błąd |
| Nie importuje M4A/AAC/Opus, w dzienniku brak `libavformat.so.63` | AppImage nie ma bibliotek FFmpeg, a na serwerze nie ma pasującej wersji współdzielonej | przed otwarciem: `ffmpeg -i plik.m4a plik.wav` (albo FLAC) i otwórz WAV |

## 9. Checklista

- [ ] Czy człowiek naprawdę musi pracować w oknie? Jeśli nie — przepisy wsadowe z punktu 5.
- [ ] Wejście zmierzone przed obróbką (`sox --i`, `loudnorm print_format=json`).
- [ ] Wynik do nowego pliku; oryginał nietknięty.
- [ ] Kolejność efektów dla mowy: odszumianie → korektor → kompresor → głośność → limiter.
- [ ] Docelowa głośność zgodna z platformą (−16 / −14 / −23 LUFS) i True Peak ≤ −1 dBTP.
- [ ] Format i częstotliwość wyjścia zgodne z zamówieniem (MP3 VBR, FLAC, 44,1/48 kHz).
- [ ] Gdy uruchamiałeś Audacity: proces i Xvfb zamknięte (`kill`), zrzut zapisany.

## 10. Ścieżka nauki

1. Przepisy 1–3 (informacja, cięcie, fade) — podstawy `sox`.
2. Przepis 5 (pomiar i normalizacja głośności) — najczęstsze zamówienie dla podcastów.
3. Przepis 4 (odszumianie) — porównaj `noisered` i `deep-filter` na tym samym nagraniu.
4. Przepisy 6–8 (dynamika, barwa, tempo) i łańcuch dla mowy z checklisty.
5. Punkt 4 — uruchomienie okna na własnym Xvfb i przekazanie człowiekowi przez pulpit.

## 11. Licencja

Audacity: GPL-2.0-or-later (fragmenty GPL-3.0); w paczce AppImage: Qt 6 (LGPL-3.0), LAME (LGPL),
FLAC (BSD), FFmpeg (LGPL). Pliki dźwiękowe tworzone w programie należą do autora nagrania — licencja
programu ich nie obejmuje. Wtyczki i efekty mają własne licencje (sprawdź przy dystrybucji presetów).
