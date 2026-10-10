---
skill: natronrenderer
danaco-id: danaco-id-1123
program: NatronRenderer
plik: references/keying-zielonego-tla.md
temat: "Keying zielonego tła w NatronRenderer: węzeł PIK, czysta plansza, suwak tło-włosy, pomiar jakości maski na kadrze ze znaną maską"
---

# Keying zielonego tła

## Kiedy czytać ten plik

Czytaj, gdy trzeba oddzielić postać od zielonego (lub niebieskiego) ekranu i wstawić ją na nowe tło, oraz gdy
trzeba ocenić jakość maski bez maski wzorcowej. Pomiary pochodzą z 10.10.2026.

## 1. Co decyduje o dobrym kluczu

Maska (alfa) ma być pełna wewnątrz postaci (bez dziur), zerowa w tle (bez „mgły” z nierównego oświetlenia ekranu),
miękka i szczegółowa na krawędziach (włosy, rozmycie ruchu). Przelanie zieleni (poświata odbita od ekranu na skórze i
krawędziach) trzeba usunąć, inaczej postać na nowym tle ma zielony obrys. Największy wróg to nierówne oświetlenie
ekranu: jeden „kolor klucza” pasuje tylko do części tła, a reszta zostaje półprzezroczysta.

Węzły w tej instalacji: `net.sf.openfx.PIK` (port IBK z Nuke, wejścia 0 `Fg`, 1 `PFg`, 2 `C` czysta plansza, 3 `Bg`),
`net.sf.openfx.ChromaKeyerPlugin`, `net.sf.openfx.KeyerPlugin`, `net.sf.openfx.HueKeyer`, `net.sf.openfx.Despill`,
do obróbki maski `net.sf.cimg.CImgErode`, `CImgDilate`, `eu.cimg.ErodeBlur`, łączenie `net.sf.openfx.MergePlugin`,
`Premult` i `Unpremult`.

## 2. Przepis

```bash
mkdir -p home
WE=$PWD/kadr.png WY=$PWD/klucz.png CP=$PWD/pusta-plansza.png FORMAT=HD HOME=$PWD/home \
  timeout -k 10 120 nice -n 10 NatronRenderer -w Write1 $SKILL_DIR/scripts/klucz_pik.py 1
# bez planszy: KOLOR="0.21,0.68,0.23" (próbka tła 0–1), opcjonalnie CLIP="0.1,0.9"
```

Zmienne `klucz_pik.py`: `WE`, `WY` (RGBA, PNG albo EXR), `CP` (czysta plansza), `KOLOR`, `CLIP`, `EKRAN`
(`green` albo `blue`), `FORMAT` (format projektu o rozmiarze zgodnym z wejściem, np. `HD` dla 1920x1080).
Sekwencja: `WE=…/k_####.png WY=…/o_####.png` i zakres klatek po skrypcie. Wynik ma alfę premultiplikowaną.
Podgląd na kontrastowym tle: `magick klucz.png -background '#203040' -flatten podglad.png`.

## 3. Pomiar na kadrze ze znaną maską

Kadr syntetyczny `scripts/zielone-testowe.py` (1920x1080: postać, cienkie włosy, tło z gradientem jasności,
przelanie zieleni na krawędziach) i ocena `scripts/ocen-maske.py` (MAE alfy, błąd na krawędzi, procent tła z alfą
powyżej 0,05, procent dziur w postaci). Render jednego kadru 1080p: ok. 2,6 s.

| Ustawienie | MAE | MAE krawędzi | tło resztkowe | dziury |
|---|---|---|---|---|
| PIK, kolor wybrany (`pick`, średnia tła) | 0,056 | 0,184 | 42,0% | 1,59% |
| PIK `pick` + `CLIP=0.10,0.9` | 0,030 | 0,227 | 20,4% | 0,02% |
| PIK `pick` + `CLIP=0.25,0.9` | 0,013 | 0,306 | 0,42% | 0,03% |
| PIK + czysta plansza (`CP`) | 0,023 | 0,224 | 13,4% | 1,47% |
| PIK + czysta plansza + `CLIP=0.08,0.95` | **0,011** | 0,266 | 0,33% | 0,20% |

Błąd krawędzi jest wysoki w całej tabeli, bo kadr ma silne przelanie na całym pasie krawędzi (82 tys. pikseli);
porównuj wiersze między sobą, nie z zerem.

Wnioski:

- Najlepszą równowagę dała czysta plansza z lekkim przycięciem maski ekranu. Kadr pustego tła z tej samej kamery
  i światła zamawiaj przy zleceniu zdjęć.
- `screenClipMin` (`CLIP`) usuwa mgłę w tle, ale każde podniesienie zjada miękkie krawędzie (błąd krawędzi rośnie z
  0,184 do 0,306). To suwak tło–włosy: ustaw najniższą wartość, przy której tło znika.
- PIK sam usuwa przelanie zieleni: miara `G − max(R, B)` na krawędzi spadła z 0,231 w surowym kadrze do 0,000 we
  wszystkich ustawieniach, więc dodatkowy `Despill` nie był potrzebny.

## 4. Kontrola maski bez maski wzorcowej

- Podgląd na trzech tłach: czarnym, białym i nasyconym (np. `#ff00ff`) — mgła w tle, dziury i zielony obrys są
  widoczne od razu.
- Sam kanał alfa: `magick klucz.png -alpha extract alfa.png`; tło ma być czarne, postać biała. Średnią alfy
  (`magick alfa.png -format "%[fx:mean]" info:`) porównuj między ustawieniami.
- Przelanie: w obszarze krawędzi `G − max(R, B)` powyżej zera oznacza zieloną poświatę.
- Sekwencja: „gotowanie się” krawędzi między klatkami widać tylko w ruchu, więc obejrzyj arkusz klatek
  (`ffmpeg … tile`), nie jedną klatkę.

## 5. Kiedy nie keying węzłowy

Brak jednolitego ekranu (zwykłe tło): modele segmentacji `transparent-background` albo `rvm`. Zielone tło z bardzo
cienkimi włosami na nierównym ekranie: PIK z planszą jako maska rdzenia i model segmentacji tylko na krawędzie,
połączone `MergePlugin`.

## 6. Wtopienie postaci w nowe tło

Dobry klucz to połowa pracy; reszta to dopasowanie postaci do tła: kierunek i barwa światła, kontrast i czerń,
ziarno (postać z kamery ma ziarno, tło z grafiki nie), lekkie rozmycie krawędzi o promieniu 0,5–1 px i cień lub
odbłysk od tła. Sprawdzian: zmniejsz kadr do miniatury i zmrużone oko — postać nie może „wisieć” przed tłem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `natronrenderer` · danaco-id-1123 · plik `references/keying-zielonego-tla.md`
