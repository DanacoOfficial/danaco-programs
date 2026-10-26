---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/kolor-i-daltonizm.md
temat: "Kolor liczbowo: ΔE2000 dla koloru marki i dryf po kompresji, błąd profilu, odróżnialność palety dla widzenia typowego i po symulacji daltonizmu, progi zmierzone na znanych paletach"
---
# Kolor i daltonizm

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba rozstrzygnąć liczbą: czy kolor w obrazie jest kolorem marki, czy paleta wykresu, statusów albo legendy da się odróżnić
(także przy zaburzeniu widzenia barw), albo czy kompresja i zarządzanie kolorem nie przesunęły barwy.

## ΔE2000: skala, którą mierzysz

ΔE2000 to odległość dwóch kolorów w przestrzeni zbliżonej do percepcji człowieka. Zmierzone wartości na sygnałach, które spotkasz w pracy:

| Zjawisko (zmierzone 10.10.2026 na kolorach marki Nexusa: `#754DF7`, `#06A869`, `#ED496D`, `#C07D02`) | ΔE2000 |
|---|---|
| JPEG jakość 90 i 75, WebP jakość 90–50, AVIF jakość 60–40, pole jednolitego koloru | 0,02–0,62 |
| JPEG jakość 50 | 0,02–0,88 |
| JPEG jakość 30 | 0,39–1,46 |
| wartości w profilu Display P3 pokazane jako sRGB (brak konwersji) | 14–22 |

Wnioski: kompresja nie zmienia koloru marki na polu jednolitym w stopniu, który zobaczysz; dryf ponad 2 oznacza zwykle błąd zarządzania kolorem
(zły profil, brak konwersji, tryb CMYK bez profilu) albo inny kolor w źródle. Dla koloru marki w gotowym materiale obowiązuje:

| ΔE2000 | Werdykt `kolor-marki.py` | Znaczenie |
|---|---|---|
| ≤ 2 | zgodny | w granicach kompresji; nie do zauważenia obok siebie |
| 2–5 | do sprawdzenia | zauważalny przy zestawieniu; sprawdź profil i etap eksportu |
| > 5 | inny kolor | błąd, nie tolerancja |

```bash
python-ocena $SKILL_DIR/scripts/kolor-marki.py baner.png "#754DF7"                    # najbliższe 2% pikseli obrazu
python-ocena $SKILL_DIR/scripts/kolor-marki.py baner.png "#754DF7" --obszar 40,40,200,80   # mediana wskazanego obszaru
```

Bez `--obszar` skrypt znajduje w obrazie piksele najbliższe kolorowi marki i podaje ich medianę: wynik „inny kolor” z ΔE około 45 znaczy, że koloru marki w obrazie
w ogóle nie ma, a nie że jest odbarwiony. Generator obrazów nie trafia w zadany odcień: do kolorów marki używaj obszarów kolorowych nakładanych w `magick` albo
HTML, a obraz z generatora tylko dla tła i fotografii.

## Odróżnialność palety: `paleta-cvd.py`

Skrypt liczy najmniejszą ΔE2000 między parami kolorów palety dla widzenia typowego oraz po symulacji protanopii, deuteranopii i tritanopii (model Machado 2009,
nasilenie 1,0). Progi wynikają z pomiaru znanych palet:

| Paleta | typowe | protanopia | deuteranopia | tritanopia |
|---|---:|---:|---:|---:|
| Okabe-Ito, 6 kolorów (projektowana pod daltonizm) | 22,2 | 12,3 | 12,6 | 10,9 |
| Okabe-Ito, 4 kolory | 22,2 | 18,4 | 12,6 | 15,5 |
| viridis, 5 stopni | 24,6 | 13,3 | 13,7 | 14,6 |
| statusy Nexusa: sukces, ostrzeżenie, akcent | 42,3 | 12,9 | 15,5 | 25,4 |
| semafor czerwony, zielony, bursztynowy | 39,3 | 10,8 | 4,6 | 24,8 |
| czerwień i zieleń (`#d62728`, `#2ca02c`) | 71,8 | 25,0 | 4,6 | 65,2 |
| Set1, 6 kolorów | 24,9 | 6,2 | 4,0 | 13,8 |
| tab10, 6 pierwszych | 16,2 | 1,2 | 4,6 | 12,1 |
| Dark2, 6 kolorów | 19,3 | 6,0 | 3,3 | 5,6 |

Progi skryptu: **≥ 10 dobre** (poziom palety Okabe-Ito, jedynej zaprojektowanej pod daltonizm), **7–10 uwaga**, **poniżej 7 odpada** (Set1, tab10, Dark2 i semafor
spadają tu w co najmniej jednym widzeniu). Kod wyjścia 1 oznacza werdykt „odpada” w którymś widzeniu.

```bash
python-ocena $SKILL_DIR/scripts/paleta-cvd.py "#e69f00" "#56b4e9" "#009e73" "#0072b2" "#d55e00" "#cc79a7"
```

Co zrobić z paletą, która odpada:

1. **Nie polegaj na samym odcieniu.** Dodaj drugi kanał: jasność (różna dla sąsiednich kategorii), kształt znacznika, wzór, etykietę bezpośrednio przy elemencie.
   Etykieta przy elemencie zastępuje legendę i rozwiązuje problem całkowicie.
2. **Rozdziel parę najgorszą**, którą skrypt wypisuje w trzeciej kolumnie: zwykle czerwień i zieleń (deuteranopia 4,6) albo fiolet i błękit (tritanopia).
3. **Zmniejsz liczbę kategorii.** Szósty kolor kosztuje więcej niż czwarty: Okabe-Ito spada z 18,4 do 12,3 (protanopia) po dodaniu dwóch kolorów.
4. Sprawdź wynik **na obrazie**, nie tylko na liście kolorów: `scripts/daltonizm.py` zapisuje PNG po symulacji trzech zaburzeń, a Ty oglądasz wykres w każdym z nich.

## Kontrast tekstu

Kontrast tekstu z pikseli (`ocena-ekranu.py`) zaniża mały tekst do 71–94% wartości z DOM (pomiar w `references/ocena-ekranow.md`): dla tekstu zwykłego żądaj co najmniej 4,5
z DOM; nagłówki od 24 px 3,0 z DOM. Na obrazie bez DOM (baner z napisem nałożonym `magick`) pismo ma zwykle 40 px i więcej, pomiar z pikseli jest wtedy
prawie dokładny: żądaj 4,5 dla tekstu zwykłego i 3,0 dla nagłówka. Gdzie położyć napis, by go spełnić: `references/mapa-uwagi.md`, skrypt `miejsce-na-tekst.py`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/kolor-i-daltonizm.md`
