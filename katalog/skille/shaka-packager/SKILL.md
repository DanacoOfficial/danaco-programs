---
name: shaka-packager
description: "Pakuje gotowe pliki MP4 do strumieniowania adaptacyjnego DASH i HLS (segmenty fMP4 albo CMAF, manifesty MPD i M3U8, grupy audio, języki, trick play) i szyfruje strumienie CENC lub CBCS kluczem podanym wprost albo pod DRM (Shaka Packager v3.9.3), bez ponownego kodowania. Używaj zawsze, gdy trzeba przygotować film na stronę lub do odtwarzacza jako HLS albo DASH, złożyć drabinkę jakości w jeden manifest, dodać wersje językowe audio, zaszyfrować materiał do kontrolowanej dystrybucji albo wygenerować MPD z opisów media_info (shaka-mpd-generator). Warianty jakości koduje wcześniej ffmpeg, prosty DASH z jednego pliku i operacje na MP4 robi MP4Box."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1170
  program: shaka-packager
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "v3.9.3-0a8ba4f-release"
---

# shaka-packager

Pakowanie, nie kodowanie: program przepakowuje gotowe strumienie H.264, H.265, AV1, AAC, Opus do
segmentów i pisze manifesty. Kosztowne jest kodowanie wariantów w `ffmpeg` przed nim; samo
pakowanie trwa ułamki sekundy.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `shaka-packager` → nakładka na `/danaco-nexus/danaco-programs/wideo/shaka-packager/program/packager` |
| polecenie pokrewne | `shaka-mpd-generator` (osobny wpis i paczka) → `program/mpd_generator` (MPD z plików `.media_info`) |
| wersja | `packager version v3.9.3-0a8ba4f-release` |

Kiedy inny program: kodowanie wariantów jakości — `ffmpeg` (z równym GOP); MP4 z napisami jako
ścieżką, prosty DASH z jednego pliku, edycja pudełek ISOBMFF — `MP4Box`; plik MKV — `mkvmerge`.

## Składnia

`shaka-packager DESKRYPTOR [DESKRYPTOR …] [--flagi]`. Deskryptor to pary `pole=wartość` po
przecinku: `in`, `stream` (`video`, `audio`, `text`, numer), `output` (jeden plik) albo
`init_segment` + `segment_template` (segmenty, `$Number$` w apostrofach), `language`,
`bandwidth`, `playlist_name`, `hls_group_id`, `hls_name`, `trick_play_factor`, `skip_encryption`.
Flagi globalne zaczynają się od `--`: `--mpd_output`, `--hls_master_playlist_output`,
`--segment_duration`, `--generate_static_live_mpd`, `--enable_raw_key_encryption`, `--keys`,
`--protection_scheme`, `--clear_lead`, `--output_media_info`.

## Zasada równych segmentów

Segment zaczyna się tylko na klatce kluczowej. Koduj warianty ze stałym GOP, tym samym w każdej
jakości: `-g` = kl./s × 2, `-keyint_min` = to samo, `-sc_threshold 0`; `--segment_duration` musi
być wielokrotnością GOP. Domyślne x264 (GOP do 250 klatek i klatki na cięciach) daje segmenty
nierówne i różne między jakościami, a odtwarzacz przy przełączaniu jakości przeskakuje.

## Przepisy

### DASH VOD: segmenty i statyczny manifest

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=6 -f lavfi -i sine=d=6 -c:v libx264 -g 50 -keyint_min 50 \
  -sc_threshold 0 -pix_fmt yuv420p -c:a aac -ar 48000 film.mp4
shaka-packager in=film.mp4,stream=video,init_segment=v/init.mp4,segment_template='v/$Number$.m4s' \
  in=film.mp4,stream=audio,init_segment=a/init.mp4,segment_template='a/$Number$.m4s',language=pl \
  --mpd_output film.mpd --generate_static_live_mpd --segment_duration 2 2>&1 | tail -1
