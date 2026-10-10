---
name: rsvg-convert
description: "Konwertuje SVG do PNG, PDF (1.4–1.7), PS i EPS silnikiem librsvg 2.61 (cairo, pango): rozmiar w px, mm albo cm z DPI, tło, dodatkowy arkusz CSS, jeden element po id, kilka SVG w jeden wielostronicowy PDF, rysunek na stronie A4 z marginesami, wersje językowe z jednego pliku, potoki stdin i stdout. Używaj zawsze, gdy SVG ma trafić do PDF albo druku (logo do drukarni, plansze, identyfikatory i certyfikaty z szablonu, wykres do raportu), gdy potrzebny jest wymiar fizyczny, albo jako drugi renderer PNG do porównania z resvg, także gdy użytkownik nie wymienia rsvg-convert. Najwierniejszy PNG z filtrami: resvg."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/usr/bin/rsvg-convert z pakietu librsvg2-bin, dowiązanie w /danaco-nexus/danaco-programs/bin); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0606
  program: rsvg-convert
  dziedzina: grafika
  plik: SKILL.md
  wersja-programu: "2.61.3"
---

# rsvg-convert — SVG do PNG, PDF, PS i EPS

`rsvg-convert` to program biblioteki librsvg — tego samego silnika SVG, którego używają GNOME, GIMP
i `vips`. Rysuje przez cairo, tekst składa pango z harfbuzz i fontconfig. Jako jedyny z rendererów
na serwerze oddaje **wektorowy PDF, PS i EPS** z tekstem do zaznaczenia i osadzonymi krojami.

## Kiedy sięgać, a kiedy po sąsiada

| Zadanie | Narzędzie |
|---|---|
| SVG do PDF albo EPS dla drukarni, dokumentu, plansz | **rsvg-convert** |
| kilka SVG w jeden PDF, rysunek na stronie A4 z marginesami | **rsvg-convert** |
| wymiar fizyczny (`-w 5cm -d 300`), seria z szablonu SVG | **rsvg-convert** |
| PNG wierny wobec filtrów i masek, lista elementów `--query-all` | `resvg` |
| tysiące ikon bez tekstu jednym procesem | `tvg-svg2png` |
| zmniejszenie SVG | `svgo` — `rsvg-convert -f svg` plik powiększa |
| edycja, tekst na krzywe, eksport z warstwami | `inkscape` |

`magick plik.svg` renderuje SVG przez Inkscape (wolno, ostrzeżenia GTK) — renderuj
`rsvg-convert` albo `resvg`, a `magick` stosuj dopiero do PNG.

## Najważniejsze opcje

`rsvg-convert [OPCJE] plik.svg [plik2.svg …] -o wynik`

| Opcja | Znaczenie |
|---|---|
| `-f png\|pdf\|pdf1.4…pdf1.7\|ps\|eps\|svg` | format; domyślnie PNG niezależnie od rozszerzenia `-o` |
| `-o PLIK` | wynik; bez niego dane idą na stdout |
| `-w`, `-h` | wymiar z jednostką (`512`, `5cm`, `80mm`); bez `-a` obie naraz rozciągają obraz |
| `-a`, `--keep-aspect-ratio` | mieści obraz w prostokącie `-w`×`-h` z zachowaniem proporcji |
| `-z`, `-x`, `-y` | powiększenie całości albo osobno w osiach |
| `-d`, `-p` | DPI poziome i pionowe (domyślnie 96) dla jednostek fizycznych |
| `--page-width`, `--page-height`, `--left`, `--top` | strona PDF/PS i położenie rysunku |
| `-b KOLOR` | tło pod przezroczystością (`white`, `#fff`, `rgba(…)`) |
| `-s PLIK.css` | dodatkowy arkusz CSS |
| `-i ID`, `--export-id` | jeden element (z `#` albo bez); `--id` nie istnieje |
| `-l pl` | gałąź `<switch systemLanguage>` |
| `-u` | zdejmuje limit rozmiaru dużych, zaufanych plików |

