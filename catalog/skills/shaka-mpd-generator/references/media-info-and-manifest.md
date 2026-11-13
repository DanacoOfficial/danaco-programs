---
skill: shaka-mpd-generator
danaco-id: danaco-id-1169
program: shaka-mpd-generator
plik: references/media-info-and-manifest.md
temat: "Pola .media_info, budowa manifestu on-demand, dokładanie wariantu, publikacja i adresy bazowe"
---

# media_info i manifest

## Kiedy czytać ten plik

Czytaj, gdy trzeba dołożyć wariant do istniejącego manifestu, poprawić adresy, zrozumieć, co czyta `mpd_generator`, albo przejść z
pakowania w segmenty na pakowanie on-demand.

## Skąd się bierze `.media_info`

```bash
shaka-packager in=v720.mp4,stream=video,output=v720.mp4 --output_media_info
```

zapisuje obok wyniku `v720.mp4.media_info`, plik tekstowy w formacie protobuf (czytelny), m.in.:

| Pole | Znaczenie |
|---|---|
| `bandwidth` | przepływność reprezentacji, trafia do `Representation@bandwidth` |
| `video_info` / `audio_info` / `text_info` | kodek, rozmiar, klatkaż, ziarno czasu, język |
| `init_range`, `index_range` | zakresy bajtów inicjalizacji i indeksu `sidx` w pliku |
| `media_file_name` | nazwa pliku, trafia do `BaseURL` (bez zmian, tylko zakodowana) |
| `media_duration_seconds` | czas trwania, trafia do `mediaPresentationDuration` |

Jeden `.media_info` opisuje jedną ścieżkę (wideo, audio albo napisy).

## Manifest

```bash
shaka-mpd-generator --input=v720.mp4.media_info,v360.mp4.media_info,lektor.mp4.media_info --output=film.mpd
```

Powstaje `type="static"`, profil `isoff-on-demand`, jeden `AdaptationSet` wideo ze wszystkimi wariantami, po jednym zestawie na
język audio i na napisy. `Representation` ma `SegmentBase` z `indexRange` i `Initialization range`. Napisy WebVTT trafiają jako
cały plik (`mimeType="text/vtt"`).

## Dokładanie wariantu bez pakowania reszty

1. Spakuj nowy plik w tym samym katalogu: `shaka-packager in=v1080.mp4,stream=video,output=v1080.mp4 --output_media_info`.
2. Złóż manifest ze wszystkich dotychczasowych `.media_info` i nowego.
3. `python3 scripts/kontrola-mpd.py film.mpd`.

Warianty muszą mieć zgodne ziarno klatek kluczowych (stały GOP, ten sam w każdej jakości), inaczej odtwarzacz przeskakuje przy
zmianie jakości; to sprawdza się przed pakowaniem w `ffmpeg`.

## Adresy i publikacja

- Manifest i pliki w jednym katalogu serwera; `BaseURL` to wtedy sama nazwa pliku.
- `--base_urls` zakodowuje znaki (`:` → `%3A`, `/` → `%2F`); przy adresie bezwzględnym popraw wynik:
  `sed -i 's#%3A#:#g; s#%2F#/#g' film.mpd` i uruchom kontrolę (kontrola oznacza zakodowany adres jako błąd).
- Serwer musi obsługiwać zapytania z zakresem bajtów (`Range`); odtwarzacz czyta inicjalizację i indeks z pliku zakresami.
- Ruch na żywo i segmenty `SegmentTemplate`: poza zakresem tego programu, użyj `shaka-packager --mpd_output`.

## Opcje dodatkowe `mpd_generator`

| Opcja | Działanie |
|---|---|
| `--segment_template_constant_duration` | `SegmentTemplate@duration`, gdy segmenty są równe (dotyczy wejść z szablonem) |
| `--dash_add_last_segment_number_when_needed` | dodatkowy deskryptor numeru ostatniego segmentu |
| `--generate_dash_if_iop_compliant_mpd` | próba zgodności z DASH-IF IOP (domyślnie włączona) |
| `--use_legacy_vp9_codec_string` | stary zapis kodeka VP9 (`vp9`) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shaka-mpd-generator` · danaco-id-1169 · plik `references/media-info-and-manifest.md`
