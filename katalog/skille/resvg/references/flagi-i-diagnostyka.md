# resvg — pełna tabela flag i checklisty diagnostyczne

Materiał uzupełniający do `SKILL.md`. Wersja programu: 0.48.1.

## Pełna tabela flag (`resvg --help`)

| Flaga | Domyślna wartość | Znaczenie praktyczne |
|---|---|---|
| `-w`, `--width` | — (natywny rozmiar `viewBox`) | szerokość docelowa w px, wysokość skaluje się proporcjonalnie |
| `-h`, `--height` | — | analogicznie dla wysokości |
| `-z`, `--zoom` | 1.0 | mnożnik rozmiaru natywnego, niezależny od `viewBox` |
| `--dpi` | 96 | rozdzielczość dla jednostek fizycznych (mm/cm/in) w SVG |
| `--background` | brak (przezroczyste) | kolor tła: nazwa CSS, `#rgb`, `#rrggbb` |
| `--stylesheet` | brak | wstrzykuje arkusz CSS przy rozwiązywaniu stylów — przydatne do podmiany kolorów marki bez edycji źródła SVG |
| `--languages` | `en` | lista języków dla `systemLanguage` (SVG z wariantami tekstu per język) |
| `--shape-rendering` | `geometricPrecision` | `optimizeSpeed` przy dużych plikach, gdy jakość krawędzi nieistotna |
| `--text-rendering` | `optimizeLegibility` | wpływa na kerning/ligatury |
| `--image-rendering` | `optimizeQuality` | `pixelated` do zachowania ostrych pikseli (np. ikony 1-bitowe powiększane) |
| `--resources-dir` | katalog pliku wejściowego | wymuś inny katalog bazowy dla ścieżek względnych — obowiązkowe przy `stdin` |
| `--font-family` | Times New Roman | font domyślny gdy SVG nie deklaruje `font-family` |
| `--font-size` | 12 | rozmiar domyślny |
| `--serif-family` / `--sans-serif-family` / `--cursive-family` / `--fantasy-family` / `--monospace-family` | Times New Roman / Arial / Comic Sans MS / Impact / Courier New | mapowanie generycznych rodzin CSS — **na tym serwerze te domyślne nazwy też mogą się nie mapować, jeśli fontconfig nie ma dokładnie takiej nazwy; zawsze podawaj realną nazwę z `fc-list`** |
| `--use-font-file` | — | wielokrotna, ładuje konkretny plik fontu |
| `--use-fonts-dir` | — | wielokrotna, ładuje cały katalog (np. `/danaco-nexus/danaco-programs/zasoby/kroje`) |
| `--skip-system-fonts` | wyłączone | pomija skanowanie systemu — szybsze, deterministyczne, wymaga jawnych fontów |
| `--list-fonts` | — | wypisuje załadowane fonty, nie renderuje |
| `--query-all` | — | lista ID + bbox, nie renderuje |
| `--export-id` | — | renderuj tylko wskazany element |
| `--export-area-page` | wyłączone | przy `--export-id`: zachowaj rozmiar całej strony |
| `--export-area-drawing` | wyłączone | przytnij do faktycznej treści (nie działa razem z `--export-id`) |
| `--perf` | wyłączone | czasy faz: Reading, XML Parsing, FontDB, SVG Parsing, Rendering, Saving |
| `--quiet` | wyłączone | wycisza ostrzeżenia — **nie używaj przy pierwszym teście nowego pliku** |

## Checklista diagnostyczna „tekst zniknął z renderu”

1. `resvg --query-all plik.svg` — czy ID elementu tekstowego w ogóle jest na liście? Jeśli nie: font się nie zmapował, element wypadł z drzewa.
2. `grep -o 'font-family="[^"]*"' plik.svg` — jakie nazwy fontów są w pliku? Czy to nazwy generyczne (`sans-serif`, `serif`) czy konkretne?
3. `fc-list | grep -i "NAZWA_Z_PLIKU"` — czy fontconfig zna dokładnie tę nazwę? Uwaga: nazwy w plikach zmiennoprzecinkowych (`Inter[opsz,wght].ttf`) rejestrują się pod nazwą rodziny bez nawiasu (np. po prostu „Inter”), sprawdź faktyczny wpis w `fc-list`.
4. Jeśli nazwa się nie zgadza: albo popraw `font-family` w źródle SVG na potwierdzoną nazwę, albo wymuś przez `--sans-serif-family "Nazwa"` (gdy SVG używa generycznej rodziny) lub `--use-font-file ścieżka.ttf --skip-system-fonts` (pełna kontrola, pomija fontconfig).
5. Uruchom ponownie z `--list-fonts` i porównaj z oczekiwaną nazwą — `--list-fonts` pokazuje realnie załadowane rodziny/warianty.
6. Renderuj ponownie i sprawdź `--query-all` — element tekstowy powinien się teraz pojawić z niezerowym bboxem.

## Skrypt pomocniczy: wsadowy eksport ikon z arkusza SVG

`scripts/wytnij_ikony.sh` w tym skillu wycina wszystkie elementy najwyższego poziomu z atrybutem `id` z jednego pliku „arkusza” SVG (np. eksport zestawu ikon z jednym `viewBox` i wieloma `<g id="...">`) do osobnych plików PNG o zadanej szerokości. Użycie:

```
scripts/wytnij_ikony.sh arkusz.svg katalog-wyjsciowy 128
```

Skrypt najpierw woła `--query-all`, żeby uzyskać listę ID, potem dla każdego ID woła `--export-id` z `--export-area-page`, żeby zachować spójną pozycję elementów względem siebie (przydatne przy siatkach ikon, gdzie pozycja ma znaczenie w dalszym montażu).

## Porównanie z alternatywami na serwerze

| Zadanie | Najlepsze narzędzie | Dlaczego nie resvg |
|---|---|---|
| Szybki podgląd bez wymogu wierności (np. miniatura w liście plików) | `rsvg-convert` | nieco szybszy start, wystarczająco wierny dla miniatur |
| Optymalizacja kodu SVG przed publikacją web | `svgo` | resvg nie modyfikuje źródła |
| Edycja geometrii, tekstu, warstw SVG | `inkscape` (wiersz poleceń) | resvg tylko renderuje |
| SVG z animacją (SMIL/CSS) — zrzut animowanej klatki | `chrome --headless --screenshot` / Playwright | resvg nie wykonuje animacji ani JS |
| Rasteryzacja strony PDF | `mutool draw` / `pdftoppm` | to nie jest SVG |
| Wektoryzacja bitmapy do SVG (kierunek odwrotny) | `potrace`, `vtracer` (w `python-druk`) | resvg tylko SVG→PNG, nie odwrotnie |
