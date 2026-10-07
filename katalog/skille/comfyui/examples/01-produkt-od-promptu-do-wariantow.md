# Przykład 1: wizualizacja produktu (krzesło) – szkice, finał, wariant, wycięcie tła

**Zadanie.** Pracownia „Brzoza” potrzebuje koncepcyjnych wizualizacji krzesła z drewna brzozy
(zanim powstanie zdjęcie/render 3D): kilka szkiców do wyboru, finał 512 px, wariant „orzech”,
wersja na przezroczystym tle do makiety strony.

```bash
C=/danaco/programy/katalog/skille/comfyui/scripts/comfy.py
R=/danaco/programy/katalog/skille/comfyui/references
python3 $C start . --port 19070 --watki 8                       # gotowy po 14 s, RAM wolny 111 GB
P="a minimalist birch wood dining chair, product photo, light grey seamless studio background, soft window light, high detail, natural wood grain"
python3 $C uruchom $R/graf-z-image-turbo-gguf.json --ustaw "5.text=$P" --ustaw 7.width=384 --ustaw 7.height=384 --ustaw 10.filename_prefix=szkic --ziarna 7,8
python3 $C uruchom $R/graf-z-image-turbo-gguf.json --ustaw "5.text=$P" --ustaw 10.filename_prefix=krzeslo --ziarna 42
python3 $C uruchom $R/graf-z-image-img2img.json --wejscie output/krzeslo_s42_00001_.png --katalog-serwera . --ustaw 8.denoise=0.6 --ustaw 10.filename_prefix=orzech
python3 $C stop .
rembg i output/krzeslo_s42_00001_.png krzeslo-alfa.png
```
**Wyniki (02.10.2026):** szkice 384 px: 159 s i 150 s (18 s/krok); finał 512 px: 265 s (31 s/krok,
z wczytaniem modeli); img2img 0,6: 264 s; 0,85: 240 s; rembg: 16 s (maska 15,6% kadru, czysta).
Pliki: `ziarna-szkice.jpg` (ziarno 7, 8, 42), `img2img-denoise-0-0.6-0.85.jpg`, `krzeslo-bez-tla.jpg`.

**Ocena.** Finał (ziarno 42): proporcje krzesła wiarygodne, słoje drewna, miękkie światło, czyste
tło – poziom koncepcji/moodboardu, nie zdjęcia katalogowego (to dopiero `blender` z modelem 3D albo
fotografia). Wariant kolorystyczny przez img2img okazał się złą drogą: 0,6 nie zmienia barwy, 0,85
zmienia projekt (dodane siedzisko tapicerowane) – dla wariantów materiałowych lepszy jest render 3D
z podmianą materiału albo maska + korekta barwy. Ziarna zapisane w nazwach plików (`_s42`) –
ten sam graf + ziarno + rozmiar odtwarza obraz; to samo ziarno przy INNYM rozmiarze daje inny obraz
(sprawdzone: ziarno 42 w 384 px vs 512 px – inne krzesło, RMSE 12,3%; szum latentny ma inny kształt) – wybrany szkic powiększa się przez skalowanie i img2img z niskim
`denoise` (0,3–0,45), nie przez ponowne generowanie w większym rozmiarze.
**Licencja:** Z-Image Turbo – Apache 2.0 (wg karty modelu; potwierdź przed użyciem komercyjnym).
