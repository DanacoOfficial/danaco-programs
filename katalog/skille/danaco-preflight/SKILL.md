---
name: danaco-preflight
description: "Preflight PDF/X przed oddaniem pliku do drukarni: sprawdza znacznik PDF/X, OutputIntent z profilem ICC, ramki TrimBox/BleedBox i spad, osadzenie fontów, obrazy RGB w pliku CMYK, kolory dodatkowe, rozdzielczość obrazów i pokrycie farbą (TAC). Sięgaj przy „sprawdź plik do druku”, „czy PDF jest gotowy do drukarni”, „preflight”, „czy jest spad”, „czy fonty są osadzone”, „czy nie ma RGB w CMYK”, „jakie pokrycie farbą”. Uzupełnia veraPDF (ono sprawdza tylko PDF/A i PDF/UA, nie PDF/X)."
license: "własne narzędzie Danaco; biblioteki — pikepdf (MPL-2.0), Ghostscript (AGPL-3.0), poppler (GPL)"
---

# danaco-preflight — kontrola PDF/X do druku

## 1. Do czego i kiedy
`danaco-preflight` sprawdza, czy plik PDF nadaje się do druku offsetowego i cyfrowego. veraPDF
waliduje PDF/A i PDF/UA, ale nie PDF/X — to narzędzie zamyka tę lukę. Silniki: pikepdf (struktura),
Ghostscript (pokrycie farbą, raster CMYK), poppler `pdfimages` (rozdzielczość).

Sprawdzane kryteria:
- znacznik PDF/X (GTS_PDFXVersion) w docinfo lub XMP,
- OutputIntent z osadzonym profilem ICC (warunek druku) — wymagany przez PDF/X,
- TrimBox/ArtBox na każdej stronie i spad (BleedBox poza TrimBox), domyślnie ≥ 3 mm,
- osadzenie wszystkich fontów,
- obrazy w RGB w pliku przeznaczonym do CMYK oraz kolory dodatkowe (spot),
- rozdzielczość obrazów (domyślnie próg 300 ppi),
- łączne pokrycie farbą TAC (domyślnie próg 300 %).

## 2. Wywołanie
```sh
danaco-preflight plik.pdf                      # raport czytelny, kod wyjścia 0/1
danaco-preflight *.pdf --json                  # wynik maszynowy (JSON)
danaco-preflight plik.pdf --spad-min 3 --dpi-min 300 --tac-max 300
danaco-preflight plik.pdf --tac-dokladny       # szczytowy TAC przez raster CMYK (wolniej, dokładnie)
```
Kod wyjścia: 0 — brak błędów; 1 — błędy (brak OutputIntent/TrimBox, font nieosadzony); 2 — błąd uruchomienia.
Błędy blokują druk; ostrzeżenia (spad, DPI, RGB, TAC) wymagają decyzji.

## 3. Pułapki
- Domyślny TAC liczony jest przez `inkcov` jako średnie pokrycie na stronę (szybkie, ale nie
  szczytowe); gdy wynik jest blisko progu, potwierdź opcją `--tac-dokladny` (raster CMYK).
- Wykrycie RGB obejmuje obrazy; grafiki wektorowej w RGB narzędzie nie wychwyci w całości —
  do pełnej pewności konwertuj plik do PDF/X w Scribusie/Ghostscript i sprawdź ponownie.
- Narzędzie sprawdza, nie naprawia: konwersję do CMYK/PDF-X wykonują Ghostscript, Scribus,
  LittleCMS; `danaco-preflight` potwierdza wynik.
- `--tac-dokladny` renderuje każdą stronę do rastra — dla wielostronicowych plików trwa dłużej.

## 4. Powiązane
`verapdf` (PDF/A, PDF/UA), `gs` (Ghostscript — konwersja PDF/X, inkcov), `pdfcpu`, `mutool`,
`pdfimages`, Scribus, LittleCMS, ArgyllCMS. Skrypt: `dokumenty/danaco-preflight/danaco-preflight.py`.
