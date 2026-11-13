---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/scaling-and-sharpness.md
temat: "Skalowanie obrazów: filtr, światło liniowe, wyostrzenie po zmniejszeniu, powiększanie"
---
# Skalowanie i ostrość

Kiedy czytać ten plik: zmniejszasz zdjęcie albo grafikę i wynik ma wyglądać dobrze przy 100%, a nie tylko „być mniejszy”.

## Trzy decyzje

### 1. Światło liniowe

Wartości sRGB nie są proporcjonalne do ilości światła. Uśrednianie ich wprost (tak działa `-resize` bez dodatków) przyciemnia drobne jasne detale: gwiazdy, iskry, jasne gałęzie na ciemnym tle, drobne litery.

Pomiar (`10.10.2026`, szachownica 1 px czarny/biały zmniejszona o połowę, średnia jasność wyniku):

| Sposób | Wynik (0–255) | Co to znaczy |
|---|---|---|
| `-resize 50%` wprost | 128 | fizycznie za ciemno: połowa wartości, nie połowa światła |
| `-colorspace RGB -resize 50% -colorspace sRGB` | 188 | tyle światła, ile było na wejściu |

Dla zdjęć krajobrazowych o miękkich przejściach różnica jest niewidoczna; dla miniatur ze światłami, rastrem, drobnym tekstem i śniegiem na ciemnym tle jest wyraźna. Skalowanie liniowe daje czasem delikatne halo przy bardzo kontrastowych krawędziach; wtedy zejdź do filtra `Mitchell` albo `Catrom`.

Uwaga zapisu: w ImageMagick 7 `-colorspace RGB` oznacza RGB liniowy, a `sRGB` to wartości ekranowe. Nie myl z `-colorspace sRGB` użytym na obrazie, który już jest sRGB (nic nie zrobi).

### 2. Filtr

| Filtr | Kiedy | Uwaga |
|---|---|---|
| `Lanczos` | zmniejszanie zdjęć (domyślny wybór) | ostry, może dać cienkie pierścienie przy wysokim kontraście |
| `Mitchell`, `Catrom` | zmniejszanie grafiki z krawędziami, liniowe skalowanie | mniej pierścieni |
| `Triangle` | podgląd, miniatury „na szybko” | miękki |
| `Point` | piksel-art, powiększanie arkusza oglądanego w 100% | bez wygładzania |
| `Box` | cała liczba całkowita (np. 50%) na grafice płaskiej | bez rozmycia |

Czasy na zdjęciu 1920×1289 do 480 px są takie same (0,07 s dla Lanczos, Triangle, Catrom; Mitchell 0,10 s), więc filtr wybierasz po wyglądzie, nie po cenie.

### 3. Wyostrzenie po zmniejszeniu

Zmniejszenie odbiera ostrość, bo uśrednia sąsiednie piksele. Lekkie wyostrzenie po skalowaniu (nigdy przed) odtwarza wrażenie szczegółu.

| Ustawienie | Efekt (odchylenie std. jasności obrazu 480 px) |
|---|---|
| bez wyostrzenia | 7,50 |
| `-unsharp 0x0.75+0.6+0.008` | 7,74 (zalecane: widoczne dopiero obok porównania) |
| `-unsharp 0x2+1.5+0` | 9,05 (przesada: aureole przy krawędziach) |

Składnia `-unsharp promieńxsigma+ilość+próg`: sigma 0,5–1,0 przy miniaturach, ilość 0,5–1,0, próg 0,005–0,02 chroni gładkie niebo przed wzmocnieniem szumu. Zbyt mocne wyostrzenie wychodzi na JPEG-u jako brudne ziarno, które koder musi zakodować, więc rośnie rozmiar pliku.

Wzór gotowy:

```bash
magick we.jpg -auto-orient -colorspace RGB -filter Lanczos -resize 960x -colorspace sRGB \
  -unsharp 0x0.75+0.6+0.008 -strip wy.png
```

## Powiększanie

Powiększenie `-resize 200%` nie dodaje informacji; `Lanczos` powiększa ostro, ale miękko i z pierścieniami. Granica rozsądku bez sieci: 1,5×. Powyżej tego użyj `realesrgan` i obejrzyj wynik w 100%: sieci dorysowują fakturę skóry, liści i tkanin, więc twarze i tekst sprawdzaj osobno. Nie podawaj powiększonego pliku jako „jakości oryginalnej”.

## Kadr po skalowaniu czy przed

Kadr przed skalowaniem (pełna rozdzielczość), skalowanie po kadrze. Dla trzech formatów z jednego zdjęcia (16:9, 1:1, 4:5) wykonaj trzy kadry z oryginału, nie trzy skalowania z jednego wyciętego środka.

## Wymiary do `srcset`

Szerokości 480, 960, 1600 i 2400 pokrywają telefon, tablet, laptop i ekran 4K z ekranem Retina w jednym zestawie. Obraz wyświetlany w kolumnie 720 px potrzebuje 720 px dla ekranu 1× i 1440 px dla 2×. Pomijaj szerokości większe niż oryginał.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/scaling-and-sharpness.md`
