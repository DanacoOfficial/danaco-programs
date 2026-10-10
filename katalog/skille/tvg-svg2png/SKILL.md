---
name: tvg-svg2png
description: "Renderuje pliki i całe katalogi SVG do PNG silnikiem ThorVG 1.1.2 (tvg-svg2png): bardzo szybko, w dowolnej rozdzielczości, z kolorem tła, wsadowo w jednym procesie — do masowego eksportu ikon i znaków bez tekstu, podglądów i miniatur. Używaj, gdy trzeba szybko zamienić dziesiątki lub setki SVG z samą geometrią na PNG albo podejrzeć katalog ikon, także gdy użytkownik nie wymienia ThorVG. Element text jest pomijany bez ostrzeżenia, a rozdzielczość rozciąga rysunek bez zachowania proporcji — SVG z napisem, filtrami albo render kontrolny logo: resvg; PDF i EPS: rsvg-convert."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0622
  program: tvg-svg2png
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "ThorVG 1.1.2"
---

# tvg-svg2png — szybki render SVG bez tekstu

ThorVG to lekki silnik grafiki wektorowej z systemów wbudowanych (LVGL, Tizen). Rysuje kształty,
gradienty i ścieżki bardzo szybko, ale obsługuje węższy podzbiór SVG niż `resvg`: przede wszystkim
**nie rysuje tekstu**. Dlatego to narzędzie do hurtu — katalog ikon w jednym wywołaniu — a nie do
kontroli jakości logo.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `tvg-svg2png` (ThorVG 1.1.2, binarny program C++) |
| składnia | `tvg-svg2png PLIK.svg\|KATALOG [PLIK2.svg …] [-r SZERxWYS] [-b rrggbb]` |
| wynik | PNG **obok** każdego SVG, pod tą samą nazwą (nadpisuje istniejący); brak opcji `-o` |
| czas | 3 pliki w katalogu: 0,3 s łącznie |

## Kiedy tvg-svg2png, a kiedy inny renderer

| Zadanie | Program |
|---|---|
| setki ikon i znaków bez tekstu do PNG, podgląd katalogu SVG | **tvg-svg2png** |
| render kontrolny logo, SVG z tekstem, filtrami, maskami | `resvg` |
| PDF, EPS, kilka SVG w jeden PDF | `rsvg-convert` |
| animacja Lottie do GIF | `tvg-lottie2gif` |
| zmniejszenie pliku SVG | `svgo` |

## Przepisy

### 1. Katalog ikon wsadowo, z tłem

```bash przepis
mkdir -p ikony
for k in 1D4ED8 F59E0B 0F766E; do
  printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#%s"/></svg>' "$k" > "ikony/kolo-$k.svg"
done
tvg-svg2png ikony -r 128x128 -b ffffff > /dev/null
ls ikony/*.png | wc -l
magick identify -format '%f %wx%h\n' ikony/kolo-1D4ED8.png
# oczekiwane: 3
# oczekiwane: kolo-1D4ED8.png 128x128
```

### 2. Tekst znika bez ostrzeżenia

```bash przepis
cat > logo.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100"><rect width="200" height="100" fill="#0B0D14"/><circle cx="50" cy="50" r="30" fill="#1D4ED8"/><text x="100" y="60" font-family="Noto Sans" font-size="30" fill="#fff">Żółć</text></svg>
SVG
tvg-svg2png logo.svg -r 800x400
magick logo.png -crop 300x200+400+100 -format 'jasność w miejscu napisu: %[fx:maxima]\n' info:
resvg -w 800 logo.svg logo-resvg.png 2>/dev/null
magick logo-resvg.png -crop 300x200+400+100 -format 'resvg: %[fx:maxima]\n' info:
# oczekiwane: Generated PNG file
# oczekiwane: jasność w miejscu napisu: 0.078
# oczekiwane: resvg: 1
```

Kod wyjścia 0 i komunikat „Generated PNG file” — a napisu nie ma (zostało tło). Przed hurtowym
eksportem sprawdź, czy SVG nie mają tekstu: `grep -l '<text' *.svg`; takie pliki zamień na krzywe
(`inkscape -T`) albo renderuj `resvg`.

### 3. Rozdzielczość rozciąga rysunek

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100"><rect width="200" height="100" fill="#0B0D14"/></svg>' > pas.svg
tvg-svg2png pas.svg -r 800x800 > /dev/null
magick pas.png -format '%wx%h narożnik: %[hex:p{2,2}]\n' info:
# oczekiwane: 800x800 narożnik: 0B0D14
```

Prostokąt 2:1 wypełnił cały kwadrat — proporcje nie są zachowywane. Podawaj `-r` w proporcjach
`viewBox` albo dopełnij kadr później w `magick -gravity center -extent`.

## Pułapki

- PNG ląduje obok źródła i nadpisuje plik o tej samej nazwie — przy źródłach tylko do odczytu skopiuj
  SVG do katalogu roboczego.
- Elementy `<image>` z rastrem, filtry i część masek są pomijane lub upraszczane — porównaj kilka
  plików z `resvg`, zanim wyrenderujesz cały zestaw.
- Bez `-r` rozmiar wynika z `width`/`height` SVG; SVG bez nich daje mały obraz.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tvg-svg2png` · danaco-id-0622 · plik `SKILL.md`
