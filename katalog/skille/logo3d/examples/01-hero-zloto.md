# Przykład 1: złote logo 3D na hero strony – od SVG do finału

**Zadanie.** Logo „Brzoza” (sygnet-liść + napis, SVG z inkscape `zestaw-logo.sh`) jako złota bryła
w ciemnym studiu, 1920×1080, na stronę główną.

**Kroki i decyzje.**
1. Przygotowanie SVG: deskryptor usunięty (w 3/4 drobny tekst dawał nachodzące, wysokie boki – pierwszy
   próbny render), trzonek zsumowany z liściem, żyłka wycięta (`references/przygotowanie-svg.md`).
   `przygotuj-svg-3d.sh logo-3d.svg …` → 2 ścieżki, 0 tekstu, 0 obrysów, brak nakładania.
2. Podgląd: `bash scripts/l3d.sh --svg logo-3d.svg --probki 16 --rozdzielczosc 640x360 -o podglad.png` – 1,8 s.
3. Finał z GLB:
   ```bash
   bash scripts/l3d.sh --svg examples/logo-3d.svg --material zloto --probki 256 -o hero.png --glb logo.glb
   bash scripts/kontrola-renderu.sh hero.png
   ```

**Wynik (01.10.2026, 8 wątków):** 333 s, 2,3 GB RAM, `hero.png` 1 891 247 B. Kontrola:
```
rozmiar 1920x1080 | jasność średnia 15.2%
prześwietlone (≥99,6%): 0.30% OK
czysta czerń (≤0,8%): 0.2% OK
szum tła: 0.09% OK
```
Miniatura: `hero-zloto-podglad.jpg` (960 px, 32 kB).

**Ocena.** Lica liter z gradientem tonalnym (blenda), fazy z liniami odblasków, tło ciemne z ciepłą
poświatą, odbicie w podłodze rozmyte – spełnia kryteria „drogiego” wyglądu. Szum niewidoczny przy
256 próbkach (0,09%). Do decyzji z klientem: napis „wisi” nad podłogą (układ 2D: napis wyżej niż
podstawa trzonka) – jeśli ma stać, osobny układ SVG. `logo.glb` z `--glb` ma 2,6 MB i panel/cykloramę –
na stronę użyj przykładu 4.
