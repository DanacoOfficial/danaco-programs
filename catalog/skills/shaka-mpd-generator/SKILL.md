---
name: shaka-mpd-generator
description: "Składa manifest DASH (MPD, profil on-demand) z plików .media_info zapisanych wcześniej przez shaka-packager, więc warianty jakości, audio w kilku językach i napisy można pakować osobno (na różnych maszynach, w różnym czasie) i łączyć dopiero na końcu (mpd_generator z Shaka Packager 3.9.3). Paczka ma skrypt, który pakuje źródła i buduje manifest, oraz kontrolę manifestu: pliki, zakresy bajtów, pudełka ftyp i sidx. Używaj, gdy pada: złóż manifest z osobno spakowanych ścieżek, dodaj wariant lub język do istniejącego MPD, odtwórz manifest bez pakowania. Zwykłe pakowanie z segmentami i HLS to shaka-packager, MPD z jednego pliku MP4Box."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1169
  program: shaka-mpd-generator
  dziedzina: wideo
  plik: SKILL.md
  wersja-programu: "v3.9.3"
---

# shaka-mpd-generator — manifest DASH z opisów media_info

`mpd_generator` czyta pliki tekstowe `.media_info`, które `shaka-packager` zapisuje z opcją `--output_media_info`
(parametry strumienia, zakresy bajtów inicjalizacji i indeksu), i pisze z nich jeden manifest `.mpd`. Nie dotyka mediów.
Rozdziela to pakowanie od manifestu: wariant dopakowany później trafia do manifestu bez pakowania reszty od nowa.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `shaka-mpd-generator` → `wideo/shaka-packager/program/mpd_generator`, wersja `v3.9.3-0a8ba4f-release` |
| wejście | `--input=a.media_info,b.media_info,…` (lista po przecinku, ścieżki jak w poleceniu) |
| wyjście | `--output=film.mpd`; dodatkowe: `--base_urls`, `--segment_template_constant_duration`, `--dash_add_last_segment_number_when_needed` |
| profil | wyłącznie on-demand: jeden plik MP4 na reprezentację z indeksem `sidx` (`SegmentBase`) |
| skrypty paczki | `zloz-mpd.sh` (pakowanie źródeł i manifest), `kontrola-mpd.py` (kontrola manifestu) |

## Pułapki, które psują manifest po cichu

- **`.media_info` powstaje tylko dla profilu on-demand.** `shaka-packager` z `init_segment` i `segment_template` kończy się błędem
  `--output_media_info is only supported for on-demand profile`; pakuj jako `output=plik.mp4` (jeden plik z indeksem).
  Manifest z segmentami buduje sam `shaka-packager` (`--mpd_output`).
- **Nazwa pliku w manifeście to `media_file_name` z `.media_info`.** Pakuj w katalogu wyjścia z `output=nazwa.mp4`
  (bez ścieżki), wtedy `BaseURL` to sama nazwa i manifest działa obok plików. Spakowanie z `output=katalog/nazwa.mp4` daje
  `BaseURL` `katalog%2Fnazwa.mp4` (ukośnik zakodowany) i odtwarzacz nie znajdzie pliku.
- **`--base_urls` koduje adres** (`https://cdn/…` → `https%3A%2F%2Fcdn…`), więc nie nadaje się do adresów bezwzględnych;
  względne `BaseURL` ustaw przed publikacją edycją manifestu (`sed`) albo serwuj manifest obok plików.
- **Brakujący lub błędny `.media_info` tylko ostrzega** (`MpdWriter failed to read …, skipping`), kod wyjścia 0, a manifest
  powstaje bez tej ścieżki; sprawdzaj liczbę `Representation` (robi to `kontrola-mpd.py`).
- Wywołanie bez `--output` wypisuje użycie i też kończy się kodem 0.
- Każdy język audio dostaje własny `AdaptationSet`; wszystkie warianty wideo trafiają do jednego.

## Koncepcja przed wykonaniem

Manifest jest planem odtwarzania, więc zaczyna się od pytania, co odtwarzacz ma wybierać.

1. **Drabinka i języki:** jakie rozdzielczości (z równym GOP, koduje `ffmpeg`), jakie języki audio, czy napisy.
2. **Trzy kierunki różniące się ideą:** jedno wywołanie `shaka-packager --mpd_output` (prostota, segmenty), osobne pakowanie plus
   ten program (rozproszona produkcja, dokładanie wariantów), albo `MP4Box -dash` (jeden plik źródłowy). Wybierz po tym, kto i gdzie pakuje.
3. **Układ plików:** manifest i pliki w jednym katalogu; nazwy plików unikalne i bez spacji.
4. **Test koncepcji:** dwie jakości 2 s i jedno audio, `zloz-mpd.sh`, `mpd-ok`.

