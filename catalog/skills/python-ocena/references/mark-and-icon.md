---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/mark-and-icon.md
temat: "Test znaku i ikony w małych rozmiarach: zgodność sylwetki w 16 i 32 px, zgubione elementy, kontrast brzegu, liczba kolorów; progi zmierzone na znakach Nexusa, e-kancelarii i kontrprzykładach; pętla z Inkscape"
---
# Znak i ikona

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy powstaje albo jest poprawiany znak (sygnet), ikona aplikacji, favicon lub awatar. Najczęstsza wada znaku narysowanego na dużej płaszczyźnie: przy 16 i 32 px
rozpada się na szum. Test zajmuje sekundę i zastępuje zgadywanie „na oko w powiększeniu”.

## Dlaczego nie modele estetyki

`ocena-estetyki` i `laion_aes` oceniają zdjęcia i bogate obrazy; proste grafiki i znaki dostają niskie noty z natury modelu (to opisuje też `ocena-estetyki`). Prosty, bardzo dobry
sygnet dostanie gorszą notę niż rozmyte zdjęcie. Znak ocenia się inaczej: czy sylwetka przeżywa zmniejszenie, czy ma kontrast z tłem i czy nie ma zbyt wielu elementów.
Idea znaku (rdzeń marki, złoża znaczeń, test sygnetu bez nazwy) pozostaje poza zasięgiem maszyny: to praca na etapie koncepcji, a ten test sprawdza wykonanie.

## Miary `test-znaku.py`

Wejście: SVG (renderowany `resvg` do 512 px) albo PNG (z kanałem alfa lub z jednolitym tłem w narożnikach). `--tlo "#rrggbb"` wskazuje tło, na którym znak będzie używany.

| Kolumna | Znaczenie | Próg |
|---|---|---|
| `zajetosc` | udział powierzchni obrazu zajęty przez sylwetkę | informacyjnie |
| `iou_16`, `iou_32` | część wspólna przez sumę (IoU) sylwetki w 16 i 32 px (po powiększeniu) z sylwetką w 128 px | `iou_16` co najmniej 0,80 |
| `kolory` | liczba odcieni zajmujących po 3% sylwetki lub więcej | powyżej 4: „zalicza z uwagą” (potrzebna wersja mono) |
| `kontrast` | kontrast WCAG koloru brzegu znaku z tłem | co najmniej 3,0 (elementy graficzne) |
| `elementy` | liczba osobnych części sylwetki od 0,5% powierzchni | najwyżej 6 |
| `zgubione_32` | liczba części większych niż 0,02% obrazu, które nie przeżywają w 32 px | 0 |

Werdykt: „zalicza”, „zalicza z uwagą” (przeszło, ale znak ma więcej niż 4 kolory) albo „odpada” (kod wyjścia 1).

## Pomiar

| Znak | iou_16 | zgubione_32 | kontrast | kolory | Werdykt |
|---|---:|---:|---:|---:|---|
| ikona e-kancelarii (kafel z `ek`, 512 px) | 0,98 | 0 | 17,2 | 3 | zalicza |
| Nexus, znak ciemny | 0,89 | 0 | 16,7 | 1 | zalicza |
| Nexus, symbol jednobarwny | 0,89 | 0 | 16,7 | 1 | zalicza |
| Nexus, symbol z gradientem, tło jasne | 0,98 | 0 | 2,9 | 11 | odpada (kontrast) |
| Nexus, symbol z gradientem, tło `#0d0f17` | 0,98 | 0 | 5,2 | 11 | zalicza z uwagą |
| awatar e-kancelarii (pełne pole z ramką i `ek`, 1024 px) | 0,27 | 0 | 5,2 | 4 | odpada (nie na 16 px) |
| kontrprzykład: cienkie koła | 0,00 | 1 | 13,1 | 1 | odpada |
| kontrprzykład: herb z promieniami | 0,00 | 57 | 12,6 | 2 | odpada |
| kontrprzykład: 30 drobnych kształtów | 0,38 | 1 | 3,9 | 5 | odpada |
| kontrprzykład: duży znak z drobnym napisem | 0,88 | 10 | 13,1 | 1 | odpada (napis ginie) |
| kontrprzykład: jasnoszary znak na białym | 0,91 | 0 | 1,3 | 1 | odpada (kontrast) |
| kontrprzykład: tęczowe koło | 0,94 | 0 | 3,0 | 7 | zalicza z uwagą |

Wnioski do przeniesienia na własne znaki:

- **Znak z gradientem ma dwie wersje**: kolorową na tło, na którym kontrast wystarcza, i jednobarwną. Nexus tak robi (symbol jednobarwny zalicza z wynikiem 0,89).
  Test pokazuje, którego tła kolorowa wersja nie znosi: tu jasnego (2,9), a ciemne przechodzi (5,2).
- **Znak jest sylwetką**: detal wewnątrz pola o stałym kolorze jest niewidoczny dla testu i w 16 px. Awatar z ramką i literami dostał 0,27, a ikona z tym samym motywem
  na kafelku 0,98, bo test mierzy kafel. Do favicona używaj formy, której sylwetka niesie znaczenie, i testuj ją osobno od kafla.
- **Drobny napis przy znaku** (hasło, nazwa spółki) znika w 32 px: `zgubione_32` wynosi wtedy 10 i więcej. Napis idzie do układu poziomego lub pionowego, nie do sygnetu.
- **Znak z kresek** (kontur z poprzeczką: koło o średnicy 76% szerokości) zmierzono dla grubości kreski od 1/256 do 1/8 szerokości: `iou_16` wynosi 0,00 przy kresce
  do 1/42, 0,30 przy 1/32, 0,60 przy 1/16, 0,75 przy 1/10 i 0,87 przy 1/8 (zalicza); `iou_32` przekracza 0,80 od 1/12. Do favicona 16 px kreska ma mieć co najmniej 1/8 szerokości znaku,
  do 32 px co najmniej 1/12; poniżej tego sygnet zamień na bryłę.

## Przebieg z Inkscape i `resvg`

```bash
python-ocena $SKILL_DIR/scripts/test-znaku.py znak.svg                       # renderuje resvg do 512 px
python-ocena $SKILL_DIR/scripts/test-znaku.py znak.svg --tlo "#0d0f17"        # to samo na ciemnym tle
inkscape znak.svg --export-type=png --export-width=512 --export-filename=znak-512.png
python-ocena $SKILL_DIR/scripts/test-znaku.py znak-512.png
```

1. Zmieniasz SVG (`inkscape` interaktywnie, przez skrypt albo ręcznie), eksportujesz i uruchamiasz test.
2. Wynik „odpada” z `zgubione_32` większym od 0: uprość, usuń elementy poniżej progu albo pogrub kreski; z `iou_16` poniżej 0,80: zwiększ krzywizny i prześwity;
   z `kontrastem`: zmień kolor albo przygotuj wersję na to tło.
3. Wynik „zalicza” jest warunkiem koniecznym, nie wystarczającym: obejrzyj znak w 16, 32 i 256 px obok siebie (`magick montage`) i zadaj test sygnetu bez nazwy.
4. Znak z `kolory` powyżej 4 dostaje wersję jednobarwną i test tej wersji.

Kontrprzykłady użyte w pomiarze są w `assets/kalibracja/znaki.tsv`; do własnych prób służą `assets/znaki/znak-dobry.svg` (zalicza) i `assets/znaki/znak-slaby.svg` (cienkie koła i promienie, odpada).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/mark-and-icon.md`
