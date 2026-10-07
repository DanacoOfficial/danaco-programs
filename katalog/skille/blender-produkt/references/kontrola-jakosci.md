---
skill: blender-produkt
danaco-id: danaco-id-0008
program: blender-produkt
plik: references/kontrola-jakosci.md
temat: "Kontrola wyniku packshotu: pomiary przepaleń, tła, wypełnienia i szumu; progi akceptacji; typowe błędy renderu"
---

# Kontrola jakości wyniku

## Kiedy czytać ten plik

Czytaj po każdym renderze oddawanym klientowi albo zapisywanym jako wzorzec, gdy wynik wygląda źle i
trzeba znaleźć przyczynę, oraz gdy trzeba zmierzyć wypełnienie kadru, przepalenia, kolor tła albo
szum. Polecenia mierzą gotowe pliki PNG programami `magick` i `ssimulacra2`; nie uruchamiają Blendera.

## Spis treści

1. Pomiary wyniku
2. Progi akceptacji
3. Typowe błędy w wyniku
4. Łączenie z innymi programami serwera

## 1. Pomiary wyniku

Wymiary i obecność kanału alfa:

```bash
magick identify packshot.png
```

Odsetek przepalonych pikseli na produkcie (wycinek z produktem, piksele z kanałem co najmniej 254):

```bash
magick packshot.png -crop 600x1400+700+300 -alpha off -separate -evaluate-sequence max \
  -threshold 99.6% -format "przepalone=%[fx:mean*100]%%\n" info:
```

Kolor tła w dwóch narożnikach: dokładnie biały dla sklepu albo równy szary bez winiety większej niż 3%:

```bash
magick packshot.png -format "%[hex:p{10,10}] %[hex:p{1990,1990}]\n" info:
```

Wypełnienie kadru, na renderze z `--tlo przezroczyste`:

```bash
magick produkt_alfa.png -alpha extract -threshold 50% -trim -format "%[fx:h/page.height*100]%%\n" info:
```

Szum: wycinek z renderu porównaj z wycinkiem renderu o czterokrotnie większej liczbie próbek:

```bash
ssimulacra2 ref_wycinek.png wynik_wycinek.png
```

Wynik co najmniej 88 oznacza obraz czysty. Pozycję wycinka `600x1400+700+300` i współrzędne narożnika
(1990, 1990) dopasuj do rozdzielczości renderu; wartości z poleceń odpowiadają rozdzielczości 2000 px.

## 2. Progi akceptacji

| Cecha | Próg |
|---|---|
| przepalone piksele na produkcie, poza odblaskami | do 2% powierzchni |
| wypełnienie kadru | 80–90% wysokości |
| ΔE koloru marki w widoku `Standard` | do 2 |
| linia horyzontu na tle | brak |
| cień kontaktowy pod produktem | obecny |
| winieta tła | do 3% |
| SSIMULACRA2 po odszumianiu | co najmniej 88 |

ΔE koloru marki mierz pipetą na płaskiej, oświetlonej frontalnie ściance produktu i porównuj z
wartością wzorcową klienta. Bez cienia kontaktowego produkt wygląda, jakby lewitował.

## 3. Typowe błędy w wyniku

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| kolor marki wyblakły lub przesunięty | widok AgX albo Filmic | `view_transform='Standard'` (opcja `--widok Standard`) |
| płaska, jednolita plama koloru | przepalenie w widoku `Standard` | mniejsza moc świateł, ekspozycja od −1 do −2 |
| linia na tle, ciemny pas u dołu | tło bez łuku albo za mała podłoga | tło z łukiem, podłoga poza kadrem |
| akwarelowe plamy na gładkim plastiku | za mało próbek przy odszumianiu | co najmniej 128 próbek |
| czarny metal | brak otoczenia do odbicia | HDRI świata albo duże jasne płaszczyzny |
| produkt lewituje | brak cienia kontaktowego | łapacz cieni lub podłoga, światło klucza z góry |
| render nie zapisał się, `cannot save` | ścieżka względna | `os.path.abspath` |
| w logu `CUEW initialization failed` | brak GPU | zachowanie normalne; render idzie na CPU |
| klatki obrotu z tyłu tła, ciemna ściana | obracana kamera zamiast produktu | obracaj produkt, nie kamerę |

## 4. Łączenie z innymi programami serwera

- Modele: zbiory w zasobach serwera `zasoby/3d/gltf-sample-assets`, `polyhaven`, `kenney`. Do renderu
  dawaj model nieskompresowany (oryginał, nie wersję po `gltf-transform optimize`): kompresja siatki i
  tekstur służy przesyłowi w WWW, a w renderze tylko obniża jakość.
- Materiały: `zasoby/3d/ambientcg` lokalnie albo dodatek ambientCG przez sieć. HDRI:
  `zasoby/media/blender/polyhaven-hdri-pelne`.
- Po renderze: `oxipng` i `magick` (kompresja, białe tło, kadr), `ssimulacra2` oraz skill
  `jakosc-obrazu-metryki` (ocena), `ffmpeg9` (obrót do MP4 lub WebM).
- Kolor marki: wartości z `tokeny-projektowe` lub `brand.yml`, konwersja sRGB na liniowy jak w
  `scripts/scena_produkt.py`.
- Druk 3D: kontrola dodatkiem `print3d_toolbox`, dalsza obróbka w `python-3d`, `freecad`, `openscad`.
- Obrót do wideo: klatki z `scripts/obrot_produktu.py` składa polecenie
  `ffmpeg9 -framerate 30 -i klatki/k_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 obrot.mp4`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `blender-produkt` · danaco-id-0008 · plik `references/kontrola-jakosci.md`
