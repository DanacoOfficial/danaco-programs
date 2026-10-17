---
skill: hyperframes
danaco-id: danaco-id-1139
program: hyperframes
plik: references/kontrola-wyniku.md
temat: "Kontrola przed oddaniem filmu z HyperFrames: lint i check, klatki podglądu, ffprobe, arkusz ruchu, przezroczystość"
---

# Kontrola wyniku

## Kiedy czytać ten plik

Czytaj przed oddaniem każdego renderu. Kod wyjścia 0 nie dowodzi poprawnej treści: render kończy się
sukcesem także z kadrem bez napisu, bez dźwięku albo z zastępczą czcionką.

## 1. Przed renderem

```bash
bash $SKILL_DIR/scripts/kontrola-projektu.sh projekt
```

Skrypt sprawdza zasoby z sieci (lint ich nie zgłasza), a potem `hyperframes check` (lint, środowisko
uruchomieniowe, układ, ruch i kontrast WCAG w jednym przebiegu). Zgodny wynik to 0 błędów i `N/N text checks
pass`. Wynik `0 text checks` przy projekcie z tekstem oznacza, że błąd lintu wyłączył audyty — napraw lint.
Ostrzeżenie `studio_missing_editable_id` i `timeline_track_too_dense` nie blokują renderu.

## 2. Klatki podglądu

```bash
hyperframes snapshot projekt -o snap --at 0.5,2,3.9
```

Obejrzyj `snap/contact-sheet.jpg` i co najmniej jedną klatkę w pełnej rozdzielczości narzędziem Read:
polskie znaki, ucięte teksty, kolejność warstw, kontrast na tle. Domyślnie wykonywane jest 5 klatek, a ostatnia
(`--end`) zawsze obejmuje koniec osi. `--zoom 'x,y,w,h'` powiększa fragment (np. napis w rogu).
Komunikat o braku `GEMINI_API_KEY` przy `--describe` jest oczekiwany.

## 3. Po renderze

```bash
ffprobe -v error -show_entries stream=codec_name,pix_fmt,width,height,nb_frames:format=duration -of compact film.mp4
```

Oczekuj: `h264`, `yuv420p`, wymiary i liczba klatek zgodne ze zleceniem (`nb_frames` = kl./s razy sekundy),
`aac` gdy kompozycja ma dźwięk (brak ścieżki audio przy `<audio>` w projekcie to najczęściej brak `id`).

Ruch zamiast klatek — arkusz co pół sekundy:

```bash
ffmpeg -nostdin -v error -y -i film.mp4 -vf "fps=2,scale=480:-1,tile=4x2" -frames:v 1 -update 1 arkusz.png
```

Szukaj: szarpnięć, elementów pojawiających się bez animacji, pustej końcówki, tekstu wchodzącego na krawędź.

## 4. Przezroczystość

Tło `html, body` kompozycji musi być `transparent`.

- WebM: `ffprobe -show_entries stream=codec_name,pix_fmt:stream_tags=alpha_mode` zwraca `vp9`, `yuv420p`,
  `ALPHA_MODE=1`. Sam `pix_fmt` nie pokazuje alfy, decyduje znacznik.
- MOV: `prores` i `pix_fmt=yuva444p12le`.
- Sprawdzenie wizualne: nałóż wynik na zielone tło i odczytaj piksel. Wejście WebM trzeba otworzyć dekoderem
  `-c:v libvpx-vp9` przed `-i`: domyślny dekoder FFmpeg gubi alfę i tło wychodzi czarne.

```bash
ffmpeg -nostdin -v error -y -f lavfi -i color=c=green:s=1920x1080 -c:v libvpx-vp9 -i a.webm \
  -filter_complex overlay -ss 2 -frames:v 1 -update 1 test.png
```

W `test.png` obszar poza treścią kompozycji ma być zielony (RGB 0,128,0).

## 5. Lista kontrolna oddania

- zero adresów `https://` w plikach projektu (skrypt kontroli),
- `check` bez błędów, kontrast zaliczony,
- klatki przeglądnięte wzrokiem, nie tylko policzone,
- parametry pliku zgodne ze zleceniem,
- dźwięk obecny, jeśli był zaplanowany, i zmierzony (rozdz. 4 `references/napisy-lektor-muzyka.md`),
- plik w katalogu projektu lub wskazanym przez zleceniodawcę, a katalog `snap` i pliki robocze usunięte.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hyperframes` · danaco-id-1139 · plik `references/kontrola-wyniku.md`
