---
skill: ocrmypdf
danaco-id: danaco-id-0423
program: ocrmypdf
plik: references/pomiar-silnikow.md
temat: "Pomiar CER i czasu Tesseract, paddleocr i ocr-vlm na zdegradowanych skanach"
---

# Pomiar silników OCR na zdegradowanych skanach

Kiedy czytać ten plik: przy wyborze silnika OCR, planowaniu czasu partii i powtarzaniu pomiaru na własnych stronach.

Pytanie: który silnik czyta słabe polskie skany najlepiej i ile to kosztuje czasu? Odpowiedź musi być liczbą na
stronach podobnych do twoich, a nie opinią o programie.

## Metoda (powtarzalna, kilka minut)

1. `python-dokumenty-2 "$SKILL_DIR/scripts/generuj-skany-proby.py" "$SKILL_DIR/assets/tekst-wzorcowy.txt" skany`
   składa 3 strony A4 (200 dpi) z polskiego tekstu wzorcowego (umowa, protokół, pismo urzędowe: kwoty, NIP, numer konta,
   ą ę ł ś ż ź ć ń) i degraduje je: rozmycie, szum, obrót, spadek kontrastu, JPEG.
2. `scripts/pomiar-silnikow.sh skany pomiar [silnik ...]` uruchamia Tesseract (`ocrmypdf -l pol`), `paddleocr` i `ocr-vlm`
   i liczy CER (`scripts/cer.py`: odległość Levenshteina przez liczbę znaków wzorca, po normalizacji białych znaków).
3. Modele AI uruchamiaj przez `ciezka-proba.sh` (8 wątków), bo `paddleocr` i `ocr-vlm` ładują modele przy każdym wywołaniu.

| Strona | Degradacja (rozmycie / szum / obrót / kontrast / JPEG) |
|---|---|
| 1 | 0,8 px / 10 / 0,8° / 95 % / q70: lekko słaby skan |
| 2 | 1,5 px / 24 / −2,5° / 75 % / q50: typowy zły skan |
| 3 | 2,2 px / 38 / 4° / 60 % / q35: ledwo czytelny (zrzut obejrzany: tekst blady, szum widoczny gołym okiem) |

## Wynik (10.10.2026, 3 strony, serwer obciążony: load average około 85 na 32 rdzeniach, 8 wątków na silnik)

| Silnik | CER str. 1 | CER str. 2 | CER str. 3 | CER średni | Czas na stronę |
|---|---|---|---|---|---|
| Tesseract (`ocrmypdf -l pol`) | 0,98 % | 9,26 % | 100 % (pusta strona, kod 0) | 36,75 % | 3,6 s (przy dużym obciążeniu do 8 s) |
| `paddleocr` (PP-OCRv6, `ocr`) | 0,37 % | 0,40 % | 9,52 % | 3,43 % | 23 s (69 s na 3 strony z jednym ładowaniem modeli) |
| `ocr-vlm` (model szybki) | 0,12 % | 0,00 % | 0,66 % | 0,26 % | 141 s (122, 215 i 87 s; model ładuje się przy każdej stronie) |

Wnioski, które wolno z tego wyciągnąć:

- Tesseract jest 6–40 razy szybszy, ale na stronie 3 nie rozpoznał nic i nie zgłosił błędu. Nadaje się na szybki przebieg
  całości, nie na ostateczny odczyt słabej strony.
- `paddleocr` daje błąd poniżej 0,5 % tam, gdzie Tesseract ma 1–9 %, i czyta stronę, której Tesseract nie widzi.
- `ocr-vlm` ma najniższy błąd, ale około 140 s na stronę oznacza 20 godzin na 500 stron. Dodatkowo potrafi zmyślić płynne
  zdanie (CER tego nie wykrywa), więc nie jest silnikiem partii.

## Reguła wyboru domyślnego silnika (Z3)

Domyślny silnik odczytu słabych skanów to silnik o najniższym CER spośród tych, które mieszczą się w budżecie czasu:

`strony × czas na stronę ≤ budżet` (budżet zadania do 8 godzin).

Dla 500 stron i 8 godzin wychodzi 57 s na stronę: `ocr-vlm` odpada, zostaje `paddleocr` (500 × 23 s ≈ 3,2 godziny).
Dla 20 stron odpada nic i wybierasz `ocr-vlm` na stronach, które po `paddleocr` nadal wyglądają źle. Dlatego potok ma trzy
poziomy: Tesseract na całość, `paddleocr` na strony podejrzane, `ocr-vlm` na pojedyncze wycinki krytyczne.

## Granice pomiaru

Trzy strony to próbka do ustalenia rzędów wielkości, nie ranking do cytowania. Stopnie degradacji i krój wzorca (DejaVu
Serif, 12 pt) wpływają na wynik; skan telefonem, pieczątki i pismo odręczne mogą odwrócić kolejność (pismo odręczne
czyta tylko `ocr-vlm`). Przed dużą partią powtórz pomiar na 3–5 prawdziwych stronach z partii: strona z wzorcem
wpisanym ręcznie wystarczy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ocrmypdf` · danaco-id-0423 · plik `references/pomiar-silnikow.md`
