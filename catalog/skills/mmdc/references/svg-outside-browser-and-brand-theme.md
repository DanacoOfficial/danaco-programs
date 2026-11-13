---
skill: mmdc
danaco-id: danaco-id-0582
program: mmdc
plik: references/svg-outside-browser-and-brand-theme.md
temat: "SVG z mmdc poza przeglądarką: etykiety HTML i foreignObject, konwersje resvg i rsvg-convert, motyw marki, PDF i PNG"
---

# SVG poza przeglądarką i motyw marki

## Kiedy czytać ten plik

Czytaj go, gdy diagram z `mmdc` ma trafić do PDF, dokumentu biurowego, prezentacji lub pliku PNG robionego innym
programem niż `mmdc`, gdy po konwersji węzły są puste, gdy zniknęły spacje między słowami albo gdy diagram ma mieć
kolory marki zamiast wbudowanych motywów.

## Spis treści

1. Problem etykiet HTML
2. Rozwiązanie: etykiety tekstowe
3. Motyw marki
4. Konwersja SVG
5. PNG i PDF wprost z mmdc
6. Kontrola wyniku
7. Chromium w piaskownicy agenta
8. Praca masowa i ikony

## 1. Problem etykiet HTML

Domyślnie `mmdc` wpisuje tekst węzłów jako HTML w elemencie `<foreignObject>`. Prosty flowchart z czterema węzłami ma
14 takich elementów. Przeglądarka to pokaże, ale `rsvg-convert`, `resvg`, Inkscape, LibreOffice, PowerPoint i
większość konwerterów SVG do PDF nie renderują `foreignObject`: wychodzą puste prostokąty bez tekstu (sprawdzono:
`rsvg-convert f.svg` pokazuje same kształty).

## 2. Rozwiązanie: etykiety tekstowe

Wyłącz etykiety HTML w konfiguracji (`htmlLabels` równe `false` globalnie i w sekcji `flowchart`). Wtedy tekst
trafia do `<text>` i `<tspan>`, a liczba elementów `foreignObject` wynosi 0. Skrypt `scripts/przygotuj-konfiguracje.sh`
zapisuje gotowy plik `motyw-marki.json`; użycie:

```bash
mmdc -q -p pcfg.json -c motyw-marki.json -b '#0B0D14' -i f.mmd -o f.svg
```

## 3. Motyw marki

Wbudowane motywy (`default`, `dark`, `forest`, `neutral`) mają własną paletę. Tylko motyw `base` respektuje
`themeVariables`, więc motyw marki ustawia `theme` na `base` i zmienne:

| Zmienna | Wartość w motywie marki | Znaczenie |
|---|---|---|
| `primaryColor` | `#1d1b4b` | wypełnienie węzłów |
| `primaryTextColor` | `#E8E6F0` | tekst w węzłach |
| `primaryBorderColor` | `#7C5CFF` | obrys węzłów |
| `lineColor` | `#7C5CFF` | linie i strzałki |
| `edgeLabelBackground` | `#0B0D14` | tło etykiet krawędzi |
| `tertiaryTextColor` | `#E8E6F0` | tekst pomocniczy |
| `fontFamily` | `Noto Sans` | krój tekstu |

Zmieniaj zmienne motywu, nie CSS (`-C`): CSS nie przenosi się do PNG i PDF tak przewidywalnie. Najczęściej
potrzebne zmienne: `primaryColor`, `primaryTextColor`, `primaryBorderColor`, `lineColor`, `edgeLabelBackground`,
`fontFamily` i `fontSize`. Tło dobierz opcją `-b`, zgodnie z kolorem krawędzi etykiet.

## 4. Konwersja SVG

| Program | Wynik | Uwaga |
|---|---|---|
| `resvg` z `--sans-serif-family "Noto Sans"` | poprawny PNG, spacje zachowane | zalecany do tych plików |
| `rsvg-convert` | gubi spacje między słowami etykiet | mermaid dzieli tekst na `<tspan>` z wiodącą spacją, więc wychodzi „Zamówienieklienta” |

Dla plików z `mmdc` używaj `resvg`, a `rsvg-convert` pomijaj.

## 5. PNG i PDF wprost z mmdc

Najpewniejsza ścieżka to generowanie PNG i PDF bezpośrednio z `mmdc`:

- PNG: `-o f.png -s 2` (skala 2 daje ostry obraz do dokumentu);
- PDF: `-o f.pdf -f`, gdzie `-f` dopasowuje stronę do wymiarów diagramu bez białych marginesów A4.

PDF z `mmdc` ma tekst wektorowy i osadzony krój (`pdffonts` pokazuje `Arimo`, gdy nie podano `fontFamily`), a
`pdftotext` zwraca etykiety, na przykład „Zamówienie klienta”. Opcja tła `-b` nie dotyczy PDF.

## 6. Kontrola wyniku

- `grep -c foreignObject plik.svg` równe 0 dla plików, które wyjdą poza stronę WWW.
- `pdftotext plik.pdf -` zwraca etykiety węzłów.
- `identify plik.png` pokazuje wymiary i potwierdza, że plik nie jest pusty.
- Przy wejściu Markdown komunikat `Found N mermaid charts` zgadza się z liczbą bloków w dokumencie.
- Obejrzenie wyniku w docelowej szerokości przed wstawieniem do materiału klienta.

## 7. Chromium w piaskownicy agenta

W piaskownicy agenta (`run_program`) Chromium uruchamiany przez Puppeteer nie startuje bez dodatkowej flagi:
proces kończy się kodem 2 i nie powstaje plik. Przyczyną jest piaskownica Chromium, której `bwrap` nie pozwala
zbudować; zmienna `ELECTRON_DISABLE_SANDBOX` nie wystarcza, bo dotyczy Electrona, a nie flag przekazywanych przez
Puppeteer. Rozwiązanie to plik konfiguracji z `{"args":["--no-sandbox"]}` i opcja `-p pcfg.json` w każdym wywołaniu
`mmdc`. Sprawdzono je na renderach SVG, PNG, PDF i na wejściu Markdown. W powłoce konta `danaco-official` (bez `bwrap`)
`mmdc` działa także bez tej opcji, ale z opcją działa wszędzie, więc stosuj ją zawsze.

## 8. Praca masowa i ikony

- Każde wywołanie `mmdc` startuje i zamyka Chromium (około 0,4 do 0,6 s narzutu). Wiele diagramów renderuj z jednego
  pliku Markdown (`-i dok.md -o wynik.md`), a nie w pętli osobnych wywołań.
- Opcja `-j` (`--jobs`, domyślnie połowa rdzeni) ogranicza równoległość przy wielu diagramach. Pętla powłoki z `&`
  uruchamia tyle instancji Chromium, ile plików, więc na współdzielonym serwerze przetwarzaj pojedynczo lub małymi
  grupami (opcjonalnie `nice -n 19`).
- Ikony Iconify (`--iconPacks`, `--iconPacksNamesAndUrls`) pobierają pakiety z internetu (unpkg.com) przy pierwszym
  użyciu; w piaskownicy bez dostępu do sieci się nie uda. Bez sieci zrezygnuj z ikon Iconify albo użyj `d2` z lokalnymi
  plikami SVG.
- Błąd składni daje kod wyjścia 1 i brak pliku wyjściowego (komunikat `UnknownDiagramError`); zawsze sprawdzaj kod
  wyjścia, bo właściwy komunikat bywa w środku długiego śladu Puppeteer.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mmdc` · danaco-id-0582 · plik `references/svg-outside-browser-and-brand-theme.md`
