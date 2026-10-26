---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/warianty-i-ocena.md
temat: "Pętla znaku: kilka wariantów, plansza, pomiar, wybór"
---

# Pętla: warianty, plansza, pomiar, wybór

## Kiedy czytać ten plik

Po koncepcji i konstrukcji, gdy trzeba wybrać jeden kształt z kilku i uzasadnić wybór liczbami oraz obrazem.

## Reguła wariantów

Wariant to **zmiana jednej relacji przy stałej reszcie** (grubość, siatka, kolor, kafel bez zmian). U Nexusa: punkt na linii stóp / punkt w środku okręgu łuku / punkt zastępujący stopę. Trzy warianty różniące się wszystkim naraz nie mówią, co zadecydowało. Od 3 do 4 wariantów; piąty zwykle jest powtórką.

Wariant, który ma mocne strony, ale łamie czytelność koncepcji (asymetria niszczy „n”), zapisujesz jako odrzucony z powodem. Odrzucenie z powodem jest częścią dostawy: klient pyta „dlaczego nie ten”.

## Przebieg

```bash
python3 $SKILL_DIR/scripts/konstrukcja-luku.py wy                       # trzy warianty + kontrola relacji
python-ocena $SKILL_DIR/scripts/plansza-wariantow.py wy/plansza.png wy/wariant-*.svg
python-ocena <katalog paczki python-ocena>/scripts/test-znaku.py wy/wariant-*.svg   # iou_16, kontrast, elementy
```

`plansza-wariantow.py` zapisuje planszę (128, 64, 32 px w skali 1:1 i 16 px powiększone 4 razy bez wygładzania, na tle ciemnym i jasnym) i drukuje `kreska_16` oraz werdykt; `iou_16` i werdykt sylwetki daje `test-znaku.py` (komentarz powyżej). Własne warianty podaj jako pliki SVG; skrypt `konstrukcja-luku.py` jest tylko generatorem przykładu.

## Co oglądasz na planszy (Read na PNG, zawsze)

1. Sylwetka w 16 px bez nazwy: czy odgadniesz znak? Jeśli widzisz plamę, wariant odpada niezależnie od liczb.
2. Rytm: czy puste pola (światło łuku, odstępy) mają zbliżony rozmiar? Jedno pole wyraźnie większe = relacja do poprawy.
3. Ciemne i jasne tło: znak biały bywa dobry tylko na jednym. Wymagane oba lub osobne warianty barwne (`przyklad-warianty-kolorystyczne.md`).
4. Dwa wzorce obok: wstaw w planszę najbliższy znak z galerii (`wzorce-przegladaj pokaz ID`). Gdy sylwetki są wymienne, zmień relację elementów.

## Tabela decyzji

| Wynik | Decyzja |
|---|---|
| `kreska_16` poniżej 1,5 px | pogrub kreskę w rysunku 16 px do 2 px (nie w całym systemie) |
| `iou_16` (z `test-znaku.py`) 0,75-0,85, kreska co najmniej 1,5 | przerysuj 16 px na siatce pikseli (`konstrukcja-i-progi.md`), nie pogrubiaj |
| `iou_16` poniżej 0,75 | za dużo detalu: usuń element lub połącz figury |
| `zgubione_32` powyżej 0 | element mniejszy niż 1/32 boku: usuń |
| kontrast poniżej 3:1 | zmień tło lub barwę znaku; dla gradientu ustaw znak tam, gdzie tło ciemniejsze |
| dwa warianty równe w pomiarach | wygrywa ten, który ma opowiadalną konstrukcję (jedno zdanie) |

## Kolor znaku

Paleta marki przez `python-ocena paleta-cvd.py` (dla Nexusa: najgorsza para po symulacji tritanopii ΔE 8,6, czyli uwaga, ale pary Apricot i Rose rozróżnia kształt, nie kolor). Kolor ma uzasadnienie i odrębność od kategorii; kolor jako jedyny nośnik znaczenia jest błędem. Znak musi działać też w czerni i bieli (zestaw wariantów: `scripts/warianty-logo.py`).

## Wyniki zmierzone na szkielecie `konstrukcja-luku.py` (znak bez kafla, tło #1B1B2F)

| Wariant | kreska_16 (px) | iou_16 | Uwaga |
|---|---|---|---|
| 1 próg (punkt na linii stóp) | 1,88 | 0,76 | trzy zakończenia u dołu, bliski znakowi o tym samym szkielecie |
| 2 środek (punkt w środku łuku) | 1,88 | 0,78 | konstrukcja opisywalna, zwycięzca koncepcyjny |
| 3 domknięcie (punkt w miejscu stopy) | 1,88 | 0,75 | asymetria, „n” słabnie |
| rysunek 16 px na siatce (wariant 2) | 1,91 | 0,86 | zalicza |

Różnice 0,02-0,03 między wariantami 1-3 mieszczą się w szumie fazy pikseli: o wyborze decyduje koncepcja, nie ta różnica. Pomiar służy do wyrzucenia wariantów złych, nie do rozstrzygania między dobrymi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/warianty-i-ocena.md`
