---
skill: shaka-mpd-generator
danaco-id: danaco-id-1169
program: shaka-mpd-generator
plik: references/diagnosis.md
temat: "Diagnoza mpd_generator: objaw, przyczyna, naprawa i lista kontrolna"
---

# Diagnoza

## Kiedy czytać ten plik

Czytaj, gdy manifest jest niepełny, odtwarzacz go nie wczytuje albo pakowanie nie tworzy `.media_info`.

## Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `--output_media_info is only supported for on-demand profile` | pakowanie z `segment_template` | `output=plik.mp4` bez szablonu |
| `MpdWriter failed to read X.media_info, skipping` | brak pliku lub zła ścieżka, kod 0 | popraw ścieżkę, sprawdź liczbę reprezentacji |
| `BaseURL` z `%2F` | pakowanie z `output=katalog/plik.mp4` | pakuj w katalogu wyjścia z `output=plik.mp4` |
| adres bezwzględny z `%3A` | `--base_urls` koduje | popraw `sed`, kontrola |
| manifest bez ścieżki audio | dla audio brak `.media_info` | spakuj ze `stream=audio` i `--output_media_info` |
| odtwarzacz nie znajduje pliku | manifest nie leży obok plików | jeden katalog albo poprawione `BaseURL` |
| wariant jakości przeskakuje przy zmianie | różny GOP wariantów | `ffmpeg -g … -keyint_min … -sc_threshold 0` |
| wywołanie bez efektu, kod 0 | brak `--output` | podaj `--output` |
| `mpd-z-bledami: zakres … poza plikiem` | plik zmieniony po zapisaniu `.media_info` | spakuj ponownie, złóż manifest od nowa |

## Lista kontrolna

Przed: wszystkie warianty z tym samym GOP, nazwy plików unikalne, pakowanie w katalogu wyjścia z `output=nazwa.mp4`.
Po: `kontrola-mpd.py` zwraca `mpd-ok` i oczekiwaną liczbę zestawów i reprezentacji; manifest otwarty w odtwarzaczu na serwerze z obsługą `Range`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `shaka-mpd-generator` · danaco-id-1169 · plik `references/diagnosis.md`
