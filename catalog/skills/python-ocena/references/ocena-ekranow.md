---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/ocena-ekranow.md
temat: "Maszynowa ocena zrzutu strony lub ekranu aplikacji: miary z progami zmierzonymi na wzorcach Nexusa i na kontrprzykładach, reguły na jedną wadę, rodzaje landing i aplikacja"
---
# Ocena ekranów i stron

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz zrzut strony, sekcji albo ekranu aplikacji i trzeba rozstrzygnąć, czy jest gotowy, który z wariantów wybrać
albo co poprawić w następnej iteracji. Oko decyduje o idei i charakterze; miary wyłapują wady, które oko przeoczy po dziesiątym podejściu:
tekst o kontraście 2:1, szósty przycisk o tej samej wadze, przepełnienie o 55 px na telefonie.

## Czego szukać: wady są różne, więc reguły są osobne

Jedna ocena „ładne/brzydkie” nie istnieje dla stron. Zmierzono 11 stron w dwóch szerokościach (1280 i 390 px): siedem dobrych (wzorce z paczki `tailwindcss`,
strona Nexus Home: `index` i `kontakt`) i cztery kontrprzykłady zbudowane celowo (domyślne pismo bez stylu, „szablon AI” z gradientem i trzema kartami,
sześć przycisków o równej wadze, blady tekst w bladym tle). Pojedyncza miara rzadko oddziela wszystkie słabe od wszystkich dobrych, bo każda słaba strona
jest słaba inaczej (`kalibruj-progi.py`, AUC: oddech 0,96, krawędzie 0,95, kontrast 0,75, liczba kolorów akcentu 0,55). Dlatego skrypt stosuje **osobną regułę
na każdą wadę** i zgłasza każdą, która zadziałała: strona przechodzi, gdy nie zadziałała żadna.

| Reguła (kolumna `uwagi`) | Miara | Próg | Co wychwyciła w pomiarze |
|---|---|---|---|
| `kontrast` | `kontrast_p10`: 10. percentyl kontrastu WCAG między tekstem a tłem po wszystkich blokach tekstu | poniżej 3,0 | szablon AI (2,1), sześć przycisków (2,0 i 2,9 na 390 px), blady tekst (1,3); dobre ≥ 5,0 poza formularzem na 390 px (4,06) |
| `kontrast-sprawdz-w-DOM` | to samo | 3,0–4,5 | formularz na 390 px (4,06): pomiar z pikseli zaniża mały tekst o 6–29%, potwierdź obliczeniem z DOM |
| `kolory` | `kolory_akcentu`: odcienie (co 30°) nasycone, zajmujące co najmniej 1,5% powierzchni | 3 lub więcej | szablon AI (4: fiolet, błękit, róż, żółć); dobre ≤ 1 |
| `przyciski` (tylko landing) | liczba wypełnionych przycisków i linków-przycisków w pierwszym ekranie | 4 lub więcej | sześć przycisków (6); dobre ≤ 2 |
| `hierarchia` | `skala_pisma`: największy rozmiar pisma do mediany rozmiaru tekstu głównego (ważonego długością tekstu) | poniżej 1,6; landing na 1280 px poniżej 3,0 | domyślne pismo (1,5), sześć przycisków (1,0), szablon AI (2,2), blady tekst (2,7); dobre landingi 3,5–14 |
| `pustka` | `oddech`: udział komórek 24 × 24 px bez treści | powyżej 0,85 | domyślne pismo (0,92), sześć przycisków (0,91), blady tekst (0,96); dobre 0,26–0,75 |
| `przepelnienie` | `przepelnienie_px`: szerokość ponad okno, poza przewijanymi kontenerami | powyżej 0 | szablon AI na 390 px (375 px), wersja 1 z przykładu pętli (55 px) |

Wynik pomiaru w całym zbiorze: wszystkie osiem zrzutów słabych (cztery strony w dwóch szerokościach) dostało co najmniej jedną uwagę, a dziesięć zrzutów dobrych
landingów (pięć stron w dwóch szerokościach) nie dostało żadnej. Zbiór jest mały: to dowód, że reguły działają na wadach, które naprawdę wyglądają jak błędy,
nie gwarancja dla każdej strony. Gdy projekt ma własny zbiór wzorców, skalibruj progi `kalibruj-progi.py` (rozdział „Własna kalibracja”).

## Rodzaj ekranu: landing albo aplikacja

`ocena-ekranu.py` ma `--rodzaj landing` (domyślny) i `--rodzaj aplikacja`.

- **landing** (strona, sekcja hero, cennik, baner): jedno zadanie ekranu, dlatego liczą się `przyciski`, a hierarchia pisma musi być wyraźna (3,0 na 1280 px).
- **aplikacja** (panel, formularz, tabela): wiele równorzędnych elementów, kilka przycisków jest normalne (panel zamówień: 5), a skala pisma jest płaska z natury
  (2,0). Zostają kontrast, kolory, pustka i przepełnienie.

