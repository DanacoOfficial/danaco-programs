---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/tla-i-kompozycja.md
temat: "Tła produktowe pod packshot i kompozycja z logo3d, integracja z innymi programami"
---

# Tła i kompozycja

## Kiedy czytać ten plik

Czytaj, gdy generujesz tło pod produkt albo logo, składasz grafikę z kilku źródeł albo łączysz sd-cpp z magick, rembg, logo3d, realesrgan lub ffmpeg.

### 15. Tło produktowe (backdrop) pod packshot i kompozycję

Modele dyfuzyjne słabo piszą tekst i słabo trzymają geometrię logo, więc do grafiki CI **nie generuj
całej reklamy jednym promptem**. Wygeneruj samo *tło* — gładkie studyjne, gradientowe albo fakturowe —
a produkt/logo dołóż osobno (przepis 16, `magick`, `inkscape`).

```bash
$N sd-cpp $Z -p "soft studio gradient backdrop, dark charcoal grey fading to black, empty product photography background, subtle top vignette, no objects, seamless" \
  --cfg-scale 1 --steps 4 -W 512 -H 512 --seed 21 --diffusion-fa -o tlo512.png
```

Wynik próby: 86,6 s, szczyt 12,6 GB — jednolity ciemny gradient bez obiektów i bez tekstu,
gotowy jako podkład. Uwagi praktyczne:

- **Trzymaj tło puste.** Frazy `no objects`, `empty`, `seamless` ograniczają halucynowanie
  przypadkowych przedmiotów, które psują packshot.
- **Format kadru.** Z-Image trenowano głównie pod kwadrat; do bannera poziomego generuj np. `-W 768
  -H 512` (czas rośnie z liczbą pikseli, sekcja „Wydajność") albo wygeneruj 512×512 i dokadruj/rozszerz
  w `magick`.
- **Powtarzalne serie teł** rób z jawnym `--seed` i numeracją `-o 'tlo_%02d.png' -b 4`, a ulubione
  ziarno odczytaj z metadanych (przepis 5) i podnieś rozdzielczość tym samym ziarnem.
- **Bezszwowa faktura** (tło kafelkowe pod www): dodaj `--circular` — wynik można powtarzać w poziomie
  i pionie bez widocznego szwu.
- Do jasnego studia zamień prompt na `seamless white studio backdrop, soft gradient, softbox lighting,
  empty`. Modele turbo z `--cfg-scale 1` reagują na krótkie, rzeczowe opisy sceny lepiej niż na długie.

### 16. sd-cpp + logo3d: tło generatywne pod przestrzennym logo

`logo3d` (skill `logo3d`, Blender Cycles) renderuje logo 3D **na przezroczystym tle** (`--scena
przezroczysta`, PNG RGBA), a sd-cpp dostarcza pod nie tło — to naturalny podział pracy: dyfuzja robi
atmosferę sceny, a `logo3d` czysty, ostry, powtarzalny logotyp z materiałem (złoto, chrom, szkło).

```bash
# 1) tło generatywne (jak w przepisie 15)
$N sd-cpp $Z -p "soft studio gradient backdrop, dark charcoal grey fading to black, empty, seamless" \
  --cfg-scale 1 --steps 4 -W 512 -H 512 --seed 21 --diffusion-fa -o tlo512.png
# 2) logo 3D na przezroczystym tle (RGBA), złoty materiał
logo3d --tekst DANACO --scena przezroczysta --material zloto --probki 24 --rozdzielczosc 512x512 -o logo_rgba.png
# 3) złożenie: logo wyśrodkowane na tle
magick tlo512.png logo_rgba.png -gravity center -composite packshot.png
# wariant: logo 60% i przesunięte, miękki cień pod logiem
magick tlo512.png \( logo_rgba.png -resize 60% \) -gravity center -geometry +0+40 -composite packshot2.png
```

Wynik próby: `logo3d` renderował **1,96 s** (24 próbki, 512×512, materiał złoto), plik RGBA 512×512
z kanałem alfa (średnie krycie alfa 0,08 — sam napis kryjący, reszta przezroczysta). Złożenie
`magick … -composite` trwa milisekundy i daje płaski PNG RGB 512×512 z logiem na wygenerowanym tle.
Uwagi:

- **Zgraj rozdzielczości.** Renderuj `logo3d` i tło w tym samym boku (tu 512×512), albo skaluj logo
  w kroku złożenia (`-resize`), żeby uniknąć nieostrości.
- **`--scena przezroczysta` jest kluczowe** — scena `studio`/`studio-jasne` daje PNG RGB 1920×1080
  z własnym tłem i nie nada się do nałożenia na tło z sd-cpp.
- **Materiał i światło logo** ustaw w `logo3d` (np. `--material chrom`, `--hdri city`), a nastrój tła
  w prompcie sd-cpp — dwa niezależne pokrętła, oba powtarzalne.
- **Cień/oprawę** dołóż w `magick` (np. `-shadow`) albo w `gimp`; dyfuzja nie musi ich malować.
- To rozwiązuje słabość modeli dyfuzyjnych z tekstem: napis marki pochodzi z `logo3d` (ostry,
  poprawny), nie z sd-cpp.

## Integracja z innymi programami serwera

- **magick:** kontrola wyniku (`magick identify`, `magick compare -metric RMSE a.png b.png null:`),
  zestawienia wariantów (`magick a.png b.png +append por.png`) i skalowanie wejścia do img2img.
- **realesrgan:** powiększenie gotowej grafiki (przepis 8). **rembg** i **transparent-background:**
  wycięcie obiektu na przezroczyste tło.
- **inkscape** i **gimp:** tekst, logo i retusz. Modele dyfuzyjne słabo piszą tekst, więc napisy dodawaj
  w edytorze.
- **logo3d:** przestrzenne logo (SVG/napis, Blender Cycles) na przezroczystym PNG RGBA, nakładane na
  tło z sd-cpp (przepis 16). Podział ról: sd-cpp — atmosfera/tło, logo3d — ostry, powtarzalny logotyp.
- **exiftool** i **jq:** audyt parametrów (przepis 5).
- **ffmpeg9:** konwersja wideo `.webm` do MP4 (`ffmpeg9 -i kot.webm -c:v libx264 -pix_fmt yuv420p kot.mp4`)
  i klatki kontrolne (`-vf "select=eq(n\,0)+eq(n\,4),tile=2x1"`).
- **comfyui:** te same pliki modeli w złożonych przepływach. Nie uruchamiaj ComfyUI i sd-cpp naraz,
  bo zabraknie RAM.
- **llama-cpp:** rozbudowanie albo przetłumaczenie promptu przed generowaniem (osobny proces, osobny model).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/tla-i-kompozycja.md`
