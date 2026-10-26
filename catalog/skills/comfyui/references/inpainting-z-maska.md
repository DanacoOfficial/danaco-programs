---
skill: comfyui
danaco-id: danaco-id-0954
program: comfyui
plik: references/inpainting-z-maska.md
temat: "Inpainting z maską w ComfyUI: jak zrobić maskę, graf Z-Image z wklejeniem wyniku w oryginał, zasady promptu obszaru i kontrola brzegu"
---
# Inpainting z maską

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zmiana ma dotyczyć wskazanego obszaru, a reszta kadru ma zostać co do piksela: dodanie przedmiotu na parapecie, podmiana tła za głową, zamalowanie wady.
Edycja poleceniem (`flux-kontext`, `references/edycja-qwen.md`) przelicza cały obraz i nie gwarantuje reszty; maska tak.
Do samego **usunięcia** obiektu zacznij od `iopaint` z tą samą maską: jest szybszy, bo nie wymaga modelu dyfuzyjnego.

## Graf `assets/graf-z-image-inpaint.json`

`LoadImage` (11) i `LoadImageMask` (12, kanał `red`) → `GrowMask` (13, poszerza maskę o `expand` pikseli) → `InpaintModelConditioning` (14) → `KSampler` (8, `denoise` 1,0) → `VAEDecode` →
`ImageCompositeMasked` (15) → zapis (10). Ostatni krok wkleja wygenerowany obszar w **oryginał** przez tę samą maskę, więc poza maską piksele są identyczne z wejściem,
niezależnie od zniekształceń kodowania VAE. Bez niego cały obraz przechodzi przez VAE i lekko się zmienia, także tam, gdzie go nie dotykałeś.

Stan sprawdzenia (11.10.2026): serwer przyjął graf bez błędów walidacji (`przeplyw.py sprawdz` zwraca 0), wgranie obrazu i maski przez `obrazy` w planie działa.
Wykonanie na CPU nie zostało w tej paczce zmierzone ani obejrzane; oczekuj czasu szkicu Z-Image dla rozmiaru obrazu (kilka minut dla 512 × 320) i oceń brzeg okiem przy pierwszym uruchomieniu.

## Maska: biały to zmieniane

```bash
magick -size 512x320 xc:black -fill white -draw "rectangle 300,120 460,260" maska.png          # prostokąt
magick -size 512x320 xc:black -fill white -draw "ellipse 380,190 80,70 0,360" maska.png         # elipsa
magick -size 512x320 xc:black -fill white -draw "polygon 300,260 330,120 440,120 460,260" maska.png   # wielokąt
```

| Zasada | Powód |
|---|---|
| maska ma te same wymiary co obraz | węzły nie przeskalowują jej same; różne rozmiary kończą się błędem wykonania o niezgodnych wymiarach lub przesuniętym obszarem |
| obszar maski większy niż nowy przedmiot, z zapasem 8–16 px | model dorysowuje cień i styk; maska ciasno przy krawędzi daje twardy obrys |
| `expand` w `GrowMask` 6–12 px | poszerza maskę równomiernie i zmiękcza przejście; większe wartości zjadają otoczenie |
| maska z narzędzia (nie z ręki) dla nieregularnych kształtów | `rembg` (obiekt wycięty jako maska), `python-twarze` z MobileSAM (punkt lub ramka na obiekcie); zapisz maskę jako PNG w skali szarości |
| biały i czarny, bez półtonów poza brzegiem | półtony wewnątrz maski dają częściową zmianę; miękkość dodaje `expand` |

Maskę oglądaj nałożoną na obraz, zanim wyślesz zadanie:

```bash
magick podstawa.png \( -size 512x320 xc:red \( maska.png -evaluate multiply 0.45 \) -alpha off -compose CopyOpacity -composite \) -compose over -composite maska-podglad.png
```

## Prompt opisuje obszar, nie obraz

Do węzła tekstu (5) wpisz tylko to, co ma się znaleźć w masce, z cechami zgodnymi z resztą kadru: światło, materiał, kierunek cienia.
„A small green plant in a clay pot on the wooden windowsill, lit from the left by low morning sun” zadziała; „a bright room with a plant” przemaluje obszar innym światłem niż reszta.
Model nie widzi całości tak, jak ją widzisz: jeśli reszta ma ciepłe boczne światło, napisz to w prompcie, bo inaczej wstawka będzie świecić z góry.

## Kontrola wyniku

1. Obejrzyj wynik w skali 100% przy brzegu maski: szukasz jaśniejszego lub ciemniejszego obrysu i różnicy ziarna.
2. Sprawdź, że poza maską nic się nie zmieniło (`magick podstawa.png wynik.png -compose difference -composite \( maska.png -negate \) -compose multiply -composite -colorspace Gray -format '%[fx:maxima]' info:`; w grafie z wklejeniem wynik to 0).
3. Gdy obrys widać: zwiększ `expand` o 4 px albo wstaw `FeatherMask`; gdy kolor wstawki odstaje: dopisz w prompcie światło i temperaturę otoczenia.
4. Dwie nieudane próby na tym samym ziarnie zmieniają ziarno lub kształt maski, nie ustawienia próbnika.

## Dlaczego nie `denoise` poniżej 1,0

`InpaintModelConditioning` przy `noise_mask` równym `true` ogranicza zmianę do maski, więc `denoise` 1,0 (pełne generowanie w obszarze) nie rusza reszty. Obniżanie go sprawia, że obszar zachowuje strukturę oryginału
i nowy przedmiot się nie pojawia. To zmiana stylu w masce, nie dodanie obiektu; używaj jej wtedy, gdy o taki efekt chodzi (przemalowanie powierzchni).

## Powiązane

`iopaint` (usunięcie obiektu), `rembg` (maska obiektu), `flux-kontext` (gdy wystarcza polecenie), `references/parametryzacja-i-kolejka.md` (wgranie obrazu i maski jednym planem).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `comfyui` · danaco-id-0954 · plik `references/inpainting-z-maska.md`
