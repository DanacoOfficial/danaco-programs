---
name: danaco-preflight
description: "danaco-preflight (narzędzie Danaco: pikepdf, Ghostscript, poppler) sprawdza PDF przed oddaniem do drukarni: znacznik PDF/X, OutputIntent z osadzonym profilem ICC, TrimBox i BleedBox ze spadem, osadzenie fontów, obrazy RGB i kolory dodatkowe, rozdzielczość obrazów, pokrycie farbą TAC (średnie inkcov albo szczytowe z rastra CMYK); raport tekstowy albo JSON, kod 1 przy błędach. Używaj zawsze, gdy pada: sprawdź plik do druku, preflight, czy PDF jest gotowy do drukarni, czy jest spad, czy fonty są osadzone, czy nie ma RGB, jakie pokrycie farbą. PDF/A i PDF/UA sprawdza verapdf, konwersję do CMYK i PDF/X robi gs."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0389
  program: danaco-preflight
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "skrypt Danaco (dokumenty/danaco-preflight, 10.10.2026)"
---

# danaco-preflight

Drukarnia odrzuca plik bez spadu, z fontem nieosadzonym, ze zdjęciami RGB albo z pokryciem farbą
ponad normę papieru. veraPDF nie sprawdza PDF/X, więc tę kontrolę robi `danaco-preflight` —
sprawdza, ale niczego nie naprawia.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `danaco-preflight` → `python-druk …/dokumenty/danaco-preflight/danaco-preflight.py` |
| silniki | pikepdf (struktura), `gs` (`inkcov`, raster `tiff32nc`), `pdfimages` (rozdzielczość) |
| kody wyjścia | 0 brak błędów (ostrzeżenia możliwe), 1 błędy, 2 błąd uruchomienia |
| czas | strona A4: ok. 0,3 s; `--tac-dokladny` renderuje każdą stronę (dłużej przy wielu stronach) |

Kiedy co innego: PDF/A i PDF/UA — `verapdf`; konwersja do CMYK i PDF/X-4 — `gs` z `PDFX_def.ps`;
zmiana ramek, łączenie, impozycja — `qpdf`, `pdfcpu`, `pdfimpose`; skład z TrimBox i spadem od
razu — `typst`, `weasyprint` (`@page { bleed: 3mm }`), `scribus`.

## Co sprawdza i jak ocenia

| Kryterium | Błąd (kod 1) | Ostrzeżenie |
|---|---|---|
| OutputIntent | brak albo bez osadzonego profilu ICC | — |
| TrimBox lub ArtBox | brak na stronie | — |
| fonty | nieosadzony font | — |
| znacznik PDF/X (`GTS_PDFXVersion`) | — | brak |
| spad (BleedBox poza TrimBox) | — | brak BleedBox albo spad poniżej `--spad-min` (3 mm) |
| obrazy | — | RGB w pliku do CMYK, kolory dodatkowe, poniżej `--dpi-min` (300 ppi) |
| TAC | — | powyżej `--tac-max` (300%) |

Progi dobierz do drukarni: offset na papierze powlekanym zwykle TAC 300–330%, niepowlekanym 260–280%,
gazetowym 240%; plakat — spad 5 mm.

## Przepisy

Pliki próbne buduje `scripts/pdf-probny.py` (interpreter `python-druk`).

### Plik „z ekranu”: bez ramek, bez OutputIntent, RGB 150 ppi, font nieosadzony

```bash przepis
python-druk "$SKILL_DIR/scripts/pdf-probny.py" ulotka.pdf --rgb --ppi 150 --tekst
danaco-preflight ulotka.pdf && k=0 || k=$?; echo "kod=$k"
# oczekiwane: BŁĄD: Brak OutputIntent
# oczekiwane: BŁĄD: Brak TrimBox/ArtBox na stronach: 1
# oczekiwane: Obrazy w RGB: 1
# oczekiwane: Obrazy poniżej 300.0 ppi (1): s.1 150×150ppi
# oczekiwane: BŁĄD: Fonty nieosadzone (1): /Helvetica (Type1)
# oczekiwane: kod=1
```

