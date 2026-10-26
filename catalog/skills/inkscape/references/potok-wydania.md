---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/potok-wydania.md
temat: "Potok wydania znaku bez okna: query-all, akcje, tekst na krzywe, svgo, PNG, PDF, EPS, druk"
---

# Potok wydania znaku bez okna

## Kiedy czytać ten plik

Gdy znak jest wybrany i trzeba z jednego SVG zrobić komplet plików. Skrypty gotowe: `zestaw-logo.sh` (komplet z kontrolą), `warianty-logo.py`, `druk-cmyk.sh`, `kontrola-svg.sh`. Tu jest kolejność i miejsca, w których agent się myli.

## Kolejność

1. **Geometria** `inkscape plik.svg --query-all 2>/dev/null` zwraca `id,x,y,szer,wys`. Porównaj z założeniami konstrukcji. Zły id przy eksporcie nie daje błędu, więc id bierz stąd.
2. **Elementy po id** `inkscape plik.svg --actions="select-by-id:circle1;export-id-only;export-filename:p.svg;export-plain-svg;export-do"` (kolejność: ustawienia eksportu przed `export-do`). Sprawdzone: powstaje SVG samego punktu.
3. **Tekst na krzywe** `-T -l --export-area-drawing`, tylko gdy `fc-match "Krój"` zwraca ten krój. Kontrola: `grep -c '<text' wyj.svg` równe 0.
4. **Czyszczenie** `svgo -q --multipass --config konfiguracja.mjs wyj.svg -o wyj-www.svg`. Dla znaku z warstwami użyj konfiguracji bez skracania `id` (paczka `svgo`, `assets/svgo-logo.config.mjs`); bez `-o` svgo nadpisuje plik. Zmierzone na szkielecie znaku: 610 → 280 B, przy identycznym obrazie.
5. **PNG** `-w N` (1x, 2x, 3x szerokości CSS); sRGB 8 bit. Sprawdź `identify`: wymiary dokładne.
6. **PDF i EPS** `--export-type=pdf` / `eps` z `-T`; sprawdzone: pliki powstają (PDF 1,2 kB, EPS z nagłówkiem `%!PS-Adobe-3.0 EPSF`). Krzywe w PDF: `pdffonts` pokazuje 0 fontów.
7. **Druk w CMYK** to osobny krok i osobne narzędzia, nie samo `export-type=pdf` (RGB). Wizytówka i spad: `scripts/druk-cmyk.sh`, `druk.md`. Kontrola gotowego PDF: `danaco-preflight` (PDF/X, OutputIntent, spad, fonty, RGB w CMYK, TAC). Kolory marki przed drukiem: `transicc` (ΔE, CMYK, TAC dla palety). Rastry i zdjęcia: `tificc`, `jpgicc`. Profil łańcuchowy: `linkicc`. Przed użyciem każdego z nich przeczytaj jego `opis`.
8. **Audyt** `bash scripts/kontrola-svg.sh plik.svg` (viewBox, `<text>`, rastry, odwołania http, skrypty).

## Pułapki potoku

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie wisi | brak `-o`, `--export-*` lub `--actions`: Inkscape otwiera okno | zawsze eksport; `timeout 60` |
| plik wyjściowy nie powstał, kod 0 | zły id albo `export-id-only` bez zaznaczenia | `--query-all`, `test -s` |
| napis w PDF innym krojem | brak kroju, fontconfig podstawił inny | `fc-match`, najpierw zdobądź krój |
| gradient w PDF CMYK jest rastrem | Ghostscript rasteryzuje gradienty | dla druku rozważ płaski kolor; gradient tylko świadomie |
| PNG ma 96 DPI | domyślne | do druku `--export-dpi=300` lub `-w` |
| `svgo` zmienił id | `cleanupIds` | konfiguracja z `cleanupIds: false` |

## Nazewnictwo dostawy

Małe litery, myślniki, bez spacji i polskich znaków; rola w nazwie: `sygnet-kolor.svg`, `sygnet-mono-czarny.svg`, `sygnet-mono-bialy.svg`, `sygnet-16.svg`, `logo-poziome-krzywe.svg`, `sygnet-druk-cmyk.pdf`. Źródło z edytowalnym tekstem dołączone osobno (`zrodlo/`). Bez sufiksów `_final`, `_v2`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/potok-wydania.md`
