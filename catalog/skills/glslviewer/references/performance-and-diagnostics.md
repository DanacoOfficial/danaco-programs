---
skill: glslviewer
danaco-id: danaco-id-0565
program: glslViewer
plik: references/performance-and-diagnostics.md
temat: "Wydajność renderu na CPU i diagnostyka glslViewer"
---

# Wydajność renderu na CPU i diagnostyka glslViewer

## Kiedy czytać ten plik

Czytaj go, gdy planujesz render 4K lub długą sekwencję, gdy shader daje jednolity obraz albo komunikat o błędzie, gdy zrzut nie powstaje mimo kodu 0
albo gdy trzeba sprawdzić, czy OpenGL na serwerze w ogóle działa (`eglinfo`).

## Wydajność

Pomiary 02.10.2026 (32 rdzenie, render programowy Mesa llvmpipe):

| Zadanie | Czas |
|---|---|
| prosty shader, 640×360 albo 3840×2160, jedna klatka | 0,61–0,64 s (dominuje start procesu) |
| szum fbm 8 oktaw z zawijaniem dziedziny, 3840×2160 | 0,73 s |
| sekwencja 121 klatek 640×360 | 2,6 s (17 ms na klatkę) |
| sekwencja 30 klatek 4K fbm8 | 2,1 s; z `LP_NUM_THREADS=8` 2,7 s, 102 MB PNG |

Renderuj od razu w docelowej rozdzielczości, a wiele klatek jedną `sequence`, nie pętlą wywołań. Na współdzielonym serwerze ogranicz wątki llvmpipe
(`LP_NUM_THREADS=8`) i dodaj `nice -n 19`. Shadery z raymarchingiem skalują się z liczbą pikseli, więc testuj w 640×360.

## Błędy, które nie zmieniają kodu wyjścia

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kod 0 i jednolity obraz | błąd kompilacji shadera nie zmienia kodu wyjścia | `2>&1 | grep -i error` musi być puste; `scripts/renderuj-shader.sh` sprawdza to sam |
| kod 0 mimo braku pliku `.frag` | program tworzy domyślny shader o tej nazwie i go renderuje | `test -f shader.frag` przed wywołaniem |
| `#define OKRES=2.0` i błąd składni | `-D` przyjmuje tylko flagi (`-DDITHER`) | parametry liczbowe w pliku (`#ifndef` i `#define`) albo warianty pliku przez `sed` |
| klatki sekwencji w złym katalogu | `sequence` zapisuje do bieżącego katalogu (`00000.png`, …), `-E save` tego nie zmienia | uruchom w katalogu docelowym |
| zapisał się tylko ostatni zrzut | dwa `-E screenshot` w jednym wywołaniu | jedno wywołanie na zrzut |
| program nie kończy pracy | `--version`, `--help` albo brak akcji `-E` | zawsze `-E screenshot` albo `sequence`, `timeout 10` przy `--version` |
| komunikat „Screenshot saved to” bez nazwy | zachowanie programu | sprawdzaj istnienie PNG |

## Kontrola wyniku

```bash
magick wynik.png -format "%wx%h %k kolorów\n" info:      # 1 kolor oznacza, że shader nie działał
ls klatki | wc -l                                       # liczba klatek: nie zawsze okres·fps+1, zawsze licz
magick compare -metric AE klatki/00000.png klatki/00120.png null:   # 0 oznacza domknięcie pętli
```

Wzrokowo oceń pasma na gradientach (powiększ ciemne obszary 400%), powtarzalny wzór szumu, mruganie w animacji (zbyt wysoka częstotliwość szumu względem
rozdzielczości to aliasing: obniż skalę albo dodaj `--fxaa`).

## Środowisko OpenGL

`EGL_PLATFORM=surfaceless eglinfo -B | grep -E "renderer|version"` ma pokazać `llvmpipe` i OpenGL 4.5 core (Mesa 26.0.8). Brak `llvmpipe` oznacza zepsute środowisko,
obecność oznacza problem w konkretnym programie. Diagnostykę opisuje osobna paczka programu `eglinfo`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `glslviewer` · danaco-id-0565 · plik `references/performance-and-diagnostics.md`