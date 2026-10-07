# Przykład 3: mockup wizytówki z folią (gotowa scena `mockup`) – i jego ograniczenie

**Zadanie.** Wizytówka „Brzoza” (SVG z pakietu `inkscape`) na betonowym blacie, liść i deskryptor
w złotej folii.

```bash
inkscape /danaco/programy/katalog/skille/inkscape/examples/wizytowka.svg -w 1700 -h 1100 --export-area-page -o front.png
magick front.png -fuzz 12% -fill white -opaque "#8BC34A" -fill black +opaque white maska.png
nice -n 19 ionice -c3 timeout 900 taskset -c 0-7 mockup wizytowka --front front.png --folia maska.png \
     --kolor-folii zloto --blat Concrete025 --probki 64 -o wiz-mockup.png
```
**Wynik:** 25,9 s, 1600×1067. Maska folii: 4,3% pola. Miniatura `mockup-wizytowka.jpg`.

**Ocena (pomiar zamiast „ładnie wyszło”).** Kompozycja i perspektywa poprawne, folia odróżnia się
od druku. Ale barwa karty: zadane #1E2A23 (30,42,35) → w renderze (93,110,101); blat 233/255;
folia matowa. Dla klienta z ciemną identyfikacją ten mockup **przekłamuje markę** – nie wysyłać
jako wiernego koloru. Przyczyna i obejście: `references/mockupy.md` §8 (stałe 900 W w scenie
bibliotecznej; zgłoszone do decyzji).