Fonty są szukane wśród obiektów pośrednich pliku (tak zapisują je programy składu); font wpisany
bezpośrednio w słownik zasobów strony umknie kontroli — w razie wątpliwości `pdffonts plik.pdf`
(kolumna `emb`).

### Plik do druku: PDF/X, profil ICC, spad 3 mm, obraz CMYK 300 ppi

```bash przepis
python-druk "$SKILL_DIR/scripts/pdf-probny.py" druk.pdf --spad 3 --cmyk \
  --intent /usr/share/color/icc/ISOcoated_v2_300_bas.ICC --pdfx
danaco-preflight druk.pdf && echo "kod=0"
# oczekiwane: Znacznik PDF/X: PDF/X-3:2003
# oczekiwane: OutputIntent: Custom, profil ICC osadzony.
# oczekiwane: WYNIK: OK
# oczekiwane: kod=0
```

### TAC średni kontra szczytowy

```bash przepis
python-druk "$SKILL_DIR/scripts/pdf-probny.py" tac.pdf --spad 3 --cmyk --farba 90 \
  --intent /usr/share/color/icc/ISOcoated_v2_300_bas.ICC --pdfx
danaco-preflight tac.pdf | grep TAC
danaco-preflight tac.pdf --tac-dokladny 2>&1 | grep TAC
# oczekiwane: TAC (średni, inkcov) ≤ 300.0%
# oczekiwane: TAC (szczyt) powyżej 300.0%: s.1=360.8%
```

Obraz 50 × 50 mm z 90% każdej farby (360%) zajmuje mały wycinek strony, więc średnie pokrycie
wychodzi ok. 15% i nie budzi alarmu. Ciemne zdjęcie albo tło przekroczy limit tylko lokalnie —
przy pracach z dużą ilością farby zawsze `--tac-dokladny`.

### Wynik JSON w kontroli wsadowej

```bash przepis
python-druk "$SKILL_DIR/scripts/pdf-probny.py" a.pdf --spad 2 --cmyk \
  --intent /usr/share/color/icc/ISOcoated_v2_300_bas.ICC --pdfx
python-druk "$SKILL_DIR/scripts/pdf-probny.py" b.pdf --rgb
danaco-preflight a.pdf b.pdf --json > raport.json || true
python3 -c "import json; [print(p['plik'], p['wynik'], len(p['bledy']), len(p['ostrzezenia'])) for p in json.load(open('raport.json'))]"
# oczekiwane: a.pdf ostrzezenia 0 1
# oczekiwane: b.pdf blad 2
```

`wynik` przyjmuje `ok`, `ostrzezenia` albo `blad`; listy `bledy` i `ostrzezenia` zawierają te same
zdania co raport tekstowy, a `strony[].spady_pt` i `rozdzielczosc` — liczby do własnych progów.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| plik „OK”, a drukarnia zgłasza RGB | grafika wektorowa w RGB nie jest w pełni wykrywana | konwersja `gs -sColorConversionStrategy=CMYK` do PDF/X-4 i ponowny preflight |
| TAC średni niski, drukarnia odrzuca | `inkcov` uśrednia pokrycie strony | `--tac-dokladny` |
| znacznik PDF/X jest, a OutputIntent brak | eksport „z etykietą” (np. `weasyprint --pdf-variant pdf/x-1a`) | konwersja przez `gs -dPDFX=4` |
| spad 0 mm mimo tła do krawędzi | brak BleedBox, MediaBox = TrimBox | skład ze spadem (`bleed` w CSS, ustawienia eksportu) |
| spad 2,99 mm przy ustawionych 3 mm | zaokrąglenie punktów w programie składu | od 10.10.2026 porównanie z dokładnością 0,01 mm; starsze raporty traktuj ostrożnie |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/pdf-probny.py` | do prób i testów progów: buduje PDF A4 z wybranym spadem, obrazem RGB/CMYK, ppi, pokryciem, OutputIntent, znacznikiem PDF/X i fontem nieosadzonym |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-preflight` · danaco-id-0389 · plik `SKILL.md`
