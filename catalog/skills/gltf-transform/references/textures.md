---
skill: gltf-transform
danaco-id: danaco-id-0017
program: gltf-transform
plik: references/textures.md
temat: "Tekstury modelu glTF: WebP, AVIF, KTX2, rozdzielczość, pamięć GPU, dobór do rozmiaru na ekranie"
---

# Tekstury modelu glTF

## Kiedy czytać ten plik

Czytaj go, gdy `inspect` pokazuje, że waga modelu siedzi w sekcji `TEXTURES`, gdy wybierasz format
tekstur (WebP, AVIF, KTX2), gdy strona z kilkoma modelami zwalnia albo zawiesza telefony, albo gdy
trzeba dobrać rozdzielczość do tego, jak duży model będzie na ekranie.

## Spis treści

1. Dwie różne liczby: waga pliku i pamięć GPU
2. Formaty: WebP, AVIF, KTX2
3. Rozdzielczość tekstur
4. Wywołania
5. Kontrola wyniku

## 1. Dwie różne liczby: waga pliku i pamięć GPU

Tekstura w modelu ma dwa koszty, na które działają różne operacje:

| Koszt | Czego dotyczy | Co go zmniejsza |
|---|---|---|
| waga pliku (pobieranie) | rozmiar skompresowanego obrazu w pliku `.glb` | zmiana formatu na WebP albo AVIF, zmniejszenie rozdzielczości |
| pamięć GPU po wczytaniu (`gpuSize`) | bitmapa po zdekodowaniu, zależna od liczby pikseli | wyłącznie zmniejszenie rozdzielczości albo format zasobów GPU (KTX2) |

Konsekwencja, którą łatwo przeoczyć: konwersja PNG do WebP zmniejsza plik, ale pamięć GPU zostaje
dokładnie ta sama. Na modelu z pięcioma teksturami JPEG 2048 na 2048 każda tekstura zajmowała
22,37 MB VRAM niezależnie od tego, czy była w JPEG, WebP czy AVIF; po zejściu do 1024 pikseli —
5,59 MB, a do 512 — 1,40 MB. Na stronie z kilkoma modelami licz sumę `gpuSize` z raportu `inspect`:
telefony mają na to setki megabajtów i po przekroczeniu zaczynają gubić tekstury albo zamykają kartę.

## 2. Formaty: WebP, AVIF, KTX2

### WebP

`--texture-compress webp` albo polecenie `gltf-transform webp`. Szerokie wsparcie przeglądarek, dobry
kompromis jakości do rozmiaru, szybkie kodowanie. Domyślny, bezpieczny wybór dla stron.

### AVIF

`--texture-compress avif`. Lepsza kompresja niż WebP przy tej samej jakości: na modelu hełmu plik
z AVIF miał 908 348 B wobec 1 443 004 B z WebP (oba z Meshopt), czyli około jednej trzeciej mniej.
Cena:

- kodowanie około piętnaście razy wolniejsze (9,19 s wobec 0,72 s na tym samym modelu);
- dekodowanie w przeglądarce wolniejsze;
- słabsze wsparcie w silnikach 3D, zwłaszcza starszych wersjach bibliotek.

Wybieraj AVIF tam, gdzie liczy się każdy kilobajt (katalogi z setkami modeli), i po sprawdzeniu,
że używana biblioteka renderująca go obsługuje. Dla pojedynczego modelu na stronie zwykle nie warto.

### KTX2 (BasisU)

Format zasobów gotowych dla GPU: dekompresja odbywa się na karcie graficznej, bez rozpakowywania do
pełnej bitmapy, więc daje najniższe zużycie VRAM z trzech opcji. `gltf-transform` na tym serwerze go
nie wytworzy, ponieważ nie ma tu programu `toktx` (sprawdzone: brak `toktx` i `basisu`). Tekstury KTX2
wykonuje `gltfpack` z opcją `-tc`. Przy scenach z bardzo wieloma teksturami jednocześnie w pamięci
(rozbudowane środowiska 3D, nie pojedynczy produkt) różnica VRAM między WebP a KTX2 bywa decydująca
dla płynności na słabszych urządzeniach.

### Wybór

| Sytuacja | Format |
|---|---|
| pojedynczy model lub kilka na stronie, typowa przeglądarka | WebP |
| katalog z setkami modeli, liczy się każdy kilobajt, biblioteka obsługuje AVIF | AVIF |
| scena z dziesiątkami dużych tekstur, urządzenia mobilne | KTX2 przez `gltfpack` |
| model do dalszej obróbki w innych programach | pomiń kompresję tekstur w pliku, zostaw PNG lub JPEG |

## 3. Rozdzielczość tekstur

Tekstura nie powinna mieć więcej pikseli, niż model zajmie na ekranie. Pomiar na hełmie pokazuje skalę
korzyści:

| Rozdzielczość tekstur | Rozmiar pliku | VRAM na teksturę | PSNR renderu |
|---|---|---|---|
| 2048 | 1 340 320 B | 22,37 MB | 39,4 dB |
| 1024 | 442 328 B | 5,59 MB | 36,8 dB |
| 512 | 204 844 B | 1,40 MB | 32,9 dB |

Wnioski:

1. Model wyświetlany w oknie 500–800 pikseli nie potrzebuje tekstur 2K. Zejście do 1024 dało plik
   ponad trzy razy mniejszy (w odniesieniu do wersji 2048 z kompresją) i czterokrotnie mniej VRAM
   przy różnicy widocznej dopiero w powiększeniu.
2. Tekstury 2K zostaw dla konfiguratorów, w których klient przybliża model.
3. 512 pikseli pasuje do miniatur w listach; budżet miniatury to około 300 KB razem z teksturami.
4. Dobieraj rozdzielczość do największego rozmiaru, w jakim model realnie się pojawia, a nie do
   rozdzielczości źródła ze skanu czy rzeźbiarskiego eksportu.

## 4. Wywołania

```
gltf-transform optimize we.glb wy.glb --compress meshopt --texture-compress webp --texture-size 1024
gltf-transform resize we.glb wy.glb --width 1024 --height 1024
gltf-transform webp we.glb wy.glb
```

`--texture-size` w `optimize` ogranicza dłuższy bok tekstury. `resize` ustawia szerokość i wysokość
wprost, więc przy tekstach nieskwadratowych sprawdź proporcje w raporcie `inspect` po operacji.
Samo `webp` zmienia format i nie rusza rozdzielczości.

## 5. Kontrola wyniku

1. `gltf-transform inspect wynik.glb` — w sekcji `TEXTURES` typ obrazu ma być `image/webp` (albo
   `image/avif`), a `gpuSize` zgodny z oczekiwaną rozdzielczością.
2. Render oryginału i wyniku w docelowym rozmiarze kadru, PSNR co najmniej 35 dB
   (render przez `model-viewer-kadr`, porównanie `magick compare -metric PSNR`).
3. Dla tekstur z szumem szczegółów (skany, mapy normalnych) oceniaj render powiększony, bo
   zbyt agresywne zmniejszenie psuje oświetlenie z mapy normalnych bardziej niż kolor bazowy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-transform` · danaco-id-0017 · plik `references/textures.md`
