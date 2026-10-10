---
skill: zint
danaco-id: danaco-id-0626
program: zint
plik: references/druk-i-symbologie.md
temat: "Dobór symbologii, wymiar modułu i strefy ciszy w druku, kontrast i kolor, ECI, opcje rzadziej używane"
---

# zint — symbologie i druk

Kiedy czytać ten plik: gdy projektujesz kod na opakowanie, etykietę albo dokument i trzeba
dobrać typ kodu, wymiar fizyczny, kolor i strefy ciszy, albo gdy kod nie skanuje się w druku.
Pomiary z serwera z 1 i 10 października 2026 (zint 2.15.0, zbarimg 0.23, zxing-cpp).

## 1. Dobór symbologii

| Zastosowanie | Typ (`-b`) | Dane |
|---|---|---|
| produkt w sklepie detalicznym | `EANX` (EAN-13; 7 cyfr = EAN-8) | 12 cyfr (kontrolną liczy zint) |
| produkt w USA i Kanadzie | `UPCA`, `UPCE` | 11 / 7 cyfr |
| karton zbiorczy | `ITF14` | 13 cyfr GTIN-14 bez kontrolnej |
| paleta, partia, data ważności, numer seryjny | `GS1_128` z `--gs1parens` | `(01)GTIN(17)RRMMDD(10)PARTIA(21)SERIA` |
| farmacja, żywność, mała powierzchnia z danymi GS1 | `DATAMATRIX --gs1` | jak wyżej |
| numer wewnętrzny, etykieta magazynowa | `CODE128` | pełne ASCII |
| starsze systemy, wojsko, motoryzacja | `CODE39` | wielkie litery, cyfry, `-. $/+%` |
| bardzo mała część, numer seryjny | `DATAMATRIX` (`--square`) | do ok. 2000 znaków |
| list przewozowy, dokument | `PDF417` | do ok. 1800 znaków, korekcja Reed-Solomon |
| bilet, karta pokładowa | `AZTEC` | bez strefy ciszy |
| książka | `ISBNX` | ISBN-13 |

Pełna tabela: `zint -t`. Numery typów zmieniały się w historii programu — w skryptach podawaj nazwy.

## 2. Wymiar modułu i strefy ciszy

- EAN-13 nominalnie: moduł X = 0,33 mm (100%), dozwolone 80–200% (0,264–0,66 mm). Obcinanie
  wysokości poniżej nominału obniża klasę jakości.
- Moduł = całkowita liczba punktów drukarki. `--scalexdimdp=0.33mm,300dpi` daje 4 px na moduł
  (0,339 mm), PNG 452×232 z zapisanym 300 dpi (w pliku 118,11 px/cm); przy 600 dpi 8 px na moduł.
- Do druku wektorowego (SVG, EPS) skaluj tak, by moduł był wielokrotnością punktu naświetlarki —
  przy 2400 dpi to 0,0106 mm, więc praktycznie dowolnie.
- Strefy ciszy: EAN-13 11 modułów z lewej i 7 z prawej, Code 128 10 modułów, QR 4 moduły,
  DataMatrix 1 moduł. `--quietzones` dodaje zgodne z normą; `--noquietzones` tylko wtedy, gdy
  margines zapewnia układ strony.

## 3. Kolor i kontrast

| Wariant (QR `https://danaco.pl`, `--scale 5`) | zbarimg | zxing-cpp |
|---|---|---|
| `#0B0D14` na białym | odczyt | odczyt |
| `#7C5CFF` na białym | odczyt | odczyt |
| `#7C5CFF` na `#0B0D14` (odwrócony) | brak (kod 4) | odczyt |
| Code 128 czerwony `#E3000F` na białym | odczyt | odczyt |

Odczyt z czystego PNG to warunek konieczny, nie wystarczający. Skaner laserowy (czerwone światło)
nie widzi czerwonych kresek; kamera w słabym świetle gubi jasne kolory. Trzymaj kreski ciemne na
jasnym tle, kontrast blisko czerni na bieli. Pełną klasę jakości (ISO/IEC 15416 i 15415, ocena A–F)
mierzy weryfikator sprzętowy na wydruku — przy etykietach GS1 dla sieci handlowych zamów ją w drukarni.

## 4. Polskie znaki i ECI

`zint -b QRCODE -d 'Zażółć'` wybiera ECI 4 (ISO-8859-2) i ostrzega `Warning 222: Encoded data
includes ECI 4`; telefon odczyta poprawnie. `--eci=26` wymusza UTF-8 bez ostrzeżenia — wybierz je,
gdy czytnik jest nieznany. `--werror` zamienia ostrzeżenia w błędy, przydatne w potoku, który ma
zatrzymać się przy nieoczekiwanym ECI.

## 5. Opcje rzadziej używane

| Opcja | Zastosowanie |
|---|---|
| `--rotate 90` | kod pionowy na boku opakowania |
| `--bind`, `--box` | ramka ITF-14 (wymagana przy druku na tekturze falistej) |
| `--dotty --dotsize 0.8` | kropki zamiast kwadratów (grawer, drukarka igłowa) — sprawdź odczyt |
| `--secure N` | poziom korekcji w QR, PDF417, Aztec |
| `--vers N` | rozmiar symbolu (QR, DataMatrix) |
| `--structapp=I,C` | dane podzielone na kilka symboli |
| `--dump` | zrzut modułów jako tekst — porównanie dwóch przebiegów |
| `--embedfont` | osadzony krój w SVG z tekstem pod kodem |
| `--seg1=ECI,DANE` | segment z innym kodowaniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zint` · danaco-id-0626 · plik `references/druk-i-symbologie.md`
