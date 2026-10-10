---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/polecenia-edycji.md
temat: "Jak pisać polecenia edycji FLUX.1 Kontext, przykłady zmian i ocena wyniku"
---

# Polecenia edycji i ocena wyniku

## Kiedy czytać ten plik

Czytaj, gdy formułujesz polecenie edycji zdjęcia, edycja zmienia za dużo albo za mało, twarz
„odpływa” od oryginału albo trzeba ocenić wynik przed przekazaniem klientowi.

## Budowa polecenia

1. Po angielsku, jedno zdanie o zmianie: czasownik, obiekt, cecha („make the circle red”,
   „change the background to a quiet street at dusk”, „add a red baseball cap to the man”).
2. Drugie zdanie o tym, co zostaje: „keep his face, glasses and the background unchanged”,
   „keep the white background unchanged”. Bez tego model chętnie poprawia także resztę kadru.
3. Jedna zmiana na jedną edycję. Kolejne zmiany rób na wyniku poprzedniej edycji — łatwiej
   ocenić i cofnąć.
4. Napis na obrazie podawaj w cudzysłowie i dokładnie („replace the text on the sign with
   "OTWARTE"”); krótkie słowa wychodzą pewniej niż zdania.

## Typowe zmiany

| Zmiana | Przykład polecenia |
|---|---|
| kolor obiektu | `make the mug matte black, keep everything else unchanged` |
| ubiór | `make the woman wear a navy blazer, keep her face and pose unchanged` |
| tło | `replace the background with a light grey studio wall, keep the product unchanged` |
| styl | `turn the photo into a watercolor illustration, keep the composition` |
| dodanie obiektu | `add a small potted plant on the left side of the desk` |
| usunięcie obiektu | `remove the cup from the table, keep everything else unchanged` |

Usunięcie obiektu bez zmian reszty pewniej i szybciej robi `iopaint` (maska), a wycięcie tła
`rembg` — edycja opisem przelicza cały obraz.

## Ocena wyniku

- `bash $SKILL_DIR/scripts/porownanie.sh oryginal.png wynik.png` składa obrazy obok siebie
  i liczy udział zmienionych pikseli (tolerancja 10%). Przy edycji koloru koła 256×256 zmieniło się
  31,5% pikseli — dokładnie obszar koła; dużo większy udział przy małej zmianie oznacza, że model
  ruszył resztę kadru.
- Obejrzyj zestawienie: twarz, dłonie, napisy, krawędzie obiektu.
- To samo ziarno i te same parametry dają ten sam plik — przy akceptacji wariantu zapisz ziarno.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/polecenia-edycji.md`