Skala pisma na telefonie spada (stolarnia: 4,7 na 1280 i 2,2 na 390), dlatego reguła landingu wymagająca 3,0 działa tylko na 1280 px.

## Uwaga widza (UNISAL) tylko względnie

`uwaga_naglowek` i `uwaga_cta` to stosunek średniej mapy uwagi w ramce elementu do średniej całej mapy. `skupienie_uwagi` to udział 10% najgorętszych pikseli, które
leżą w nagłówku albo przycisku. **Nie ustawiaj progów bezwzględnych.** Zmierzono, że bezwzględnie te liczby mylą: pusta strona z jednym blado-szarym napisem dostała
stosunek 12 (średnia mapy bliska zeru), a dobry landing 2,5. Na telefonie `skupienie_uwagi` pustego wariantu wzrosło do 0,61, bo małe elementy wypełniają ekran.
Używaj ich tylko do porównania dwóch wariantów **tej samej strony tym samym zrzutem**: wariant, w którym `skupienie_uwagi` rośnie, a `uwaga_cta` nie spada, lepiej
prowadzi wzrok. Szczegóły i przykład na banerze: `references/mapa-uwagi.md`.

## Przebieg

```bash
node $SKILL_DIR/scripts/zrzut-ramki.mjs file:///ścieżka/strona.html zrzuty/strona-1280.png --szer 1280 --wys 800
node $SKILL_DIR/scripts/zrzut-ramki.mjs file:///ścieżka/strona.html zrzuty/strona-390.png --szer 390 --wys 844
python-ocena $SKILL_DIR/scripts/ocena-ekranu.py zrzuty/strona-1280.png zrzuty/strona-390.png | column -t -s$'\t'
```

- `zrzut-ramki.mjs` zapisuje PNG i obok niego `.json` z ramkami nagłówka, przycisku głównego i tekstów oraz rozmiarami pisma. `ocena-ekranu.py` czyta oba pliki;
  bez `.json` liczy tylko miary pikselowe (kolory, oddech, krawędzie).
- Mierz zawsze **pierwszy ekran** (`--wys` bez `--pelna`): tak widzi stronę człowiek przez pierwsze sekundy. Całą stronę (`--pelna`) mierz dopiero, gdy chodzi o rytm sekcji.
- Wiele zrzutów w jednym wywołaniu to jedno uruchomienie sieci uwagi (6 s), a nie osobne dla każdego.
- Kod wyjścia 1 oznacza, że któraś reguła zadziałała; w pętli poprawiaj tylko to, co wskazują `uwagi`, nie wszystko naraz.

## Pomiar kontrastu z pikseli a obliczenie z DOM

Zmierzono stronę z tekstem o znanych kolorach: pomiar z pikseli daje 74% wartości prawdziwej dla tekstu 12 px (3,36 wobec 4,54), 87% dla 14 px, 94% dla 16 px,
100% dla pisma pogrubionego i od 24 px; ciemny tekst 14 px na białym 73% (12,0 wobec 16,5), biały 14 px na niebieskim 71% (3,92 wobec 5,5). Wygładzanie krawędzi
liter miesza kolor tekstu z tłem. Dlatego poniżej 3,0 strona odpada bez dyskusji (nawet pełny pomiar nie dałby 4,5), a w przedziale 3,0–4,5 sprawdzasz DOM
(kontrast z `getComputedStyle`, `apca-kontrast`).

## Czego ta ocena nie widzi

Pętla wzroku (obejrzenie PNG) pozostaje obowiązkowa. W przykładzie pętli (`references/example-page-iteration.md`) miary przepuściły wariant 2 na telefonie,
a oko zobaczyło, że nazwa firmy i podpis w nagłówku stykają się bez odstępu: do poprawki jednej linii CSS. Miary nie ocenią idei, doboru kroju, ani tego, że
obraz jest wiarygodny. Idea jest warunkiem wstępnym: najpierw karta koncepcji (rdzeń, kilka idei w zdaniu, test koncepcji), potem wykonanie, dopiero potem pomiar.
Strona z doskonałymi miarami i bez idei jest nadal płaska.

## Własna kalibracja

Gdy klient ma wzorcowe strony (swoje poprzednie wdrożenia) i znane wady, zbierz po 8–10 zrzutów jednej i drugiej grupy, wygeneruj tabele i policz progi:

```bash
python-ocena $SKILL_DIR/scripts/ocena-ekranu.py dobre/*.png > dobre.tsv
python-ocena $SKILL_DIR/scripts/ocena-ekranu.py slabe/*.png > slabe.tsv
python-ocena $SKILL_DIR/scripts/kalibruj-progi.py dobre.tsv slabe.tsv --przepusc 0.9
```

Skrypt podaje dla każdej miary kierunek, AUC, próg przepuszczający 90% dobrych i udział odrzuconych słabych. Miary z AUC poniżej 0,7 nie nadają się na twardy próg.
Dane użyte do progów tej paczki: `assets/kalibracja/ekrany-1280.tsv` i `assets/kalibracja/ekrany-390.tsv`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/ocena-ekranow.md`
