---
skill: scanimage
danaco-id: danaco-id-0451
program: scanimage
plik: references/rozdzielczosc-i-formaty.md
temat: "Dobór rozdzielczości, trybu koloru i formatu skanu do celu (OCR, archiwum, podgląd, grafika)"
---

# Rozdzielczość, tryb i format skanu

## Kiedy czytać ten plik

Gdy trzeba zdecydować, z jakimi ustawieniami skanować dokument do OCR, archiwum, wysyłki mailem
albo druku, i gdy plik skanu wyszedł za duży lub tekst odczytuje się źle.

## Dobór ustawień do celu

| Cel skanu | `--mode` | DPI | Format |
|---|---|---|---|
| dokument do archiwum i OCR | `Gray` | 300 | PNG → `img2pdf` → `ocrmypdf` |
| dokument z pieczątkami i podpisami w kolorze | `Color` | 300 | PNG albo JPEG z jakością co najmniej 90 |
| szybka kopia do maila | `Gray` | 150–200 | JPEG albo PDF |
| czysty tekst czarno-biały, najmniejszy plik | `Lineart` (albo `--depth 1`) | 300 | PNG, TIFF |
| drobny druk (umowy, ulotki) | `Gray` | 400–600 | PNG |
| zdjęcie, grafika do druku | `Color` | 600 | TIFF albo PNG |

Dlaczego 300 dpi do OCR: rozpoznawanie potrzebuje około 20–30 pikseli na wysokość wersalika.
Polski akapit 9 pt odczytany `tesseract -l pol` dał błąd znakowy 7,8% przy 100 dpi, 0,7% przy
200 dpi i 0% przy 300 dpi (render bez szumu; prawdziwy skan ma szum i krzywiznę, więc 300 dpi to
bezpieczne minimum, 150 dpi tylko do podglądu).

## Rozmiar pliku

Liczba pikseli rośnie z kwadratem DPI: piksele = mm / 25,4 × DPI. Pełne A4 przy 300 dpi to
2480 × 3508 px, czyli ok. 26 MB surowego koloru na stronę. Pomiary na skanerze wirtualnym `test`
(obszar 200 × 200 mm, siatka):

| Ustawienie | Wymiar | Plik |
|---|---|---|
| Gray 150 dpi PNG | 1181 × 1181 | 4,2 KB |
| Gray 300 dpi PNG | 2362 × 2362 | 10,9 KB |
| Gray 600 dpi PNG | 4724 × 4724 | 33,4 KB |
| Color 300 dpi TIFF bez kompresji | 2362 × 2362 | 16,7 MB |
| Color 300 dpi PNG | 2362 × 2362 | 0,49 MB |

Wniosek: wielostronicowy wsad zapisuj do PNG albo JPEG, nie do surowego TIFF.

## Tryb i format — zasady

- `Gray` zamiast `Color` dla dokumentów: trzy razy mniej danych, OCR i tak pracuje na szarości.
- `Lineart` tylko dla czystego, kontrastowego tekstu — pieczątki, podpisy długopisem i jasny druk
  znikają. Obejrzyj jedną stronę przed wsadem.
- JPEG tylko do zdjęć i podglądu: artefakty wokół liter pogarszają OCR.
- `--format=pdf` daje jedną stronę bez warstwy tekstu. Wielostronicowy PDF składaj z PNG przez
  `img2pdf` (bez rekompresji, z rozmiarem fizycznym z DPI zapisanego w PNG), warstwę tekstu dokłada
  `ocrmypdf -l pol`.
- PNG ze `scanimage` zapisuje gęstość (`118.11 px/cm` = 300 dpi); bez niej strona w PDF ma zły
  rozmiar fizyczny — wtedy `img2pdf --imgsize 300dpi`.

## Podajnik i dwustronność

Źródła (`Flatbed`, `ADF`, `ADF Duplex`, na skanerze `test`: `Automatic Document Feeder`) odczytaj
z `scanimage -d URZĄDZENIE -A`. Wsad z podajnika kończy komunikat `Document feeder out of documents`
— to normalny koniec. Porównaj liczbę plików z liczbą kartek. Przy dupleksie w urządzeniach bez
sprzętowego dupleksu skanuje się przody (`--batch-double`), a potem tyły od końca
(`--batch-start` i `--batch-increment=-2`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scanimage` · danaco-id-0451 · plik `references/rozdzielczosc-i-formaty.md`
