---
skill: magick
danaco-id: danaco-id-0976
program: magick
plik: references/przepisy-podstawowe.md
temat: "magick – przepisy podstawowe (sprawdzone na serwerze)"
---
# magick – przepisy podstawowe (sprawdzone na serwerze)

Kiedy czytać ten plik: wykonujesz codzienną operację (skalowanie jakościowe, kadr, cień, winieta,
przezroczystość, odczyt PDF lub SVG) i chcesz gotowy zapis sprawdzony na serwerze.

ImageMagick 7.1.2-18 Q16 (`/usr/bin/magick`, pakiet systemowy). Polecenia: `magick`, `magick
identify`, `magick mogrify`, `magick montage`, `magick compare`. Kolejność operacji = kolejność
w poleceniu (od lewej).

## Limity (`magick -list resource`, sprawdzone 02.10.2026)

Szerokość i wysokość 32 000 px, obszar 256 MP, pamięć 1 GiB, map 2 GiB, dysk 2 GiB, wątki 31.
Polityka blokuje odczyt z URL/HTTP/HTTPS i składnię `@plik` (lista plików) – świadome
zabezpieczenie. `-limit memory 64MiB` może tylko OBNIŻYĆ limit (przy wielu procesach naraz).
Obrazy > 256 MP albo bardzo długie serie dużych plików → `vips` (strumieniowo, mała pamięć).

## PDF i SVG

- **Odczyt PDF działa** (`magick -density 150 plik.pdf strona.png` – sprawdzone 02.10.2026; wcześniejsza
  uwaga o zepsutym Ghostscripcie jest nieaktualna). Szybsza alternatywa: `pdftoppm -png -r 150 plik.pdf prefiks`.
- SVG renderuje delegat Inkscape (ostrzeżenia GTK nieszkodliwe); **zawsze `-density`**
  (`-density 300 logo.svg` → 100 jednostek = 313 px). Do SVG lepiej od razu `resvg`/`inkscape -w`.

## Przepisy

| Zadanie | Polecenie | Uwagi (wynik próby) |
|---|---|---|
| skala w prostokąt | `magick a.png -resize 800x600 b.png` | proporcje zachowane, nie przekracza żadnego wymiaru (0,1 s dla 1600×1200) |
| dokładny rozmiar z kadrowaniem | `-resize 800x600^ -gravity center -extent 800x600` | „cover” |
| skala jakościowa | `-colorspace RGB -filter Lanczos -resize 1200x -colorspace sRGB -unsharp 0x0.75+0.6+0.008` | zmniejszanie w świetle liniowym (drobne jasne detale nie ciemnieją) + lekkie wyostrzenie |
| kadr kwadratu ze środka | `-gravity center -crop 800x800+0+0 +repage` | bez `+repage` zostaje stare płótno |
| JPEG | `-quality 85` | do WWW lepiej `obrazy-www.sh` (jakość z pomiaru) |
| znak wodny | `magick -size 300x100 xc:none -gravity center -pointsize 30 -fill "rgba(255,255,255,0.6)" -annotate 0 "DANACO" znak.png` + `magick a.png znak.png -gravity southeast -geometry +40+40 -composite b.png` | |
| tekst z polskimi znakami | `-font Figtree-Bold` (nazwy: `magick -list font`) | jawny krój; `caption:` łamie wiersze w zadanym polu |
| wsadowo | `magick mogrify -resize 200x150 -format webp -path wyj *.png` | **bez `-format` nadpisuje oryginały** |
| arkusz miniatur | `magick montage *.png -tile 3x -geometry 300x300+6+6 -background '#222' arkusz.jpg` | |
| porównanie | `magick compare -metric RMSE a.png b.png roznica.png` | wartość w nawiasie 0–1; do jakości percepcyjnej `ssimulacra2` |
| metadane | `-auto-orient -strip` | **najpierw** orientacja, potem usunięcie (inaczej obraz zostaje obrócony źle) |
| przezroczystość → tło | `-background white -alpha remove -alpha off` | |
| przycięcie pustych brzegów | `-trim +repage` | `-fuzz 3%` przy szumie |
| dopełnienie do kwadratu | `-background none -gravity center -extent 1024x1024` | favicon, awatar |
| cień | `\( +clone -background black -shadow 60x25+0+30 \) +swap -background none -layers merge +repage` | |
| winieta, korekta | `-vignette 0x80`, `-modulate 100,110`, `-sigmoidal-contrast 3x50%` | delikatnie; sigmoida nie przepala świateł |
| głębia | `-depth 8` | magick domyślnie zapisuje PNG 16-bit przy niektórych operacjach – plik 2× większy |

Więcej (warianty `-resize`, podwyrażenia, tryby `-compose`, `-fx`, generatory teł):
`references/operatory-zaawansowane.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `magick` · danaco-id-0976 · plik `references/przepisy-podstawowe.md`
