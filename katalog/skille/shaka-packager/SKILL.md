---
name: shaka-packager
description: Shaka Packager — pakuje gotowe pliki wideo/audio (MP4) do strumieniowania adaptacyjnego DASH i HLS (segmenty fMP4, manifesty MPD/M3U8), z opcjonalnym szyfrowaniem (Widevine/PlayReady/ClearKey/raw key AES). Sięgaj po ten skill, gdy trzeba przygotować materiał wideo do odtwarzacza strumieniowego z adaptacją jakości (DASH/HLS), wygenerować manifest MPD/M3U8, albo zaszyfrować strumień do kontrolowanej dystrybucji — kodowanie samych wariantów jakości robi `ffmpeg9`, ten program tylko pakuje gotowe pliki.
license: Shaka Packager — BSD-3-Clause; wolna, użycie komercyjne bez ograniczeń.
---

# shaka-packager — pakowanie DASH/HLS i manifesty strumieniowe

## 1. Do czego służy i kiedy sięgać

Shaka Packager (projekt Google) przyjmuje gotowe pliki MP4 (już zakodowane przez `ffmpeg9`) i
**pakuje** je do formatów strumieniowania adaptacyjnego: segmentowany fMP4 dla DASH i/lub HLS, z
automatycznym wygenerowaniem manifestu (`.mpd` dla DASH, `.m3u8` dla HLS). Obsługuje wiele
niezależnych strumieni (wideo w kilku jakościach, kilka ścieżek audio językowych, napisy) w jednym
wywołaniu, oraz szyfrowanie strumienia (DRM komercyjny przez CPIX/klucze zewnętrzne albo prosty
„raw key" AES bez żadnego serwera DRM).

**Mocne strony:**
- **Jedno polecenie pakuje jednocześnie do DASH i HLS** z tych samych plików źródłowych.
- **Bardzo szybkie** — pakowanie nie transkoduje obrazu/dźwięku, tylko przepakowuje kontener
  (demuxuje i zapisuje segmenty), więc działa rzędu dziesiątek-setek milisekund nawet dla
  materiału kilkusekundowego (przepis 2: 28 ms).
- **Szyfrowanie „raw key" bez infrastruktury DRM** (przepis 7-8) — przydatne do testów albo
  prostej kontroli dostępu bez integracji z pełnym systemem Widevine/PlayReady.
- Precyzyjna kontrola atrybutów manifestu (bandwidth, język, grupy audio HLS, typ playlisty
  VOD/EVENT/LIVE) przez pola opisu strumienia w wierszu poleceń, bez edycji manifestu ręcznie.

**Kiedy NIE używać / czym zastąpić:**
- **Kodowanie/transkodowanie wariantów jakości (różne bitrate/rozdzielczości) z materiału
  źródłowego** → to rola `ffmpeg9` — Shaka Packager **tylko pakuje już gotowe pliki**, nie koduje
  obrazu/dźwięku (potwierdzone: `mediainfo` w tej sesji nie było dostępne do inspekcji, ale
  `ffprobe9` na wyniku pokazuje identyczne parametry kodeka co plik źródłowy — pakowanie nie
  zmienia treści strumienia, tylko kontener/segmentację).
- **Proste odtwarzanie pliku bez adaptacji jakości** → zwykły plik MP4 wystarczy, cały ten
  program jest zbędny.
- **Pełny system DRM komercyjny (Widevine/PlayReady z licencjonowaniem)** → Shaka Packager
  przygotowuje strumień pod DRM (szyfrowanie, sygnalizacja w manifeście), ale **serwer licencji
  DRM to osobna infrastruktura poza zakresem tego narzędzia i tej piaskownicy** — w tej sesji
  przetestowano wyłącznie szyfrowanie „raw key" (klucz podany wprost, bez serwera).

## 2. Uruchamianie na serwerze Nexusa i warunki pracy agenta

```
shaka-packager --version   →   packager version v3.9.3-0a8ba4f-release
```
Polecenia `shaka-packager` i `shaka-mpd-generator` w `PATH` (`/danaco-nexus/danaco-programs/bin/`), katalog
programu `/danaco-nexus/danaco-programs/wideo/shaka-packager/program/` (`packager`, `mpd_generator`).

**Warunki pracy agenta w piaskownicy** (`srodowisko-pracy-agenta.txt`): praca w pełni lokalna na
plikach, zero sieci, wyłącznie CPU — i tak nie ma tu nic, co wymagałoby GPU. Pakowanie jest na
tyle szybkie (przepis 2: 28 ms dla kilkusekundowego materiału), że nawet przy dłuższych
materiałach realistycznie mieści się w limicie 600 s `run_program` bez potrzeby `nice`/`flock` —
to kodowanie źródłowego materiału przez `ffmpeg9` (krok PRZED pakowaniem) jest kosztowne
obliczeniowo, nie samo pakowanie.

## 3. Przegląd składni i opcji istotnych w praktyce

Wywołanie: `shaka-packager <opis_strumienia_1> [<opis_strumienia_2> ...] [flagi globalne]`. Każdy
opis strumienia to lista par `pole=wartość` oddzielonych przecinkami:

| Pole opisu strumienia | Znaczenie |
|---|---|
| `in`/`input` | plik źródłowy MP4 (może być ten sam plik dla kilku strumieni — video/audio wycinane osobno) |
| `stream` | `video`, `audio`, `text` albo numer strumienia |
| `output`/`out` | pojedynczy plik wyjściowy (bez segmentacji) |
| `init_segment` + `segment_template` | segmentacja: plik inicjalizacyjny + wzorzec nazw segmentów (`v_$Number$.m4s`) |
| `bandwidth` | wymuszona wartość przepustowości w manifeście (bez tego — szacowana z treści) |
| `language` | tag języka (nadpisuje metadane źródła) |
| `playlist_name` | nazwa playlisty HLS dla TEGO strumienia (`video.m3u8`) |
| `hls_group_id`/`hls_name` | grupowanie ścieżek audio w HLS (np. kilka języków w jednej grupie) |
| `skip_encryption=0\|1` | wyłączenie szyfrowania dla tego konkretnego strumienia, gdy reszta jest szyfrowana |

Flagi globalne istotne w praktyce: `--mpd_output PLIK` (manifest DASH), `--hls_master_playlist_output
PLIK` (manifest HLS), `--generate_static_live_mpd` (MPD statyczny/VOD zamiast domyślnego
dynamicznego/live — przepis 6), `--hls_playlist_type VOD|EVENT|LIVE` (domyślnie już `VOD` dla
HLS), `--enable_raw_key_encryption`/`--enable_raw_key_decryption` + `--keys=label=ETYKIETA:
key_id=HEX32:key=HEX32` (szyfrowanie/odszyfrowanie bez serwera DRM), `--protection_scheme cenc`
(schemat szyfrowania MPEG CENC — jeden z kilku wspieranych).

## 4. Przepisy krok po kroku (przetestowane na serwerze, 28.09.2026)

Katalog prób: `~/tmp/skille-proby/shaka-packager/`. Materiał źródłowy: 6 s, 320×240, H.264+AAC,
wygenerowany syntetycznie (`ffmpeg9 testsrc`+`sine`).

### Przepis 1 — przygotowanie materiału źródłowego (rola `ffmpeg9`, nie Shaka Packager)

```bash
ffmpeg9 -f lavfi -i "testsrc=size=320x240:rate=25:duration=6" \
  -f lavfi -i "sine=frequency=440:duration=6" \
  -c:v libx264 -c:a aac -shortest film.mp4 -y
```
**Wynik potwierdzony testem:** `film.mp4`, `duration=6.000000` — H.264+AAC, gotowy jako
wejście dla pakowania. Shaka Packager przyjmuje na wejściu wyłącznie gotowe, zakodowane pliki.

### Przepis 2 — pakowanie do DASH: wideo i audio osobno, jeden manifest MPD

```bash
shaka-packager \
  in=film.mp4,stream=video,init_segment=v_init.mp4,segment_template='v_$Number$.m4s',bandwidth=500000 \
  in=film.mp4,stream=audio,init_segment=a_init.mp4,segment_template='a_$Number$.m4s' \
  --mpd_output film.mpd
```
**Wynik potwierdzony testem:** **28 ms** (`real 0m0,028s`) — natychmiastowe. Wynik: `v_init.mp4`,
`v_1.m4s`, `a_init.mp4`, `a_1.m4s`, `film.mpd`. Manifest zawiera dwa `AdaptationSet` (video,
audio), każdy z `SegmentTemplate`/`SegmentTimeline` i poprawnie wyliczonym `codecs="avc1.f4000d"`/
`"mp4a.40.2"` — pełny, gotowy do odtworzenia manifest DASH bez ręcznej edycji XML.

### Przepis 3 — pułapka: domyślny MPD jest `type="dynamic"` (live), nie `"static"` (VOD)

```bash
grep -o 'type="[a-z]*"' film.mpd
```
**Wynik potwierdzony testem:** `type="dynamic"` — domyślne ustawienie zakłada strumień **na
żywo** (z `minimumUpdatePeriod`, `timeShiftBufferDepth` itd.), nawet dla materiału, który jest w
całości gotowym plikiem VOD. Dla skończonego materiału (typowy przypadek pracy agenta: gotowy
film klienta, nie transmisja na żywo) **zawsze dodawaj `--generate_static_live_mpd`** (przepis 6),
inaczej gracze mogą próbować odpytywać o „nowe segmenty", których nigdy nie będzie.

### Przepis 4 — pakowanie do HLS: dwie ścieżki, grupa audio, master playlist

```bash
mkdir -p hls
shaka-packager \
  in=film.mp4,stream=video,init_segment=hls/v_init.mp4,segment_template='hls/v_$Number$.m4s',bandwidth=500000,playlist_name=video.m3u8 \
  in=film.mp4,stream=audio,init_segment=hls/a_init.mp4,segment_template='hls/a_$Number$.m4s',playlist_name=audio.m3u8,hls_group_id=audio,hls_name=Polski \
  --hls_master_playlist_output hls/master.m3u8
```
**Wynik potwierdzony testem:** `hls/master.m3u8` zawiera poprawny nagłówek `#EXT-X-INDEPENDENT-
SEGMENTS`, wpis `#EXT-X-MEDIA:TYPE=AUDIO,...,GROUP-ID="audio",NAME="Polski"` i
`#EXT-X-STREAM-INF:BANDWIDTH=572763,...,RESOLUTION=320x240,FRAME-RATE=25.000,AUDIO="audio"` —
`BANDWIDTH` w podsumowaniu jest **sumą** przepustowości wideo (wymuszonej `bandwidth=500000`) i
oszacowanej audio, nie tylko wartością wideo — zwróć na to uwagę przy planowaniu adaptacyjnych
poziomów jakości dla wielu wariantów wideo.

### Przepis 5 — pojedynczy plik wyjściowy bez segmentacji (prostszy scenariusz)

```bash
shaka-packager in=film.mp4,stream=video,output=jeden_plik_v.mp4 \
  in=film.mp4,stream=audio,output=jeden_plik_a.mp4
```
**Wynik potwierdzony testem:** dwa gotowe pliki MP4 (fragmentowane, ale jako pojedyncze pliki, nie
segmenty) — `jeden_plik_v.mp4` (31 280 B), `jeden_plik_a.mp4` (55 369 B, mimo krótszego materiału
źródłowego audio jest większe niż wideo przy tak niskiej jakości testowego `testsrc` — nie
ekstrapoluj proporcji rozmiaru z tego syntetycznego przypadku na materiał rzeczywisty). Przydatne,
gdy odtwarzacz obsługuje progresywne pobieranie fMP4 bez pełnej segmentacji DASH/HLS.

### Przepis 6 — wymuszenie statycznego (VOD) manifestu DASH

```bash
shaka-packager in=film.mp4,stream=video,init_segment=vv_init.mp4,segment_template='vv_$Number$.m4s' \
  --mpd_output film_vod.mpd --generate_static_live_mpd
grep -o 'type="[a-z]*"' film_vod.mpd
```
**Wynik potwierdzony testem:** `type="static"` — naprawia pułapkę z przepisu 3. **Dla każdego
gotowego materiału VOD w tej partii zadań dodawaj tę flagę jako standard**, chyba że zadanie
faktycznie dotyczy symulacji/przygotowania pod strumień na żywo.

### Przepis 7 — szyfrowanie „raw key" (AES) bez serwera DRM

```bash
shaka-packager in=film.mp4,stream=video,output=szyfrowany_v.mp4 \
  --enable_raw_key_encryption \
  --keys=label=SD:key_id=00000000000000000000000000000001:key=00000000000000000000000000000002 \
  --protection_scheme cenc
```
**Wynik potwierdzony testem:** `szyfrowany_v.mp4` (31 552 B, nieznacznie większy niż
nieszyfrowany 31 280 B z przepisu 5 — narzut nagłówków szyfrowania CENC), `Packaging completed
successfully`, kod wyjścia 0. `key_id`/`key` to 32 znaki hex (16 bajtów) — w przykładzie testowym
użyto trywialnych wartości wyłącznie do weryfikacji mechaniki, **do realnego materiału zawsze
generuj losowe wartości** (np. `openssl rand -hex 16` dwukrotnie dla `key_id` i `key`), nigdy nie
używaj wartości z dokumentacji/przykładów wprost.

### Przepis 8 — odszyfrowanie tym samym kluczem (weryfikacja poprawności szyfrowania)

```bash
shaka-packager in=szyfrowany_v.mp4,stream=video,output=odszyfrowany_v.mp4 \
  --enable_raw_key_decryption \
  --keys=label=SD:key_id=00000000000000000000000000000001:key=00000000000000000000000000000002
ffprobe9 -v error -show_entries format=duration -of default=noprint_wrappers=1 odszyfrowany_v.mp4
```
**Wynik potwierdzony testem:** `odszyfrowany_v.mp4` (31 280 B — **dokładnie ten sam rozmiar co
oryginalny nieszyfrowany plik z przepisu 5**), `duration=6.000000` zachowane — pełny, poprawny
odzysk oryginalnej treści tym samym kluczem. **To najlepszy sposób weryfikacji, że szyfrowanie
zadziałało poprawnie**: zaszyfruj → odszyfruj tym samym kluczem → porównaj z oryginałem (rozmiar,
`ffprobe`, ew. suma kontrolna klatek) — sama „udana" komunikat `Packaging completed successfully`
przy szyfrowaniu nie gwarantuje, że klucz był poprawny dla docelowego odtwarzacza.

### Przepis 9 — nadpisanie języka ścieżki audio i normalizacja kodu języka w manifeście

```bash
shaka-packager in=film.mp4,stream=audio,output=audio_pl.mp4,language=pol --mpd_output audio_pl.mpd
grep -o 'lang="[a-z]*"' audio_pl.mpd
```
**Wynik potwierdzony testem:** `lang="pl"` w wygenerowanym MPD — podany trzyliterowy kod ISO
639-2 (`pol`) został **automatycznie znormalizowany** do dwuliterowego ISO 639-1 (`pl`) w
manifeście DASH. Przydatne, gdy plik źródłowy ma puste/błędne metadane języka (częste przy
materiale eksportowanym z niektórych programów montażowych) — `language=` w opisie strumienia
zawsze nadpisuje to, co jest (albo czego brak) w oryginalnym pliku.

### Przepis 10 — strumień trick play (przewijanie) z ograniczoną liczbą klatek

```bash
shaka-packager in=film.mp4,stream=video,trick_play_factor=4,output=trick.mp4
ls -la trick.mp4
```
**Wynik potwierdzony testem:** `trick.mp4`, **4682 B** — wyraźnie mniejszy niż pełny strumień
wideo tej samej długości (31 280 B, przepis 5), bo `trick_play_factor=4` próbkuje tylko co
czwartą klatkę kluczową. Taki strumień dołączony jako dodatkowa reprezentacja w manifeście
pozwala odtwarzaczowi pokazywać miniatury/podgląd przy szybkim przewijaniu bez dekodowania
pełnego strumienia — typowa funkcja odtwarzaczy VOD (podgląd klatek przy przeciąganiu paska
postępu).

### Przepis 11 — szyfrowanie tylko wybranych strumieni (`skip_encryption`)

```bash
shaka-packager \
  in=film.mp4,stream=video,output=mix_v.mp4 \
  in=film.mp4,stream=audio,output=mix_a.mp4,skip_encryption=1 \
  --enable_raw_key_encryption --keys=label=SD:key_id=00000000000000000000000000000001:key=00000000000000000000000000000002 \
  --protection_scheme cenc
```
**Wynik potwierdzony testem:** `mix_a.mp4` — **55 369 B, dokładnie ten sam rozmiar co audio
nieszyfrowane** z przepisu 5 (potwierdza brak szyfrowania mimo globalnie włączonego
`--enable_raw_key_encryption`); `mix_v.mp4` — **31 552 B, dokładnie ten sam rozmiar co wideo
szyfrowane** z przepisu 7 (potwierdza, że TO wideo faktycznie zaszyfrowano). `skip_encryption=1`
na pojedynczym strumieniu działa niezależnie od globalnych flag szyfrowania — przydatne, gdy np.
ścieżka audio ma pozostać jawna (podgląd/zapowiedź), a wideo ma być chronione.

### Przepis 12 — błąd przy niepoprawnym formacie klucza

```bash
shaka-packager in=film.mp4,stream=video,output=x.mp4 \
  --enable_raw_key_encryption --keys=label=SD:key_id=zlyklucz:key=00000000000000000000000000000002 \
  --protection_scheme cenc
```
**Wynik potwierdzony testem:** czytelny błąd `Empty key id or invalid hex string for key id:
zlyklucz` oraz `Failed to parse --keys ...` — `key_id`/`key` muszą być ciągami szesnastkowymi
(hex) o poprawnej długości (32 znaki = 16 bajtów), nie dowolnym tekstem. **Pułapka pomiaru**:
sprawdzanie `$?` PO potoku przez `tail` (jak w przykładach tego skilla do przycięcia logu) da
kod wyjścia `tail`, nie `shaka-packager` — przy realnej automatyzacji agenta sprawdzaj kod
wyjścia bezpośrednio po samym poleceniu pakującym, zanim przekierujesz wyjście do innego
programu, żeby rzetelnie wykryć tę i podobne awarie.

## 5. Jakość studyjna, wydajność, limity, pułapki

- **Wydajność:** pakowanie to operacja na kontenerze, nie na treści — rzędu dziesiątek
  milisekund dla materiału testowego, liniowo rosnąca z rozmiarem pliku wejściowego, ale wciąż
  rzędy wielkości szybsza niż samo kodowanie tego materiału przez `ffmpeg9`. To kodowanie
  źródłowe jest krokiem, który realnie obciąża CPU w całym łańcuchu przygotowania streamingu.
- **Pułapka domyślnego trybu „live"** (przepisy 3/6) — najważniejsza do zapamiętania, dotyczy
  KAŻDEGO pakowania DASH gotowego materiału VOD.
- **`mediainfo` nie jest dostępny w PATH na tym serwerze** (potwierdzone: `bash: mediainfo: nie
  znaleziono polecenia`, mimo że jest wymieniony w ogólnym rejestrze programów serwera) — do
  inspekcji wyniku pakowania używaj `ffprobe9` zamiast `mediainfo`.
- **Trywialne klucze w przykładach tej dokumentacji są WYŁĄCZNIE do testu mechaniki** (przepis 7)
  — nigdy nie używaj ich do materiału, który ma być faktycznie chroniony.
- **`BANDWIDTH` w HLS master playlist to suma strumieni w danym wariancie** (przepis 4), nie
  wartość pojedynczego strumienia — istotne przy planowaniu drabinki jakości dla adaptacji.
- **Limity**: Shaka Packager nie koduje/transkoduje (sekcja 1) i nie generuje samych wariantów
  jakości — cały pipeline przygotowania VOD to zawsze najpierw `ffmpeg9` (kodowanie wariantów),
  potem `shaka-packager` (pakowanie i manifest).

## 5a. Drabinka jakości i równe segmenty — sprawdzone 02.10.2026 na 1080p

Materiał: 10 s zwiastuna „Big Buck Bunny” 1080p (CC BY). Trzy jakości + dźwięk, pakowanie HLS i DASH
jednym wywołaniem w 0,09 s (shaka-packager v3.9.3).

```bash
W=zrodlo.mkv
for r in "1080 4500k" "720 2500k" "480 1000k"; do set -- $r
  ffmpeg9 -nostdin -v error -y -i $W -an -c:v libx264 -preset medium -b:v $2 -maxrate $2 -bufsize $2 \
    -vf scale=-2:$1 -g 50 -keyint_min 50 -sc_threshold 0 -pix_fmt yuv420p v$1.mp4      # GOP 2 s, stały
done
ffmpeg9 -nostdin -v error -y -i $W -vn -c:a aac -b:a 128k -ar 48000 a.mp4
shaka-packager \
  in=v1080.mp4,stream=video,output=o/v1080.mp4,playlist_name=v1080.m3u8 \
  in=v720.mp4,stream=video,output=o/v720.mp4,playlist_name=v720.m3u8 \
  in=v480.mp4,stream=video,output=o/v480.mp4,playlist_name=v480.m3u8 \
  in=a.mp4,stream=audio,output=o/a.mp4,playlist_name=a.m3u8,hls_group_id=audio \
  --hls_master_playlist_output o/master.m3u8 --mpd_output o/manifest.mpd --segment_duration 4
```

Najważniejsza zasada: **klatki kluczowe w stałych odstępach, te same we wszystkich jakościach**
(`-g` = 2 s × kl/s, `-keyint_min` = to samo, `-sc_threshold 0` wyłącza dodatkowe klatki kluczowe
przy zmianie sceny). Segment może zacząć się tylko na klatce kluczowej:

| Kodowanie | Długości segmentów (cel 4 s) |
|---|---|
| GOP stały 2 s, `-sc_threshold 0` | 4,000 / 4,000 / 2,000 — równo, jednakowo w każdej jakości |
| domyślne x264 (GOP do 250 klatek + klatki przy cięciach scen) | 5,000 / 4,040 / 0,960 — `--segment_duration` nie dotrzymane |

Nierówne lub niewyrównane między jakościami segmenty powodują przycięcia i skoki obrazu przy
przełączaniu jakości w odtwarzaczu. Segment 4–6 s dla VOD, 2 s dla niskiego opóźnienia;
GOP musi dzielić długość segmentu.

Drabinka (punkt wyjścia dla 1080p25, H.264): 1080p 4,5 Mb/s, 720p 2,5 Mb/s, 480p 1 Mb/s, dźwięk
AAC 128 kb/s. Przy `-b:v` + `-maxrate` koder dla łatwego materiału (animacja) zużył mniej:
master podał `AVERAGE-BANDWIDTH` 2,44 / 1,64 / 0,81 Mb/s. Sprawdź jakość szczebli VMAF względem
wzorca (skill `wideo-metryki-i-pakowanie`) i podnieś przepływność szczebla, którego p5 VMAF < 90.

Kontrola paczki:
- `master.m3u8`: `CODECS`, `RESOLUTION`, `BANDWIDTH` dla każdej jakości; grupa audio podpięta.
- `grep EXTINF o/v*.m3u8` — długości segmentów równe i identyczne w każdej jakości.
- `ffprobe -v error -show_entries stream=codec_name,width -of compact=p=0 o/master.m3u8` — czyta
  wszystkie strumienie (h264 1920 … i aac) — test, że lista jest poprawna składniowo.
- Odtwarzanie w przeglądarce: serwer HTTP na porcie z zakresu zadania (`python3 -m http.server
  PORT --bind 127.0.0.1 -d o`) + strona z hls.js/shaka-player (skill automatyzacji przeglądarki);
  po teście zatrzymaj serwer.

## 6. Pełny łańcuch: od materiału klienta do gotowego DASH+HLS z kilkoma jakościami

Realny scenariusz (nie testowany w tej sesji jako jeden przebieg ze względu na czas, ale złożony
wprost z przepisów powyżej, każdy pojedynczo zweryfikowany): materiał klienta w jednej,
oryginalnej jakości trzeba przygotować w kilku wariantach bitrate dla adaptacji:

```bash
# 1) ffmpeg9: kodowanie kilku wariantów jakości z jednego źródła (krok kosztowny obliczeniowo)
ffmpeg9 -i oryginal.mp4 -c:v libx264 -b:v 2500k -vf scale=1280:720 -c:a aac -b:a 128k wysoka.mp4
ffmpeg9 -i oryginal.mp4 -c:v libx264 -b:v 800k  -vf scale=854:480  -c:a aac -b:a 96k  srednia.mp4

# 2) shaka-packager: pakowanie wszystkich wariantów jednym wywołaniem, wspólny manifest DASH
shaka-packager \
  in=wysoka.mp4,stream=video,init_segment=v720_init.mp4,segment_template='v720_$Number$.m4s',bandwidth=2500000 \
  in=srednia.mp4,stream=video,init_segment=v480_init.mp4,segment_template='v480_$Number$.m4s',bandwidth=800000 \
  in=wysoka.mp4,stream=audio,init_segment=a_init.mp4,segment_template='a_$Number$.m4s',language=pol \
  --mpd_output final.mpd --generate_static_live_mpd

# 3) bramka jakości przed wydaniem klientowi
grep -o 'type="[a-z]*"\|bandwidth="[0-9]*"' final.mpd
```
Dwa strumienie wideo o różnym `bandwidth` w tym samym `AdaptationSet` dają odtwarzaczowi
możliwość przełączania jakości w locie zależnie od przepustowości łącza widza — to sedno
strumieniowania adaptacyjnego, złożone z niezależnie zweryfikowanych elementów: kodowanie
wariantów (`ffmpeg9`, poza zakresem tego skilla), pakowanie wielu reprezentacji jednym poleceniem
(przepis 2, rozszerzone o więcej strumieni wideo), wymuszenie trybu VOD (przepis 6), kontrola
języka (przepis 9).

## 7. Łączenie z innymi programami serwera i weryfikacja wyniku

- **`ffmpeg9`** — kodowanie materiału źródłowego i wariantów jakości PRZED pakowaniem (krok
  zawsze poprzedzający shaka-packager w realnym łańcuchu); też do inspekcji/podglądu segmentów
  wynikowych (`ffprobe9` na plikach `.m4s`/`.mp4`).
- **`shaka-mpd-generator`** — generuje MPD z osobno przygotowanych plików `.media_info`
  (tekstowy opis strumienia) zamiast bezpośrednio z plików multimedialnych — przydatne w
  pipeline'ach, gdzie pakowanie i generowanie manifestu są rozdzielone na osobne kroki/maszyny;
  składnia: `shaka-mpd-generator --input="a.media_info,b.media_info" --output="wynik.mpd"`
  (samo `--help` przetestowane, pełny przebieg z realnymi plikami `.media_info` nie w tej sesji).
- **`caddy`** — docelowy serwer WWW serwujący wynikowe segmenty i manifesty klientowi (poza
  zakresem pojedynczego zadania agenta — rola Operatora przy wdrożeniu).
- **Weryfikacja wyniku**: kod wyjścia `shaka-packager` (0 = `Packaging completed successfully`),
  obecność i niepusta zawartość plików `_init`/segmentów/manifestu, `grep` na manifeście po
  oczekiwanych atrybutach (`type="static"`, `codecs=`, `BANDWIDTH=`), `ffprobe9` na segmentach
  początkowych dla potwierdzenia poprawnych parametrów kodeka, cykl szyfruj→odszyfruj→porównaj
  (przepis 8) jako jedyny pewny test poprawności klucza.

## 8. Licencja

Shaka Packager: **BSD-3-Clause** — wolna licencja permisywna, użycie komercyjne bez ograniczeń,
wymaga jedynie zachowania informacji o prawach autorskich i zrzeczenia odpowiedzialności przy
redystrybucji kodu źródłowego/binarnego. Brak modeli AI ani danych z osobną licencją — jeden,
samodzielny plik binarny C++ (podobnie jak `pdfcpu` w innym skillu tej partii), bez zależności od
usług zewnętrznych do samego pakowania. Program wewnętrznie korzysta z bibliotek kodeków
(m.in. do odczytu kontenerów źródłowych) o własnych, niezależnych licencjach otwartoźródłowych —
dotyczy to jednak wyłącznie tych bibliotek, nie zmienia licencji samego Shaka Packagera ani
statusu prawnego wyniku pakowania (segmentów i manifestów), analogicznie do sytuacji opisanej w
skillu `magick` dla jego zewnętrznych delegatów renderujących.

## 9. Programy z kluczem API

Shaka Packager nie łączy się z żadną usługą zewnętrzną i nie wymaga klucza API do pakowania ani
do szyfrowania „raw key" (klucz podaje się wprost w wierszu poleceń, lokalnie). Pełna integracja z
komercyjnym systemem DRM (Widevine/PlayReady) wymagałaby klucza/poświadczeń do serwera licencji
zewnętrznego dostawcy — w takim wypadku klucz dostarczaj zgodnie z ogólną zasadą serwera (zmienna
środowiskowa, plik `<ZMIENNA>_FILE` albo `/etc/danaco/klucze/<nazwa>`, nigdy nie wypisuj go w
logu) — w tej sesji nie testowano tej ścieżki z braku dostępu do takiej usługi; oznacz wprost
„nie wykonano — brak dostępu do serwera DRM", jeśli zadanie klienta faktycznie tego wymaga.
