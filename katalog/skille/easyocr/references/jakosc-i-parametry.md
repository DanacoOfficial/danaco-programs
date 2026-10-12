---
skill: easyocr
danaco-id: danaco-id-1178
program: easyocr
plik: references/jakosc-i-parametry.md
temat: "EasyOCR: przygotowanie obrazu, progi detektora i łączenia linii, dekodery, obrót, skrypt dla wielu obrazów, porównanie silników OCR"
---

# Jakość odczytu w EasyOCR: przygotowanie obrazu i parametry

## Kiedy czytać ten plik

Czytaj, gdy odczyt jest słaby (brakujące linie, pocięte zdania, błędne litery), gdy trzeba przetworzyć wiele
obrazów jednym skryptem albo uzgodnić wynik z drugim silnikiem OCR.

## Najpierw obraz, potem parametry

Większość złych odczytów wynika z obrazu, nie z progów. Kolejność poprawek:

1. **Rozmiar.** Wysokość liter powinna wynosić co najmniej 20–30 px. Obraz z drobnym tekstem powiększ 2–3 razy
   (Pillow: `obraz.resize((3 * szer, 3 * wys), Image.LANCZOS)`).
2. **Obrót.** Obraz obrócony o 90° lub do góry nogami czytaj z `rotation_info=[90, 180, 270]` w interfejsie
   Pythona; program próbuje wszystkich kątów i wybiera najlepszy (trzy razy dłużej).
3. **Kontrast.** Szare tło i blade litery popraw `contrast_ths` oraz `adjust_contrast` albo wyrównaj histogram
   przed odczytem. Odwrócone barwy (jasne litery na ciemnym tle) EasyOCR zwykle czyta, ale przy słabej
   pewności odwróć obraz i porównaj.
4. **Skos i zakłócenia.** Wyprostuj skan (`unpaper`, `deskew`), wytnij ramki i tło poza tekstem.
5. **Szum JPEG.** Zapisuj obrazy do OCR jako PNG, nie jako mocno skompresowane JPEG.

## Parametry detektora (CRAFT)

Wartości domyślne z `readtext` w wersji 1.7.2:

| Parametr | Domyślnie | Kiedy zmienić |
|---|---|---|
| `text_threshold` | 0,7 | obniż do 0,5, gdy detektor pomija blade litery; podnieś, gdy znajduje tekst tam, gdzie go nie ma |
| `low_text` | 0,4 | obniż (0,3), by obejmować niewyraźne brzegi znaków |
| `link_threshold` | 0,4 | podnieś, gdy sąsiednie wyrazy łączą się w jedną linię; obniż, gdy linia rozpada się na części |
| `canvas_size` | 2560 | najdłuższy bok po skalowaniu; zwiększ dla dużych obrazów z drobnym tekstem (więcej pamięci i czasu) |
| `mag_ratio` | 1,0 | powiększenie przed detekcją; 1,5–2,0 dla drobnego tekstu zamiast ręcznego skalowania |
| `min_size` | 20 | pomija ramki mniejsze niż to (px); obniż, by odczytywać drobne napisy |

## Parametry łączenia linii

| Parametr | Domyślnie | Skutek |
|---|---|---|
| `paragraph` | `False` | `True` łączy bliskie linie w akapity i usuwa pewność z wyniku |
| `x_ths` | 1,0 | maks. odstęp poziomy do połączenia w jedną linię (przy `paragraph=True`) |
| `y_ths` | 0,5 | maks. odstęp pionowy do połączenia w akapit |
| `width_ths` | 0,5 | maks. odstęp poziomy do połączenia ramek w jednej linii |
| `height_ths` | 0,5 | maks. różnica wysokości połączonych ramek |
| `slope_ths` | 0,1 | maks. nachylenie linii łączonych ramek |
| `ycenter_ths` | 0,5 | maks. przesunięcie środków w pionie |

Wielokolumnowy układ czyta EasyOCR w kolejności wykrytych ramek, niekoniecznie w kolejności czytania; dla
gazet i dokumentów z kolumnami użyj `docling` albo `paddleocr` z analizą układu.

## Rozpoznawanie i dekoder

- `decoder='greedy'` (domyślny) jest najszybszy. `beamsearch` z `beamWidth=5` daje czasem lepsze
  słowa kosztem czasu; `wordbeamsearch` wymaga słownika, którego tu nie ma.
- `allowlist` i `blocklist` zawężają alfabet. Dla numerów (faktur, kodów) `allowlist='0123456789-/'`
  eliminuje litery w miejscu cyfr, ale na zniekształconym obrazie poda cyfry zamiast właściwych liter.
- `batch_size` zwiększa przepustowość wielu małych linii; `workers=0` jest bezpieczne na wspólnym serwerze.

## Skrypt dla wielu obrazów

Reader ładuj raz (ładowanie modeli trwa około sekundy), a obrazy przetwarzaj w pętli:

```python
import easyocr, json, sys
czytnik = easyocr.Reader(["pl", "en"], gpu=False, download_enabled=False, verbose=False)
for sciezka in sys.argv[1:]:
    wynik = czytnik.readtext(sciezka, paragraph=False)
    print(json.dumps({"plik": sciezka,
                      "linie": [{"tekst": t, "pewnosc": round(float(p), 3)} for _, t, p in wynik]},
                     ensure_ascii=False))
```

Uruchom przez polecenie środowiska z `EASYOCR_MODULE_PATH=/danaco-nexus/danaco-programs/modele/dokumenty/easyocr`.
Wątki ogranicz do czterech (`OMP_NUM_THREADS=4`) i dodaj `nice -n 10`.

## Porównanie z innymi silnikami

| Silnik | Mocna strona | Słaba strona |
|---|---|---|
| `rapidocr` | ok. 1,5 s na obraz, ramka i pewność każdej linii | bez analizy układu strony |
| `paddleocr` | modele PP-OCRv6, automatyczny obrót, analiza układu i tabel | cięższy, więcej zależności |
| `tesseract` | hOCR, ALTO i PDF z niewidoczną warstwą tekstu, model polski | wrażliwy na jakość obrazu |
| `easyocr` | napisy w scenie, obrót, wiele alfabetów po dodaniu wag | błędy liter w drobnym tekście, pusta komórka w tabelach |

Porównanie na jednym dokumencie (docling): `easyocr` zwracał błędy liter, brak ceny w komórce i gubił punkty
list, więc do dokumentów z układem używaj go tylko jako drugiej opinii.

## Zasady raportu

Podaj: obraz wejściowy (rozmiar), polecenie z językami, odczytany tekst z pewnością dla linii poniżej 0,6 oraz
informację, czy drugi silnik zgodził się z wynikiem. Linie o niskiej pewności zaznacz do ręcznej kontroli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `easyocr` · danaco-id-1178 · plik `references/jakosc-i-parametry.md`