Kody wyjścia: 0 sukces; 1 brak pliku, uszkodzony XML, brak `id`, wynik ponad 32 767 px.
Pominięty obraz i zastąpiony krój dają **kod 0 bez komunikatu** (pułapki niżej).

## Przepisy

Każdy przepis tworzy własne dane; pliki z tekstem używają kroju `DejaVu Sans` obecnego w fontconfig.

### 1. Wektorowy PDF z kilku plików, tekst zostaje tekstem

Każdy plik SVG staje się stroną w swoim rozmiarze (px × 72/96 = pt). Tekst można zaznaczyć,
a kroje są osadzone podzbiorem.

```bash przepis
for n in 1 2; do
  printf '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><rect width="400" height="200" fill="#1d4ed8"/><text x="30" y="110" font-family="DejaVu Sans" font-size="40" fill="#fff">Strona %s: Zażółć</text></svg>' "$n" > s$n.svg
done
rsvg-convert -f pdf -o katalog.pdf s1.svg s2.svg
pdfinfo katalog.pdf | grep -E '^(Pages|Page size)' | tr -s ' '
pdftotext katalog.pdf - | head -1
pdffonts katalog.pdf | tail -1 | cut -c1-30
# oczekiwane: Pages: 2
# oczekiwane: 300 x 150 pts
# oczekiwane: Strona 1: Zażółć
# oczekiwane: DejaVuSans
```

### 2. Rysunek na stronie A4 z marginesami

Wspólny format strony dla plansz i ulotek: strona A4, logo szerokości 80 mm, 20 mm od lewego
i górnego brzegu, proporcje zachowane przez `-a`.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="200"><rect width="400" height="200" rx="24" fill="#1d4ed8"/></svg>' > logo.svg
rsvg-convert -f pdf --page-width 210mm --page-height 297mm --left 20mm --top 20mm -w 80mm -a logo.svg -o a4.pdf
pdfinfo a4.pdf | grep 'Page size'
pdftoppm -r 72 -png a4.pdf strona
magick strona-1.png -format 'rog:%[pixel:p{30,30}] logo:%[pixel:p{100,80}]\n' info:
# oczekiwane: 595.276 x 841.89 pts (A4)
# oczekiwane: logo:srgb(29,78,216)
```

### 3. Druk: wymiar w centymetrach i DPI

DPI działa tylko wtedy, gdy wymiar ma jednostkę fizyczną (w pliku albo w `-w`/`-h`). Przy samym
`viewBox` i pikselach decydują `-w`, `-h`, `-z`.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="#f59e0b"/></svg>' > znak.svg
printf '<svg xmlns="http://www.w3.org/2000/svg" width="50mm" height="50mm" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40"/></svg>' > mm.svg
rsvg-convert -w 5cm -d 300 -p 300 znak.svg -o 5cm.png
rsvg-convert mm.svg -o mm96.png
rsvg-convert -d 300 -p 300 mm.svg -o mm300.png
magick identify -format '%f %wx%h\n' 5cm.png mm96.png mm300.png
# oczekiwane: 5cm.png 591x591
# oczekiwane: mm96.png 189x189
# oczekiwane: mm300.png 591x591
```

### 4. Warianty kolorów przez CSS — atrybut a `style`

