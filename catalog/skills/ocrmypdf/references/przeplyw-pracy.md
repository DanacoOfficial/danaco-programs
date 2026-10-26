---
skill: ocrmypdf
danaco-id: danaco-id-0423
program: ocrmypdf
plik: references/przeplyw-pracy.md
temat: "Potok dla setek słabych skanów: przebieg szybki, ocena stron, ponowny OCR"
---

# Przepływ pracy: setki stron słabych skanów

Kiedy czytać ten plik: na początku zlecenia z wieloma stronami skanów.

Cel: cały plik przeszukiwalny w minutach, a najtrudniejsze strony czytane mocniejszym silnikiem. Nie czytaj całości
najmocniejszym silnikiem (godziny) i nie ufaj najszybszemu bez kontroli (puste strony).

## Kolejność

1. **Zmierz partię.** `pdfinfo` (liczba stron, rozmiar), `pdftotext plik.pdf - | wc -w` (czy w ogóle skan), `pdfimages -list`
   (dpi obrazów; poniżej 150 dpi odczyt się psuje, obraz bez dpi wymaga `--image-dpi`).
2. **Ustal budżet.** `strony × czas na stronę ≤ 8 h`. Czasy z pomiaru: `references/pomiar-silnikow.md`.
3. **Przebieg 1, całość, szybko.** `ocrmypdf -l pol --skip-text --jobs 4 --sidecar p1.txt we.pdf p1.pdf`. Bez `--deskew`
   i `--clean`: nie pomagają przy lekkim przekrzywieniu, a wydłużają pracę do sześciu razy.
4. **Ocena stron.** `ocena-stron.py p1.txt --stron N`: strona jest podejrzana, gdy ma mniej niż 200 znaków, 30 % i więcej
   słów nieznanych `hunspell` albo 5 % znaków spoza liter, cyfr i interpunkcji. Kod 0 z `ocrmypdf` niczego nie dowodzi.
5. **Przebieg 2, tylko strony podejrzane.** Wtyczka `silnik-paddleocr.py` wymienia warstwę tekstu (`--redo-ocr`) i zostawia PDF/A.
6. **Przebieg 3, wycinki krytyczne.** Strona nadal słaba po `paddleocr`, pismo odręczne, jedna kwota: wycinek (`magick … -crop`)
   do `ocr-vlm`, zawsze z drugim odczytem tej samej linii.
7. **Kontrola wyniku** (progi w `references/kryteria-jakosci.md`) i dopiero oddanie.

Całość pierwszych sześciu kroków robi `scripts/potok-ocr.sh WE.pdf wyniki/` (parametry: `OCR_WATKI`, `PADDLE_WATKI`,
`--prog`, `--najgorsze N`). W katalogu wyniku: `wynik.pdf`, `wynik.txt`, `ocena.tsv`, logi obu przebiegów.

## Przykład rozpracowany (partia próbna, 3 strony różnej jakości)

```
python-dokumenty-2 scripts/generuj-skany-proby.py assets/tekst-wzorcowy.txt skany
OCR_WATKI=4 PADDLE_WATKI=8 ciezka-proba.sh bash scripts/potok-ocr.sh skany/skan.pdf potok
```

Przebieg 1 (Tesseract) zwrócił tekst stron 1 i 2 i zero znaków na stronie 3, kod 0. `ocena.tsv` oznaczył stronę 3
(`znaki=0`), przebieg 2 przeczytał ją `paddleocr`, strony 1–2 zostały bez zmian. CER po potoku (10.10.2026):
strona 1 0,98 %, strona 2 8,99 %, strona 3 10,51 % (przed przebiegiem 2: 100 %); średnia z 36,7 % spadła do 6,8 %.
Przebieg 2 dotknął jednej strony z trzech. Przy 500 stronach z 5 % słabych to 25 stron zamiast 500.

Czego potok nie złapał: strona 2 ma CER 9 % przy 0 % słów nieznanych. Błędy w cyfrach i kwotach („0” za „o", sklejone `zł`)
tworzą słowa lub cyfry, których `hunspell` nie ocenia. Ocena stron wyłapuje strony puste i bełkot; strony z umiarkowanym
błędem w liczbach wykryje tylko wzorzec na kilku stronach, drugi odczyt pól krytycznych albo `--najgorsze N`
razem z podniesieniem progu przebiegu 2 na strony o CER powyżej 5 % z próbki ze wzorcem.

Warstwa tekstu w PDF po skanie obróconym o kilka stopni nie zachowuje kolejności linii (`pdftotext` pomiesza wiersze);
tekst do dalszej obróbki bierz z `wynik.txt` (sidecar i teksty silnika), a nie z `pdftotext wynik.pdf`.

## Decyzje na rozwidleniach

| Sytuacja | Decyzja |
|---|---|
| ponad 20 % stron podejrzanych po przebiegu 1 | skan wymaga obróbki wstępnej: `unpaper`, sprawdzenie dpi; dopiero potem OCR |
| `--prog` 30 oznacza za dużo albo za mało stron | `--najgorsze N` dodaje N stron o najwyższym udziale słów nieznanych; progi stroić na 3–5 stronach z wzorcem |
| tekst z wieloma nazwami własnymi i skrótami (dużo „nieznanych" słów na dobrych stronach) | podnieś `--prog` do 40–50 i opieraj się na `--najgorsze` |
| strona obrócona („confidence too low to rotate") | obrót ręczny przed OCR (`pdfcpu rotate`) |
| dokument ma być w PDF/A | wynik `ocrmypdf` jest PDF/A-2b; po edycji w `pdfcpu` `ocrmypdf --skip-text` i `verapdf` |
| pliki w kilku językach | Tesseract ma tylko `pol` i `eng`; reszta: `paddleocr` albo `ocr-vlm` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocrmypdf` · danaco-id-0423 · plik `references/przeplyw-pracy.md`
