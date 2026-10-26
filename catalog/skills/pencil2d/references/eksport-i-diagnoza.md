---
skill: pencil2d
danaco-id: danaco-id-1151
program: pencil2d
plik: references/eksport-i-diagnoza.md
temat: "Eksport Pencil2D: formaty i opcje, przezroczystość, dostawa na stronę, objaw, przyczyna, naprawa, lista kontrolna"
---

# Eksport i diagnoza

## Kiedy czytać ten plik

Czytaj, gdy eksport nie tworzy pliku, wynik ma zły rozmiar lub tło, albo trzeba dobrać format dostawy.

## Formaty i opcje (sprawdzone 10.10.2026)

| Wyjście `-o` | Wynik |
|---|---|
| `x.mp4` | jeden plik H.264 yuv420p, klatkaż projektu |
| `x.gif` | animowany GIF (klatkaż ok. 11,99 kl./s przy 12) |
| `x.apng` | animowany PNG |
| `x.avi` | AVI z mpeg4 |
| `x.png`, `x.jpg`, `x.webp`, `x.bmp`, `x.tif` | seria `x0001.png`…; `tif` zapisuje `x0001.tiff` |
| `x.webm` | **zepsute**: plik 0 bajtów i kod 0; użyj `scripts/eksport.sh` |
| `x.mov` | **seria PNG** `x.mov0001.png`, nie film |

| Opcja | Działanie |
|---|---|
| `--width`, `--height` | rozmiar wyniku; parzyste przy filmie; nieparzyste dają uszkodzony MP4 (brak `moov`) |
| `--start N`, `--end N` | zakres klatek włącznie (`--start 2 --end 3` daje 2 klatki); `--end last` do ostatniej klatki animacji |
| `--camera NAZWA` | warstwa kamery |
| `--transparency` | zachowanie alfy w seriach PNG i apng; w MP4 alfy nie ma |

## Objaw → przyczyna → naprawa

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| program wisi | brak `-o`, uruchomił się interfejs | zawsze `-o`; zabij proces |
| `could not connect to display` | brak `QT_QPA_PLATFORM=offscreen` | ustaw zmienną (robi to `eksport.sh`) |
| kod 1, tylko informacje o systemie | projekt nie istnieje lub nie jest `.pclx` | ścieżka, `python3 -c "import zipfile…"` |
| plik wynikowy 0 bajtów | eksport `webm` | `eksport.sh … .webm` |
| uszkodzony MP4 (`moov atom not found`) | nieparzyste wymiary | parzyste `--width` i `--height` |
| białe tło zamiast przezroczystości | brak `--transparency` | `PRZEZROCZYSTOSC=1` |
| biały pas przy ruchu kamery | obraz mniejszy niż kadr | `--widok` mniejszy niż klatki |
| film krótszy niż klatki | klatki kluczowe rzadsze, długość to ostatni klucz | klucz kamery lub obrazu na ostatniej klatce |
| ruch „skacze” | zmieniony `currentFps` albo zła liczba klatek | `ffprobe` klatkaż i liczba klatek |

## Dostawa

- Strona: `ffmpeg -i x.mp4 -c:v libx264 -crf 22 -pix_fmt yuv420p -movflags +faststart -an wynik.mp4` (zwykle eksport MP4
  już jest odtwarzalny); GIF tylko do krótkich pętli, lepsza jakość z `palettegen` i `paletteuse` w `ffmpeg`.
- Nakładka z przezroczystością: `PRZEZROCZYSTOSC=1 bash scripts/eksport.sh p.pclx nakladka.webm`.
- Dźwięk: `ffmpeg -i x.mp4 -i dzwiek.wav -c:v copy -c:a aac -shortest wynik.mp4`.

## Lista kontrolna

Przed eksportem: `-o` podane, wymiary parzyste, `QT_QPA_PLATFORM=offscreen`, kamera w granicach klatek.
Po eksporcie: kod 0, plik niepusty, `ffprobe` (kodek, wymiary, liczba klatek, klatkaż), siatka klatek obejrzana.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pencil2d` · danaco-id-1151 · plik `references/eksport-i-diagnoza.md`
