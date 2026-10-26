---
skill: resvg
danaco-id: danaco-id-0604
program: resvg
plik: references/flagi-i-diagnostyka.md
temat: "Pełna tabela opcji resvg 0.48.1, diagnoza znikającego tekstu, porównanie rendererów, kompresja PNG"
---

# resvg — opcje i diagnostyka

Kiedy czytać ten plik: gdy przepisy z `SKILL.md` nie wystarczają — potrzebna jest opcja spoza
głównej tabeli, napis zniknął albo wygląda inaczej niż w projekcie, dwa renderery dają różny obraz
albo PNG trzeba przygotować do publikacji. Liczby pochodzą z prób na serwerze z 01.10 i 10.10.2026.

## Pełna tabela opcji (`resvg --help`, wersja 0.48.1)

| Opcja | Domyślnie | Uwagi praktyczne |
|---|---|---|
| `-w`, `--width`; `-h`, `--height` | rozmiar z pliku | jedna z nich skaluje proporcjonalnie; obie naraz mieszczą rysunek w ramce bez dopełnienia |
| `-z`, `--zoom` | 1 | mnożnik rozmiaru z pliku |
| `--dpi` | 96 | zakres 10–4000; tylko dla wymiarów w `mm`, `cm`, `in` |
| `--background` | przezroczyste | nazwa CSS albo `#rgb`, `#rrggbb` |
| `--stylesheet` | — | dodatkowy CSS przy rozwiązywaniu stylów; warianty kolorów marki bez edycji pliku |
| `--languages` | `en` | wybór gałęzi `<switch systemLanguage>` |
| `--shape-rendering` | `geometricPrecision` | `crispEdges` wyłącza wygładzanie krawędzi kształtów (piksel-art, siatki) |
| `--text-rendering` | `optimizeLegibility` | także `optimizeSpeed`, `geometricPrecision` |
| `--image-rendering` | `optimizeQuality` | `pixelated` przy powiększaniu osadzonych bitmap bez rozmycia |
| `--resources-dir` | katalog pliku wejściowego | obowiązkowe przy czytaniu ze stdin, gdy SVG ma `<image>` z plikiem |
| `--font-family` | Times New Roman | krój dla elementów bez `font-family` |
| `--font-size` | 12 | zakres 1–192 |
| `--serif-family`, `--sans-serif-family`, `--cursive-family`, `--fantasy-family`, `--monospace-family` | Times New Roman, Arial, Comic Sans MS, Impact, Courier New | żadnego z tych krojów nie ma na serwerze |
| `--use-font-file`, `--use-fonts-dir` | — | wielokrotne; dokładają kroje do bazy |
| `--skip-system-fonts` | wyłączone | bez skanowania systemu; szybciej i powtarzalnie, ale wtedy tylko kroje podane jawnie |
| `--list-fonts` | — | lista wczytanych krojów i mapowań ogólnych |
| `--query-all` | — | `id,x,y,szer,wys` każdego elementu z `id`; bez renderu |
| `--export-id` | — | jeden element, PNG przycięty do jego ramki |
| `--export-area-page` | wyłączone | z `--export-id`: płótno całej strony, element w swoim miejscu |
| `--export-area-drawing` | wyłączone | render całej sceny przycięty do treści; z `--export-id` ignorowane z ostrzeżeniem |
| `--perf` | — | czasy faz: Reading, XML Parsing, FontDB, SVG Parsing, Rendering, Saving |
| `--quiet` | — | wycisza ostrzeżenia, czyli jedyny sygnał zgubionego tekstu i błędnych kolorów |
| `-c` | — | PNG na stdout (potoki do `magick png:-`) |

## Napis zniknął albo ma inny krój — lista kontrolna

1. `resvg --query-all plik.svg` — czy `id` elementu tekstowego jest na liście? Brak oznacza, że
   krój się nie dopasował i element wypadł z drzewa.
2. `grep -o 'font-family="[^"]*"' plik.svg` — nazwa ogólna (`sans-serif`, `serif`) czy konkretna?
3. `fc-list : family | grep -i 'nazwa'` — czy fontconfig zna tę nazwę dokładnie? Kroje zmienne
   (`Inter[opsz,wght].ttf`) rejestrują się pod nazwą rodziny bez nawiasu.
4. Naprawa: prawdziwa nazwa w pliku; albo `--sans-serif-family "Noto Sans"` przy nazwie ogólnej;
   albo `--use-font-file krój.ttf --skip-system-fonts` dla pełnej kontroli.
5. Uwaga na mapowanie `--serif-family`: resvg używa kroju szeryfowego jako zastępstwa za każdy
   nieznaleziony krój. Gdy `serif` wskazuje istniejący krój, literówka w nazwie kroju marki nie daje
   już ostrzeżenia, tylko inny krój w PNG (sprawdzone: „Brak Kroju” wyrenderowany Noto Serif).
6. W logo zamień napis na krzywe (`hb-view --output-format=svg`, `inkscape --export-text-to-path`)
   — wtedy żaden renderer nie zależy od krojów na maszynie.

## Porównanie rendererów na tym samym pliku

Logo 400×200 z gradientem i tekstem, render do 800 px (01.10.2026):

| Renderer | Czas | PNG | PSNR wobec resvg |
|---|---|---|---|
| `resvg -w 800` | 0,05 s | 58 986 B | — |
| `rsvg-convert -w 800` | 0,04 s | 53 775 B | 50,1 dB |
| `inkscape --export-width=800` | 0,21 s | 217 325 B | 49,5 dB |
| `tvg-svg2png -r 800x400` | 0,03 s | 11 155 B | napis pominięty |

PSNR około 50 dB to różnice tylko w wygładzaniu krawędzi. Wybieraj renderer po funkcjach (PDF —
`rsvg-convert`, filtry i `--query-all` — resvg, edycja — `inkscape`), a różnicę ponad 1% pikseli
(`magick compare -metric AE -fuzz 5%`) traktuj jako błąd w pliku (brak kroju, nieobsługiwany filtr).

## Kompresja PNG po renderze

| Wariant | Rozmiar | Jakość |
|---|---|---|
| resvg, surowy | 58 986 B | — |
| `oxipng -o 3 --strip safe` | 16 130 B | bezstratnie |
| `pngquant --quality 80-95` | 10 697 B | PSNR 45,6 dB |
| `cwebp -q 90` | 9 984 B | PSNR 46,0 dB |

Logo i ikony: `oxipng` zawsze, `pngquant` przy publikacji na stronie. Przezroczystość zachowują
wszystkie trzy.

## Wydajność

- Logo i ikony: 2–60 ms na plik; najdroższa jest budowa bazy krojów (ok. 12 ms, `--perf`, faza
  FontDB), ponoszona przez każdy proces osobno.
- resvg nie ma trybu wsadowego. Setki plików: `parallel -j 8 resvg -w 128 {} {.}.png ::: *.svg`
  albo `--skip-system-fonts --use-font-file …`, które pomija skanowanie systemu.
- Render 8000 px szerokości logo trwa ułamek sekundy; ogranicza pamięć, nie czas.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `resvg` · danaco-id-0604 · plik `references/flagi-i-diagnostyka.md`