Reguła CSS nadpisuje kolor zapisany atrybutem, ale nie kolor w atrybucie `style` — tam potrzebne
jest `!important`.

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20"><rect id="a" width="20" height="20" fill="#6c5ce7"/><rect id="b" x="20" width="20" height="20" style="fill:#6c5ce7"/></svg>' > id.svg
echo '#a, #b { fill: #00b894; }' > zwykly.css
echo '#a, #b { fill: #00b894 !important; }' > wazny.css
rsvg-convert -s zwykly.css id.svg -o z.png; rsvg-convert -s wazny.css id.svg -o w.png
magick z.png -format 'zwykly: atrybut %[pixel:p{5,5}] style %[pixel:p{25,5}]\n' info:
magick w.png -format 'important: style %[pixel:p{25,5}]\n' info:
# oczekiwane: zwykly: atrybut srgb(0,184,148) style srgb(108,92,231)
# oczekiwane: important: style srgb(0,184,148)
```

### 5. Obraz spoza katalogu SVG znika bez komunikatu

librsvg czyta obrazy tylko z katalogu pliku SVG i jego podkatalogów. Ścieżka `../` albo
bezwzględna daje pustkę przy kodzie 0.

```bash przepis
mkdir -p proj/pod poza
magick -size 10x10 xc:red proj/pod/czerwony.png; magick -size 10x10 xc:blue poza/niebieski.png
printf '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="10"><image href="pod/czerwony.png" width="10" height="10"/><image x="10" href="../poza/niebieski.png" width="10" height="10"/></svg>' > proj/obrazy.svg
rsvg-convert proj/obrazy.svg -o wynik.png; echo "kod $?"
magick wynik.png -format 'pod: %[pixel:p{5,5}] poza: %[pixel:p{15,5}]\n' info:
# oczekiwane: kod 0
# oczekiwane: pod: srgba(255,0,0,1) poza: srgba(0,0,0,0)
```

Grafiki trzymaj obok SVG albo osadzaj jako `data:image/png;base64,…`. Przy czytaniu ze stdin
(`rsvg-convert -`) katalogu bazowego nie ma wcale, więc działają tylko obrazy `data:`.

### 6. Jeden element po id

```bash przepis
printf '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100"><rect width="200" height="100" fill="#eee"/><circle id="kolko" cx="150" cy="50" r="30" fill="#1d4ed8"/></svg>' > arkusz.svg
rsvg-convert -i kolko arkusz.svg -o kolko.png
magick identify -format '%wx%h\n' kolko.png
rsvg-convert -i nie-ma arkusz.svg -o x.png 2>&1 || echo "kod $?"
# oczekiwane: 60x60
# oczekiwane: kod 1
```

## Pułapki

- `-o wynik.pdf` bez `-f pdf` zapisze PNG z rozszerzeniem `.pdf` — format wybiera tylko `-f`.
- Brakujący krój zastępuje fontconfig (najczęściej Noto Sans) bez komunikatu. Przed wysłaniem PDF
  sprawdź `pdffonts`; w logo napis zamień na krzywe.
- `-w` i `-h` naraz bez `-a` rozciągają rysunek; stały kadr (Open Graph 1200×630) składaj
  w `magick` z tłem o dokładnym wymiarze.
- `-b` nic nie zmienia, gdy SVG sam maluje całe płótno.
- PDF ze zdjęciem JPEG jest wielokrotnie większy od JPEG (cairo zapisuje obraz bez kompresji
  stratnej) — przepuść go przez `gs -dPDFSETTINGS=/printer` (`references/druk-pdf-i-seria.md`).
- Kolory w PDF są w RGB; drukarnia CMYK wymaga konwersji `gs` albo profilu ICC.
- Wynik nie może mieć więcej niż 32 767 px w żadnym wymiarze (kod 1); plik z rozdmuchanymi
  encjami XML jest odrzucany także z `-u`.
- Animacja SMIL i skrypty nie są wykonywane — powstaje stan początkowy.

## Pliki paczki

- `references/druk-pdf-i-seria.md` — wersje językowe z jednego pliku, seria identyfikatorów
  i certyfikatów z szablonu, zdjęcia w PDF i ich rozmiar, CMYK dla drukarni, wykres z CSV,
  porównanie z innymi rendererami, wydajność i limity; sięgnij przy produkcji dokumentów do druku
  albo serii plików.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `rsvg-convert` · danaco-id-0606 · plik `SKILL.md`
