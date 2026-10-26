---
skill: sam3
danaco-id: danaco-id-1167
program: sam3
plik: references/film-i-maski.md
temat: "sam3 na filmie: śledzenie od klatki 0, budżet czasu, kontrola masek liczbami, zgubienie obiektu, efekty w ffmpeg (rozmyte tło, alfa)"
---

# Film i maski

## Kiedy czytać ten plik

Czytaj, gdy obiekt ma być śledzony przez film, gdy trzeba oszacować czas, ocenić maski liczbami albo zbudować z nich
efekt (rozmyte tło, obiekt z przezroczystością). Pomiary z 10.10.2026 na filmie próbnym ze znanym ruchem.

## 1. Śledzenie

```bash
bash $SKILL_DIR/scripts/film-probny.sh kolo.mp4                       # koło przesuwa się x=60..250, y=120
FRAMES=5 bash $SKILL_DIR/scripts/sledz.sh kolo.mp4 maski-5 60,120 edgetam
python-dane $SKILL_DIR/scripts/kontrola-masek.py maski-5
bash $SKILL_DIR/scripts/sledz.sh kolo.mp4 maski 60,120 edgetam --overlay podglad.mp4   # cały film
```

Obiekt wskazujesz tylko na klatce 0; program zapisuje maskę każdej klatki (`00000.png`, `00001.png`…, 0/255, rozmiar
klatki) i opcjonalnie podgląd MP4 (maska na czerwono, klatkaż źródła). Skrypt `sledz.sh` ustawia 4 wątki, niski
priorytet i sprawdza kod wyjścia: 2 oznacza, że model nie dodał obiektu na klatce 0 (zmień punkt, dodaj `--box`
albo użyj modelu `sam2`).

## 2. Budżet czasu

Koszt klatki to głównie kodowanie obrazu do 1024 px plus pamięć śledzenia, więc rozdzielczość prawie nie zmienia czasu.

| Pomiar (10.10.2026, serwer obciążony) | Wynik |
|---|---|
| EdgeTAM, 320x240, 5 klatek, `-t 4` | 23 s |
| EdgeTAM, 20 klatek, `-t 4` | 75 s |
| SAM 2.1 Tiny, 5 klatek, `-t 4` | 44 s |

Budżet = liczba klatek razy 4–9 s przy obciążeniu (1,3–3,4 s na spokojnym serwerze). Film 25 kl./s przez 10 s to 250 klatek,
czyli kilkadziesiąt minut. Zawsze zaczynaj od `FRAMES=5`; przy wolnym ruchu obniż klatkaż przed śledzeniem
(`ffmpeg -i film.mp4 -vf fps=10 …`) i sprawdź, czy maska nie spóźnia się przy szybkim ruchu.

## 3. Kontrola masek liczbami

`scripts/kontrola-masek.py` wypisuje dla każdej klatki udział maski w kadrze i ramkę obiektu, a skoki udziału oraz puste
maski oznacza (kod wyjścia 1). Próba: koło o średnicy 70 px dało EdgeTAM ramki `101x75+4+82` (klatka 0, przeciek na
tło), potem `74x75+35+82` do `73x72+214+84` na klatce 19, czyli obiekt śledzony do końca; SAM 2.1 Tiny dał
`70x70+26+86` już na klatce 0. Nagły skok albo spadek udziału to zgubienie obiektu (zasłonięcie, szybki ruch, podobne tło):
przytnij film (`ffmpeg -ss … -i film.mp4`) i zacznij śledzenie od nowa na klatce, na której obiekt znów jest dobrze widoczny.
Orientacja filmu z telefonu: program czyta strumień bez obrotu (`-noautorotate`), więc punkt podawaj w wymiarach
strumienia (`ffprobe … stream=width,height`).

## 4. Efekty z masek

```bash
bash $SKILL_DIR/scripts/efekty-masek.sh kolo.mp4 maski rozmyte-tlo rozmyte.mp4      # ostry obiekt na rozmytym tle
bash $SKILL_DIR/scripts/efekty-masek.sh kolo.mp4 maski alfa obiekt.webm             # obiekt z kanałem alfa (VP9)
```

`alphamerge` składa film z maską jako alfą; klatkaż sekwencji masek (`-framerate`) musi równać się klatkażowi filmu,
inaczej maski rozjadą się w czasie (skrypt czyta go z filmu). WebM z alfą potwierdza znacznik `ALPHA_MODE=1`
(`ffprobe -show_entries stream_tags=alpha_mode`); do obejrzenia go dekoderem `libvpx-vp9` przed `-i` (domyślny dekoder
FFmpeg gubi alfę). Dalsza kompozycja warstw i keying: `NatronRenderer`. Usunięcie tła za osobą bez wskazywania
punktu: RVM w `python-wideo`.

## 5. Pliki i pamięć

Program nie ma pamięci podręcznej ani konfiguracji; pisze wyłącznie do `--out` (tworzy go sam) i do pliku `--overlay`.
Film 1080p 25 kl./s przez 60 s to 1500 masek PNG w rozmiarze klatki: maski robocze trzymaj w `$TMPDIR`, a gotowe do
montażu w katalogu projektu, nigdy w `~` ani w katalogu programu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sam3` · danaco-id-1167 · plik `references/film-i-maski.md`
