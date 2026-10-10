---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/przyklad-zestaw-logo.md
temat: "Przykład 1: z jednego SVG komplet plików logo dla klienta"
---

# Przykład 1: z jednego SVG komplet plików logo dla klienta

## Kiedy czytać ten plik

Czytaj ten plik, gdy chcesz zobaczyć pełny przebieg tworzenia kompletu plików logo z jednego SVG, z liczbami kontroli do porównania.


**Zadanie.** Klient „Pracownia Brzoza” ma logo w SVG z tekstem kroju Figtree (`logo-wzor.svg`,
1005 B: sygnet z gradientem + logotyp + deskryptor). Potrzebuje: SVG w krzywych, SVG na stronę,
PDF, PNG do strony (logo 240 px CSS), favicony.

**Decyzje.**
- Tekst → krzywe, bo klient i jego drukarnia nie mają Figtree.
- Strona przycięta do rysunku (`--export-area-drawing`) – wzorzec ma 480×160 z pustym polem; PNG
  bez przycięcia miałyby różne marginesy.
- Favicon z samego sygnetu (`id=sygnet`), nie z całego logo – poziome logo w 16 px jest nieczytelne.
- PNG 1x/2x/3x od szerokości CSS 240 px – ekrany 2x/3x.

**Polecenia.**
```bash
cd /danaco-nexus/danaco-programs/katalog/skille/inkscape
inkscape $SKILL_DIR/assets/logo-wzor.svg --query-all 2>/dev/null      # id: sygnet, logotyp, text4, text5…
bash $SKILL_DIR/scripts/zestaw-logo.sh $SKILL_DIR/assets/logo-wzor.svg $TMPDIR/brzoza sygnet 240
```

**Wynik (01.10.2026, 1,35 s łącznie, kod 0):**
```
OK    krój „Figtree” dostępny
OK    logo-krzywe.svg: 0 elementów <text>
OK    logo-web.svg: viewBox zachowany
OK    rozmiar SVG: krzywe 8641 B → web 6019 B (30% mniej)
OK    logo.pdf: 0 osadzonych fontów (wszystko w krzywych)
OK    logo-1x.png: 240x62 srgba 4.0
OK    logo-2x.png: 480x123 srgba 4.0
OK    logo-3x.png: 720x185 srgba 4.0
OK    favicon.ico: 3 rozmiary (16/32/48)
OK    favicon-16.png: wypełnienie 26% pikseli (próg czytelności: ≥ 15%)
OK    tekst → krzywe (resvg): RMSE 0.15% (próg < 1%)
OK    krzywe → svgo (resvg): RMSE 0.12% (próg < 1%)
```
Pliki: favicon-16 1026 B, -32 1354 B, -180 9197 B, -512 51 264 B, favicon.ico 15 342 B,
logo-1x/2x/3x 7013/15 504/24 100 B, logo.pdf 6724 B. Podgląd: `zestaw-logo-podglad.png`
(logo 3x, favicon 180, favicon 32 powiększony 4×).

**Ocena jakości.** Tekst po zamianie na krzywe różni się od wzorca o 0,15% RMSE (antyaliasing),
svgo nie zmienił wyglądu (0,12%), favicon 16 ma 26% pełnych pikseli – sygnet czytelny. Rozmiar
SVG na WWW 6 kB – dobrze (< 10 kB dla logo). Do poprawy po stronie projektu: favicon-180 jest
przezroczysty – na iOS apple-touch-icon dostanie czarne tło; dla tego zastosowania dodaj tło:
`magick favicon-180.png -background "#F4F1EA" -alpha remove apple-touch-icon.png`.

**Test negatywny (ten sam skrypt, krój „Gotham” zamiast Figtree, id „nieistnieje”)** – 3 błędy:
`krój „Gotham” brak – fontconfig podstawi „Noto Sans”`, brak renderu sygnetu, `tekst → krzywe
RMSE 12.00%`. Bez skryptu Inkscape oddałby pliki z Noto Sans bez żadnego komunikatu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/przyklad-zestaw-logo.md`