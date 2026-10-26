---
skill: python-bpy
danaco-id: danaco-id-0028
program: python-bpy
plik: references/jakosc-renderu.md
temat: "Próbki, odszumianie i czas renderu Cycles na CPU: pomiar, wybór ustawień, ocena wyniku"
---

# Jakość i czas renderu Cycles na CPU

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy dobierasz `scene.cycles.samples` i odszumianie do renderu w
`python-bpy`, gdy render jest za wolny albo ziarnisty, albo gdy musisz ocenić, czy obraz jest
wystarczająco czysty, żeby oddać go klientowi.

## Spis treści

1. Pomiar z 01.10.2026
2. Wnioski i ustawienie domyślne
3. Kiedy odszumianie szkodzi
4. Jak ocenić wynik
5. Czas: co się składa na wywołanie
6. Zasady skalowania sceny

## 1. Pomiar z 01.10.2026

Scena produktowa (podłoga, kula z Principled BSDF, światło obszarowe) w rozdzielczości 480×360,
`threads=8`, `use_adaptive_sampling = False`. Wzorzec: 1024 próbki bez odszumiania. Miara:
PSNR względem wzorca (`magick compare -metric PSNR`).

| `samples` | `use_denoising` | Czas całego wywołania | PSNR |
|---|---|---|---|
| 16 | False | 1,5 s | 39,2 dB, ziarno w cieniu i na kuli widoczne |
| 16 | True | 1,2 s | 51,9 dB |
| 64 | False | 2,3 s | 46,3 dB |
| 64 | True | 2,7 s | 54,4 dB |
| 256 | False | 6,8 s | 51,9 dB |
| 1024 | False | 27,0 s | wzorzec |

Adaptacyjne próbkowanie wyłączono w pomiarze, żeby liczba próbek była porównywalna między
wierszami. W zwykłej pracy zostaw je domyślnie włączone, bo dodatkowo skraca czas.

## 2. Wnioski i ustawienie domyślne

Odszumianie OpenImageDenoise, działające na CPU, przy 16 próbkach daje ten sam błąd względem
wzorca co 256 próbek bez odszumiania, w około jednej piątej czasu. Dlatego:

- domyślnie renderuj z `scene.cycles.use_denoising = True` i 32–128 próbkami;
- skrypt `$SKILL_DIR/scripts/scena-produktowa.py` włącza odszumianie opcją `--odszumianie`;
- bez tej opcji skrypt ustawia `use_denoising = False`, żeby wynik był porównywalny z pomiarem.

## 3. Kiedy odszumianie szkodzi

Odszumiacz rozmywa drobne faktury tak, jak rozmywa szum:

- tkaniny,
- szczotkowany metal,
- tekst na etykiecie produktu.

W takich scenach użyj jednego z rozwiązań:

1. więcej próbek (256 i więcej) i odszumianie wyłączone;
2. odszumianie z przebiegami pomocniczymi: ustawienie `denoising_input_passes` z albedo i
   normalnymi lepiej zachowuje detal niż odszumianie samego koloru.

## 4. Jak ocenić wynik

1. Wyrenderuj kontrolnie ten sam kadr z czterokrotnie większą liczbą próbek.
2. Porównaj wycinek w skali 100% (nie cały obraz pomniejszony).
3. Policz PSNR obu obrazów: `magick compare -metric PSNR render.png kontrola.png null:`.
4. Uznaj wynik za wystarczający, gdy PSNR wynosi co najmniej 40 dB i na fakturach nie widać
   plastikowych plam, czyli wygładzonych obszarów tam, gdzie powinien być detal.

Próg 40 dB pochodzi z pomiaru w sekcji 1: bez odszumiania 16 próbek (39,2 dB) pokazuje wyraźne
ziarno, a 64 próbki (46,3 dB) są czyste.

## 5. Czas: co się składa na wywołanie

| Pomiar | Wartość | Co zawiera |
|---|---|---|
| Scena 320×240, 32 próbki, jedna kula i płaszczyzna | 12,4 s | start procesu, inicjalizacja Blendera, budowa sceny, render |
| Trzy renderu 240×180, 24 próbki, scena zbudowana raz | poniżej 1 s łącznie | jeden start procesu i trzy renderu w pętli |
| Kolejny render w tym samym, rozgrzanym procesie | poniżej 0,15 s | sam render |

Z tego wynika zasada wydajności: koszt startu Blendera płacisz raz na proces. Serię wariantów
(kolor, kąt kamery, format) zawsze renderuj w pętli w jednym procesie, a nie osobnymi
wywołaniami `python-bpy`. Skrypt `$SKILL_DIR/scripts/scena-produktowa.py --warianty` pokazuje
ten wzorzec.

## 6. Zasady skalowania sceny

- Czas Cycles na CPU rośnie w przybliżeniu liniowo z liczbą próbek. Czterokrotnie więcej próbek
  na tej samej scenie i sprzęcie to w przybliżeniu czterokrotnie dłuższy sam render.
- Scena z teksturami i większa rozdzielczość kosztują proporcjonalnie więcej niż scena próbna.
  Najpierw ustaw niskie `samples` i małą rozdzielczość, sprawdź kadr, dopiero potem skaluj do
  jakości finalnej.
- Ciężkie renderowanie (wysoka rozdzielczość, `samples` powyżej 100, złożone sceny) uruchamiaj
  pod `flock`, żeby kilka zleceń nie rywalizowało o procesor, i pod `nice -n 19 ionice -c3`,
  z limitem czasu przez `timeout`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-bpy` · danaco-id-0028 · plik `references/jakosc-renderu.md`
