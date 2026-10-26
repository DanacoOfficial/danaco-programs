---
skill: inkscape
danaco-id: danaco-id-0572
program: inkscape
plik: references/przyklad-warianty-kolorystyczne.md
temat: "Przykład 2: warianty kolorystyczne i kontrast"
---

# Przykład 2: warianty kolorystyczne i kontrast

## Kiedy czytać ten plik

Czytaj ten plik, gdy chcesz zobaczyć pełny przebieg generowania wariantów barwnych logo z liczbami kontrastu, żeby porównać z własnym wynikiem.


**Zadanie.** Z logo w krzywych (wynik przykładu 1) przygotuj pozytyw, negatyw, mono czarne, mono
białe i wariant w barwie akcentu; oceń, czy każdy działa na swoim tle.

**Polecenie.**
```bash
python3 $SKILL_DIR/scripts/warianty-logo.py $TMPDIR/brzoza/logo-krzywe.svg $TMPDIR/brzoza/warianty \
  --jasne "#F4F1EA" --ciemne "#1E2A23" --akcent "#2E7D4F" --detal "#FFFFFF"
```
`--detal "#FFFFFF"` – biała żyłka liścia jest detalem wewnętrznym: w mono przyjmuje barwę tła
(bez tego mono-czarne miało liść bez żyłki – sprawdzone w pierwszym przebiegu).

**Wynik (01.10.2026):**
```
barwy w logo: #1E2A23, #2E7D4F, #3A3A3A, #5CA04C, #FFFFFF; gradienty spłaszczone: {'gr-liscie': '#5CA04C'}
SŁABO pozytyw      tło #F4F1EA: #1E2A23 13.2:1, #2E7D4F 4.5:1, #3A3A3A 10.1:1, #5CA04C 2.8:1
OK  negatyw      tło #1E2A23: #5CA04C 4.7:1, #F4F1EA 13.2:1
OK  mono-czarne  tło #F4F1EA: #1E2A23 13.2:1
OK  mono-biale   tło #1E2A23: #F4F1EA 13.2:1
OK  akcent       tło #F4F1EA: #2E7D4F 4.5:1
```
Plansza: `warianty-plansza.png` (600 px szer., 75 kB).

**Ocena.** Negatyw i mono – bez zastrzeżeń. Pozytyw: średnia barwa gradientu liścia (#5CA04C)
ma 2,8:1 do kremowego tła – poniżej 3:1 dla grafiki (WCAG 1.4.11); jasny koniec gradientu (#8BC34A)
jest jeszcze słabszy (1,86:1). Rekomendacja dla klienta: przyciemnić jasny przystanek gradientu do
#548F35 (3,48:1 – policzone tą samą formułą; #5E9F3A dawałby tylko 2,87:1) albo dać liściowi kontur #2E7D4F. To jest wartość pracy specjalisty – skrypt wskazał
problem, którego „na oko” na białym monitorze nie widać.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `inkscape` · danaco-id-0572 · plik `references/przyklad-warianty-kolorystyczne.md`