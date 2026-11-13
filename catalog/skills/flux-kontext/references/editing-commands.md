---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/editing-commands.md
temat: "Jak pisać polecenia edycji FLUX.1 Kontext: budowa, słownik, przykłady typowych zmian, poprawianie polecenia po złym wyniku"
---

# Polecenia edycji

## Kiedy czytać ten plik

Czytaj, gdy formułujesz polecenie, gdy edycja zmienia za dużo albo za mało, gdy twarz „odpływa” od oryginału i gdy zmiana nie zaszła.

## Budowa polecenia (trzy zdania)

1. **Zmiana**: czasownik, obiekt, cecha. „Change the daylight outside the window to a deep blue evening.”
2. **Zostaje**: lista konkretnych elementów z karty zmiany. „Keep the glass jar, the warm glow inside it, the windowsill and the composition unchanged.”
3. **Zasada** (opcjonalnie, przy portretach): „Keep the same person, face, hairstyle and pose.”

Dlaczego tak: model dostaje obraz i musi sam rozstrzygnąć, co jest „zmianą”. Bez drugiego zdania uznaje, że cały obraz jest do poprawienia. Konkretna lista („the jar”, „the glasses”) działa
lepiej niż ogólne „everything else”, bo wskazuje, co ma zostać nawet wtedy, gdy zmiana dotyka sąsiedniego obszaru (światło, odbicia).

## Słownik, który działa

| Zamiar | Słowa pewne | Słowa zawodne |
|---|---|---|
| zmiana koloru | „make the mug matte black” | „darker”, „more elegant” |
| pora dnia, światło | „change the daylight outside to deep blue evening” | „moody”, „cinematic” (zmienia całość) |
| nowe tło | „replace the background with a light grey studio wall” | „nice background” |
| styl | „turn the photo into a watercolor illustration, keep the composition” | „artistic” |
| dodanie obiektu | „add a small sprig of linden blossom on the sill to the left of the jar” (z miejscem) | „add decoration” |
| napis | „replace the text on the sign with "OTWARTE"” (krótkie słowo w cudzysłowie) | zdanie, polskie znaki diakrytyczne |
| usunięcie | „remove the cup from the table” | (pewniej `iopaint` z maską) |

## Zasady

1. Po angielsku. Polecenie po polsku daje brak zmiany albo losową.
2. Jedna zmiana na edycję; kolejne na wyniku poprzedniej.
3. Miejsce dla dodanego obiektu podaj słowami („to the left of”, „in the lower right corner”). Bez miejsca model stawia go środkiem kadru.
4. Nie używaj negacji jako sterowania („no people”): negatywnego promptu przy CFG 1 nie ma, a negacja w zdaniu bywa czytana jako prośba o obiekt. Pisz, co ma być.
5. `--cfg-scale` zostaw 1; siłą prowadzi `--guidance` (domyślnie 2,5). Wyższe guidance (3–3,5) wzmacnia zmianę kosztem większego ryzyka ruszenia reszty; niższe (1,8–2) chroni
   tożsamość kosztem słabszej zmiany. Zmieniaj tylko po zmierzeniu na planszy.
6. Ziarno 42 jest domyślne; do wariantów podawaj `--seed`.

## Poprawianie polecenia po złym wyniku

| Wynik | Poprawka polecenia |
|---|---|
| zmieniło się za dużo | wypisz konkretne elementy w zdaniu „zostaje”, obniż `--guidance` do 2 |
| zmiana nie zaszła | nazwij obiekt i cechę wprost, podnieś `--guidance` do 3, rozbij na dwie edycje |
| zmiana zaszła tylko częściowo (pół tła) | „the whole background”, „all of the window” |
| twarz inna niż na oryginale | trzecie zdanie o tej samej osobie, mniejsza zmiana, szkic w 384 px (twarz w 256 px ma za mało pikseli) |
| nowy obiekt w złym miejscu lub o złej skali | miejsce i rozmiar słowami („small”, „next to the jar”) |
| napis zmieniony | krótsze słowo, wielkie litery, bez polskich znaków; długi tekst dokładaj `magick` |

Przykład rozpracowany z liczbami: `references/example-time-of-day-change.md`. Ocena: `references/quality-criteria.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/editing-commands.md`