Banały do ominięcia: ten program tam, gdzie wystarcza `shaka-packager --mpd_output`, `--base_urls` do adresów CDN, brak kontroli liczby
reprezentacji, wersje bez równego GOP (przełączanie jakości przeskakuje).

## Szybki start

```bash
bash $SKILL_DIR/scripts/zloz-mpd.sh wyjscie film.mpd v720.mp4:video v360.mp4:video lektor.mp4:audio:pl napisy.vtt:text:pl
python3 $SKILL_DIR/scripts/kontrola-mpd.py wyjscie/film.mpd
```

`zloz-mpd.sh` pakuje każde źródło w katalogu `wyjscie`, składa manifest i uruchamia kontrolę; kod 0 i `mpd-ok` oznaczają, że pliki
istnieją, zakresy mieszczą się w plikach, a `ftyp` i `sidx` leżą tam, gdzie wskazuje manifest. Szczegóły: `references/media-info-and-manifest.md`.

## Kiedy inny program

| Zadanie | Program |
|---|---|
| segmenty fMP4, HLS, szyfrowanie, manifest od razu | `shaka-packager` |
| DASH z jednego pliku, operacje na pudełkach MP4 | `MP4Box` |
| warianty jakości z równym GOP | `ffmpeg` |
| odczyt parametrów ścieżek | `ffprobe` |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/media-info-and-manifest.md` | pola `.media_info`, budowa manifestu, dokładanie wariantu, publikacja i adresy |
| `references/diagnosis.md` | objaw → przyczyna → naprawa, lista kontrolna |
| `scripts/zloz-mpd.sh` | pakowanie źródeł osobno i złożenie manifestu z kontrolą |
| `scripts/kontrola-mpd.py` | kontrola gotowego manifestu on-demand |

## Przepisy

### Wersja i opcje

```bash przepis
# opcja-spoza-pomocy: --version — wypisuje wersję programu
(shaka-mpd-generator --version 2>&1 || true) | head -1
(shaka-mpd-generator --helpfull 2>&1 || true) | grep -c -E -- '--(input|output|base_urls) '
# oczekiwane: mpd_generator version v3.9.3
# oczekiwane: 3
```

### Dwie jakości, audio i napisy w jeden manifest

```bash przepis
for r in 320x240 160x120; do ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=$r:r=25:d=4 -c:v libx264 -g 50 -keyint_min 50 -sc_threshold 0 -pix_fmt yuv420p v$r.mp4; done
ffmpeg -nostdin -v error -y -f lavfi -i sine=d=4 -c:a aac -ar 48000 lektor.mp4
printf 'WEBVTT\n\n00:00:00.000 --> 00:00:03.000\nZażółć gęślą\n' > napisy.vtt
bash $SKILL_DIR/scripts/zloz-mpd.sh wyj film.mpd v320x240.mp4:video v160x120.mp4:video lektor.mp4:audio:pl napisy.vtt:text:pl
grep -o 'lang="[a-z]*"' wyj/film.mpd | sort -u | tr '\n' ' '
# oczekiwane: zestawy 3 reprezentacje 4
# oczekiwane: mpd-ok
# oczekiwane: lang="pl"
```

### Segmenty nie dają media_info, a brak opisu daje manifest bez ścieżki

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=160x120:r=25:d=2 -c:v libx264 -pix_fmt yuv420p v.mp4
(shaka-packager in=v.mp4,stream=video,init_segment=s/init.mp4,segment_template='s/$Number$.m4s' --output_media_info 2>&1 || true) | grep -o 'only supported for on-demand profile'
shaka-packager in=v.mp4,stream=video,output=v.mp4.copy.mp4 --output_media_info >/dev/null 2>&1
shaka-mpd-generator --input=brak.media_info,v.mp4.copy.mp4.media_info --output=czesciowy.mpd 2>&1 | grep -c skipping
grep -c '<Representation' czesciowy.mpd
# oczekiwane: only supported for on-demand profile
# oczekiwane: 1
```

### Kontrola wykrywa zakodowany adres i brakujący plik

```bash przepis
ffmpeg -nostdin -v error -y -f lavfi -i testsrc2=s=160x120:r=25:d=2 -c:v libx264 -pix_fmt yuv420p v.mp4
mkdir w && shaka-packager in=v.mp4,stream=video,output=w/v.mp4 --output_media_info >/dev/null 2>&1
shaka-mpd-generator --input=w/v.mp4.media_info --output=zle.mpd >/dev/null 2>&1
(python3 $SKILL_DIR/scripts/kontrola-mpd.py zle.mpd || true) | tail -1
(bash $SKILL_DIR/scripts/zloz-mpd.sh w2 f.mpd brak.mp4:video 2>&1 || true) | tail -1
# oczekiwane: mpd-z-bledami
# oczekiwane: brak pliku wejściowego
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shaka-mpd-generator` · danaco-id-1169 · plik `SKILL.md`
