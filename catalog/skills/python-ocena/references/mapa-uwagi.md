---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/mapa-uwagi.md
temat: "Mapa uwagi widza UNISAL: jak ją czytać, miary na elemencie, porównanie wariantów, wybór miejsca na nagłówek w obrazie z pomiarem kontrastu napisu"
---
# Mapa uwagi widza

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy obraz albo zrzut ma prowadzić wzrok do nagłówka lub przycisku (baner, hero, plakat, okładka) i gdy trzeba wskazać w obrazie z generatora miejsce na napis.

## Co mapa mówi, a czego nie

UNISAL przewiduje, gdzie pada wzrok w pierwszych sekundach: kontrast, twarze, tekst, środek kadru. Mapa ma wymiary wejścia, w skali szarości (jasne: duża uwaga). Wynik jest model
statystycznym, uczonym na zdjęciach: **dla fotografii i banerów jest wskazówką, dla interfejsów tylko wskaźnikiem względnym**. Nie mówi nic o tym, czy obraz jest dobry,
a „wzrok trafia w przycisk” nie oznacza, że ktoś go kliknie.

Technicznie: `run.py predictions_from_folder --folder_path KATALOG --is_video False` czyta `KATALOG/images` i pisze `KATALOG/saliency`; pierwsze uruchomienie procesu to ok. 6 s,
potem ułamek sekundy na obraz. Skrypty paczki same budują katalog tymczasowy i przetwarzają wiele obrazów jednym uruchomieniem (`ocena-ekranu.py`, `miejsce-na-tekst.py`).

## Miary na elemencie

Dla obrazu z ramkami (z `zrzut-ramki.mjs` albo ręcznie podanymi) `ocena-ekranu.py` podaje:

- `uwaga_naglowek`, `uwaga_cta`: stosunek średniej mapy w ramce do średniej mapy całego obrazu (1,0: tyle uwagi, ile przeciętny piksel; 3,0: trzykrotnie więcej);
- `skupienie_uwagi`: jaka część 10% najgorętszych pikseli leży w nagłówku albo przycisku (0–1).

Progi bezwzględne są niewiarygodne (pomiar: `references/ocena-ekranow.md`): pusta strona z jednym bladym napisem miała stosunek 12, a dobry cennik 2,5. Porównuj warianty
tej samej strony. Przykład czytania: wariant A `skupienie_uwagi` 0,19, wariant B 0,44, ten sam nagłówek i przycisk, inne kolory i rozmiar pisma: B prowadzi wzrok lepiej.
Szum pomiaru zmierzono na 9 zrzutach stron, każdy po ponownym zapisie w JPEG jakości 85 i po przesunięciu treści o 3 × 2 px: `skupienie_uwagi` zmieniło się najwyżej o 0,02
(90. percentyl 0,01), stosunek nagłówka o 0,22 (90. percentyl 0,18), a stosunek przycisku aż o 0,93 (90. percentyl 0,57), bo mała ramka mocno reaguje na każdą zmianę mapy.
Wniosek: różnicy `skupienie_uwagi` ufaj od 0,05, stosunkowi nagłówka od 0,5, a stosunek przycisku traktuj jak wskazówkę (ufaj różnicom od 1,0). Dane: `assets/kalibracja/szum-uwagi.tsv`.

## Gdzie położyć napis w obrazie z generatora

Generator zwykle zostawia wolne pole tylko wtedy, gdy opis kadru o nie prosi (`comfyui`, `references/prompty.md`), a i wtedy nie ma gwarancji. `miejsce-na-tekst.py` przesuwa po obrazie
okno o zadanych proporcjach i podaje trzy najspokojniejsze miejsca: niska mapa uwagi, mało krawędzi, stała jasność, z kontrastem białego i czarnego tekstu na medianie tła.

```bash
python-ocena $SKILL_DIR/scripts/miejsce-na-tekst.py obraz.png --okno 0.5,0.22 --ile 3 --rysuj podglad.png
```

Kolumny: `x`, `y`, `szer`, `wys`, `uwaga`, `krawedzie`, `odchylenie`, `kontrast_bialy`, `kontrast_czarny`, `wynik` (niżej lepiej), `najlepszy_tekst`. Okno nr 1 to rekomendacja; w `podglad.png`
są narysowane trzy ramki. Obejrzyj podgląd: miara nie wie, czy w oknie jest część twarzy albo ważnego przedmiotu, a tego w tekście generatora nie wolno zasłaniać.

### Pomiar: spokojne okno kontra zajęte

Na 16 zdjęciach (640 px) umieszczono napis „Zapytaj rano” w oknie 50% × 22% wskazanym jako najspokojniejsze i w oknie najbardziej zajętym, kolor napisu wybrany z dwóch (biały albo prawie czarny)
według kontrastu z medianą tła, i zmierzono gotowy obraz:

| Wskaźnik | okno najspokojniejsze | okno najbardziej zajęte |
|---|---:|---:|
| mediana kontrastu napisu z tłem | 12,2 | 5,9 |
| 10. percentyl kontrastu | 7,8 | 2,8 |
| napisy o kontraście poniżej 4,5 | 6% (1 z 16) | 25% (4 z 16) |
| napisy o kontraście poniżej 3,0 | 0% | 12,5% (2 z 16) |
| napisy z uwagą widza co najmniej dwukrotnie większą niż przeciętny piksel | 75% | 88% |

Dane: `assets/kalibracja/napis-na-zdjeciu.tsv`. Wnioski:

- Wybór miejsca zmienia **czytelność**: napis w oknie spokojnym prawie zawsze ma kontrast co najmniej 4,5, w zajętym jedna czwarta napisów nie ma.
- Napis na zdjęciu przyciąga wzrok w obu przypadkach (kontrastowe litery to krawędzie), więc „czy napis jest zauważony” nie rozstrzyga wyboru miejsca. Rozstrzyga kontrast i to, czy napis nie zasłania podmiotu.
- Gdy żadne okno nie daje kontrastu 4,5 w kolorze białym ani czarnym, nie dobieraj koloru „na siłę”: dołóż półprzezroczyste tło pod napis (`magick`) i zmierz kontrast ponownie albo
  poproś generator o wolne pole (kolejna próba na tym samym ziarnie).

## Przebieg dla banera

1. Wygeneruj kilka wariantów (`comfyui`, `sd-cpp`), odsiej techniczne wady (`ocena-obrazu.py`, `references/ocena-obrazow.md`).
2. Dla wybranych: `miejsce-na-tekst.py` z oknem na nagłówek; weź okno nr 1, o ile `kontrast_bialy` albo `kontrast_czarny` co najmniej 4,5.
3. Złóż baner (`magick` albo HTML), zmierz kontrast napisu w gotowej grafice (`kontrast-napisu.py` z ramką napisu).
4. Mapa uwagi gotowego banera: `uwaga_naglowek` powinna wynosić co najmniej 2 (napisy na zdjęciach miały co najmniej 2 w 75–88% przypadków), a `skupienie_uwagi` powinno wzrosnąć względem wariantu bez nagłówka o więcej niż 0,05.
5. Obejrzyj baner w pełnym rozmiarze i w miniaturze 320 px (pętla wzroku).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/mapa-uwagi.md`
