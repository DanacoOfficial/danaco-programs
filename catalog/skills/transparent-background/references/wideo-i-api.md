---
skill: transparent-background
danaco-id: danaco-id-0996
program: transparent-background
plik: references/wideo-i-api.md
temat: "Wideo z usuniętym tłem i przywróceniem dźwięku, klasa Remover w Pythonie oraz packshot w dowolnym kolorze"
---
# Wideo i API

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy tło trzeba usunąć z filmu, gdy partia zdjęć ma przejść przez jeden załadowany model albo gdy tło wynikowe ma być w kolorze marki.

## Wideo

```bash
nice -n 10 transparent-background -s klip.mp4 -d wyniki -m fast -t green     # wyniki/klip_green.mp4
```

Zmierzone: klip 160 × 200, 10 klatek, `fast` w 14 s; wynik bez ścieżki dźwiękowej (zapis przez OpenCV). `-t rgba` dla wideo kończy się
`AttributeError: type 'rgba' cannot be applied to video input`; dostępne są `green`, `white`, `blur` i kolor `'[R, G, B]'`.
Długie materiały najpierw przytnij (`ffmpeg -ss … -t …`) albo zmniejsz rozdzielczość, bo tempo to ok. jedna klatka na sekundę w `fast`.

`scripts/wideo-z-dzwiekiem.sh klip.mp4 wyniki green` wykonuje to samo i dokleja dźwięk oryginału (`-map 1:a:0?` pomija brak ścieżki audio).
Zielone tło służy do dalszego wycięcia chroma key w montażu; stały kolor marki użyj `-t '[R, G, B]'`.

## Klasa Remover

```python
from transparent_background import Remover
remover = Remover(mode='base', ckpt='/danaco-nexus/danaco-programs/models/obraz/inspyrenet/ckpt_base.pth')
wynik = remover.process(obraz_pil, type='rgba')          # PIL.Image z kanałem alfa
tlo = remover.process(obraz_pil, type='[255, 240, 200]')  # tło w dowolnym kolorze
```

Interpreter: `/danaco-nexus/danaco-programs/images/transparent-background/srodowisko/bin/python`. Przed pierwszym importem ustaw `TRANSPARENT_BACKGROUND_FILE_PATH` na katalog zapisywalny (pamięć konta albo `$TMPDIR`); bez tego `Remover` próbuje pisać do `~` i kończy się `PermissionError`. Model ładuje się raz, a każdy kolejny obraz zajmuje
ułamek sekundy do sekundy. Ścieżkę wag podawaj jawnie (katalog tylko do odczytu).

## Packshot partii zdjęć

```bash
nice -n 10 /danaco-nexus/danaco-programs/images/transparent-background/srodowisko/bin/python scripts/packshot.py \
  --tlo '#f4efe6' --tryb base --wyjscie packshoty zdjecie1.jpg zdjecie2.jpg
```

Dla każdego zdjęcia powstaje `NAZWA-alfa.png` (przezroczysta wycinanka) i `NAZWA-tlo.jpg` (tło w podanym kolorze). Do sklepu internetowego często lepiej
złożyć wycinankę z własnym tłem, cieniem i marginesem (`magick tlo.png alfa.png -gravity center -composite wynik.png`), a maskę ocenić przed złożeniem
(`scripts/ocen-maske.sh`).

## Publikacja

Plik PNG z alfą bywa duży; na stronę: `rimage webp -q 85` albo `avifenc --qalpha 100`, bo ostre krawędzie maski wymagają wysokiej jakości kanału alfa.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `transparent-background` · danaco-id-0996 · plik `references/wideo-i-api.md`