grep -o 'type="[a-z]*"\|lang="[a-z]*"' film.mpd; ls v | wc -l
# oczekiwane: Packaging completed successfully.
# oczekiwane: type="static"
# oczekiwane: lang="pl"
# oczekiwane: 4
```

Bez `--generate_static_live_mpd` manifest ma `type="dynamic"` (transmisja na żywo) i odtwarzacz
odpytuje o segmenty, które nigdy nie powstaną. `language=pol` zostaje zapisane jako `pl`.

### HLS z grupą audio i równymi segmentami

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=6 -f lavfi -i sine=d=6 -c:v libx264 -g 50 -keyint_min 50 \
  -sc_threshold 0 -pix_fmt yuv420p -c:a aac -ar 48000 film.mp4
shaka-packager in=film.mp4,stream=video,output=v.mp4,playlist_name=v.m3u8 \
  in=film.mp4,stream=audio,output=a.mp4,playlist_name=a.m3u8,hls_group_id=audio,hls_name=Polski \
  --hls_master_playlist_output master.m3u8 --segment_duration 2 >/dev/null 2>&1
grep -o 'GROUP-ID="audio",NAME="Polski"\|RESOLUTION=320x240' master.m3u8; grep -c 'EXTINF:2.000' v.m3u8
# oczekiwane: GROUP-ID="audio",NAME="Polski"
# oczekiwane: RESOLUTION=320x240
# oczekiwane: 3
```

`BANDWIDTH` w `master.m3u8` to suma wideo i audio danego wariantu. Drabinka jakości: kilka
deskryptorów `stream=video` z różnych plików (`v1080.mp4`, `v720.mp4`) w jednym wywołaniu.

### Szyfrowanie kluczem podanym wprost i kontrola odszyfrowania

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=4 -c:v libx264 -g 50 -pix_fmt yuv420p film.mp4
KID=$(openssl rand -hex 16); KEY=$(openssl rand -hex 16)
shaka-packager in=film.mp4,stream=video,output=zaszyfrowany.mp4 --enable_raw_key_encryption \
  --keys=label=:key_id=$KID:key=$KEY --protection_scheme cbcs --clear_lead 0 >/dev/null 2>&1
shaka-packager in=zaszyfrowany.mp4,stream=video,output=odszyfrowany.mp4 --enable_raw_key_decryption \
  --keys=label=:key_id=$KID:key=$KEY >/dev/null 2>&1
grep -c -a encv zaszyfrowany.mp4
for f in film.mp4 odszyfrowany.mp4; do ffmpeg -nostdin -v quiet -i $f -map 0:v -c copy -f md5 -; done | uniq | wc -l
# oczekiwane: 1
```

Zaszyfrowany plik ma pudełko `encv`, a strumień po odszyfrowaniu jest bajtowo identyczny z
oryginałem (jedna suma MD5). `cbcs` odtwarzają Safari i Chrome (HLS i DASH), `cenc` — DASH w Chrome
i Firefox. Klucze zawsze losowe (`openssl rand -hex 16`), nigdy z przykładów; nie zapisuj ich
w logach ani w repozytorium.

### MPD z opisów media_info (shaka-mpd-generator)

```bash przepis
ffmpeg -nostdin -v error -f lavfi -i testsrc2=s=320x240:r=25:d=2 -c:v libx264 -pix_fmt yuv420p film.mp4
shaka-packager in=film.mp4,stream=video,output=v.mp4 --output_media_info >/dev/null 2>&1
shaka-mpd-generator --input=v.mp4.media_info --output=z-opisow.mpd
grep -c '<Representation' z-opisow.mpd
# oczekiwane: 1
```

Rozdziela pakowanie i budowę manifestu: warianty pakuje się osobno (np. na różnych maszynach),
a MPD powstaje na końcu z plików `.media_info` (lista po przecinku w `--input`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Unknown field in stream descriptor` | flaga globalna wpisana w deskryptor | flagi globalne osobno, z `--` |
| segmenty `1.m4s` mają złe nazwy albo nadpisują się | powłoka zjadła `$Number$` | szablon w apostrofach |
| `--segment_duration` nie dotrzymane, segmenty nierówne | GOP źródła nieregularny | stały GOP w `ffmpeg` (`-g`, `-keyint_min`, `-sc_threshold 0`) |
| MPD `type="dynamic"` dla gotowego filmu | domyślny tryb na żywo | `--generate_static_live_mpd` |
| `Empty key id or invalid hex string` | klucz nie jest 32 znakami hex | `openssl rand -hex 16` |
| kod wyjścia „0” mimo błędu | sprawdzono `$?` po potoku z `tail` | sprawdzaj kod samego polecenia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shaka-packager` · danaco-id-1170 · plik `SKILL.md`
