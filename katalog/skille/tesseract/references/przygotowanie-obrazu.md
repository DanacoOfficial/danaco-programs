---
skill: tesseract
danaco-id: danaco-id-0457
program: tesseract
plik: references/przygotowanie-obrazu.md
temat: "Wpływ jakości obrazu na OCR (zmierzone CER i WER) i przygotowanie skanu przed tesseract"
---

# Przygotowanie obrazu przed OCR

Kiedy czytać ten plik: wynik OCR ma błędy, zgubione wiersze albo pomieszane kolumny, albo
przygotowujesz OCR wielu podobnych dokumentów i chcesz wybrać najlepszą obróbkę obrazu.

## Co decyduje o jakości (pomiar 02.10.2026)

Tekst umowy (493 znaki, 37 polskich liter) złożony do PDF i zrasteryzowany w różnych wariantach;
CER i WER liczone skryptem `scripts/cer.py`.

| Obraz | CER | WER | Uwagi |
|---|---|---|---|
| czysty, 100 / 150 / 200 / 300 dpi | 0,2 / 0,2 / 0,6 / 0,4% | 1,3–2,6% | czysty druk czyta się dobrze od 150 dpi |
| szum, rozmycie, obrót 1,5°, 150 dpi | 15,2% | 19,5% | zgubione całe wiersze, brak 8 polskich liter |
| to samo, 300 dpi | 0,6% | 2,6% | rozdzielczość ratuje słaby skan |
| zaszumiony 150 dpi po prostowaniu | 0,4% | 1,3% | prostowanie usunęło prawie cały błąd |
| progowanie na sztywno 60% | 100% | 100% | obraz wyczyszczony do bieli |
| czysty 300 dpi, `-l eng` | 8,5% | 31,2% | wszystkie polskie litery zgubione |
| dwie kolumny, `--psm 3/4/6` | 80–84% | 91–96% | wiersze obu kolumn sklejone |
| dwie kolumny, każda osobno | 0,6% | 2,6% | wycięcie kolumn przed OCR |

## Przygotowanie skanu

```bash
magick skan.jpg -colorspace Gray -deskew 40% -statistic Median 3x3 -resize 200% przygotowany.png
tesseract przygotowany.png wynik -l pol --dpi 300
# opcja-spoza-pomocy: --dpi — tesseract --help-extra
```

- `-deskew 40%` prostuje przekrzywienie — nawet 1–2° gubi wiersze.
- `-statistic Median 3x3` usuwa drobny szum bez rozmywania liter.
- `-resize 200%` tylko dla obrazów poniżej 300 dpi; `--dpi` podaj równe rozdzielczości po
  powiększeniu, inaczej Tesseract zgaduje i ostrzega `Invalid resolution`.
- Nie progój obrazu ręcznie (`-threshold`) — Tesseract binaryzuje sam lepiej.
- Strony PDF zamieniaj na obrazy `pdftoppm -r 300 -gray`.
- Dwie kolumny: `magick strona.png -crop 50%x100% +repage kolumna-%d.png`, OCR każdej osobno.
- Fragment (pole faktury): `magick faktura.png -crop 600x80+1200+340 +repage pole.png`, potem
  `tesseract pole.png - -l pol --psm 7`.

## Dobór obróbki dla serii dokumentów

1. Przepisz ręcznie 2–3 strony jako wzorzec.
2. Uruchom OCR dla kilku wariantów przygotowania obrazu i zmierz `scripts/cer.py`.
3. Wybierz wariant z najniższym CER i dopiero nim przetwórz całą serię.

Progi: CER poniżej 1% — dobry; 1–3% — wystarczający do wyszukiwania; powyżej 5% — popraw obraz
(rozdzielczość, prostowanie, kolumny) albo użyj innego silnika (`paddleocr`, `ocr-vlm`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tesseract` · danaco-id-0457 · plik `references/przygotowanie-obrazu.md`
