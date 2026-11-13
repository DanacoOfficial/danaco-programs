---
skill: ssimulacra2
danaco-id: danaco-id-0994
program: ssimulacra2
plik: references/threshold-calibration.md
temat: "ssimulacra2: kalibracja progów na zdjęciach"
---

# ssimulacra2: kalibracja progów na zdjęciach

Kiedy czytać ten plik: ustalasz próg akceptacji dla nowego rodzaju materiału, porównujesz kodery
JPEG przy tej samej jakości albo wynik wydaje się zawyżony i podejrzewasz zły wzorzec.

## Materiał i metoda (10.10.2026)

Siedem zdjęć z `/danaco-nexus/danaco-programs/assets/zdjecia/unsplash-lite/podglad/` (640×853).
Wzorzec: zdjęcie zmniejszone do 75% (480×640) i zapisane jako PNG — dzięki temu siatka bloków
JPEG wzorca nie pokrywa się z siatką kodowanego wariantu. Każdy wzorzec kodowano `mozjpeg-cjpeg
-quality Q` oraz `magick -quality Q`, a wynik mierzono `ssimulacra2` i `butteraugli` (maksimum).

## Średnie z siedmiu zdjęć

| Koder | Q | Średni rozmiar | ssimulacra2 | butteraugli |
|---|---|---|---|---|
| mozjpeg | 70 | 22 231 B | 72,0 | 3,33 |
| mozjpeg | 75 | 24 925 B | 75,6 | 2,96 |
| mozjpeg | 80 | 32 281 B | 79,3 | 2,89 |
| mozjpeg | 85 | 37 697 B | 81,9 | 2,53 |
| mozjpeg | 90 | 54 678 B | 86,3 | 2,07 |
| magick | 70 | 27 323 B | 74,3 | 3,15 |
| magick | 75 | 30 123 B | 76,6 | 2,96 |
| magick | 80 | 34 517 B | 79,4 | 2,71 |
| magick | 85 | 40 633 B | 82,1 | 2,32 |
| magick | 90 | 61 242 B | 87,9 | 1,86 |

Wnioski: przy tej samej wartości Q oba kodery dają podobną ocenę, a mozjpeg robi pliki mniejsze
o 7–20%. Dla progu 80 (zdjęcia w treści strony) wystarcza mozjpeg Q85, dla progu 85 (zdjęcia
marki i produktowe) potrzeba Q90. Butteraugli poniżej 2,0 osiąga dopiero Q90 magick — dlatego przy
grafice z tekstem, gdzie liczy się najgorszy lokalny błąd, sprawdzaj oba programy.

## Pułapka zawyżonego wyniku

Ten sam pomiar ze wzorcem w pełnym rozmiarze (PNG zdekodowany z JPEG-a, ta sama siatka bloków)
dał magick Q85 średnio 90,5 zamiast 82,1, a mozjpeg Q85 84,5 zamiast 81,9. Koder z podobną tablicą
kwantyzacji „odtwarza” artefakty wzorca i metryka uznaje je za zgodność. Wzorcem musi być źródło
bezstratne albo obraz przeskalowany.

## Jak skalibrować własny materiał

1. Wybierz 5–10 obrazów typowych dla zlecenia (zdjęcia produktowe, grafiki z tekstem, zrzuty ekranu).
2. Zbuduj wzorce bezstratne i krzywą jakości jak w przepisie 2 skilla.
3. Obejrzyj warianty przy dwóch–trzech kolejnych poziomach i znajdź najniższy akceptowalny wzrokowo.
4. Za próg przyjmij najniższy wynik ssimulacra2 spośród wariantów zaakceptowanych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `ssimulacra2` · danaco-id-0994 · plik `references/threshold-calibration.md`
