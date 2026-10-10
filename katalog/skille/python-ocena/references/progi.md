---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/progi.md
temat: "Tabela progów liczbowych dla wszystkich miar paczki: wartość, kierunek, źródło pomiaru, co przepuszcza i co odrzuca"
---
# Progi liczbowe

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz liczby do kontraktu akceptacji albo chcesz wiedzieć, skąd wzięła się liczba w wyniku skryptu. Metoda pomiaru i ograniczenia: `references/kalibracja.md`.
Wszystkie progi są do użycia z uwagą na populację: zdjęcia do 640 px, strony w 1280 i 390 px, znaki od 512 px.

## Zdjęcia i obrazy (dłuższy bok do 640 px)

Pomiar: 60 zdjęć i 360 ich pogorszeń (rozmycie 2 i 5 px, szum, JPEG jakość 8, powiększenie ze zmniejszenia 5×, płaski kontrast). Próg przepuszcza 90% dobrych zdjęć.

| Miara | Kierunek | Próg | Odrzuca (z 60 pogorszeń każdego rodzaju) |
|---|---|---|---|
| NIQE | niżej lepiej | 6,6 | rozmycia 100%, powiększenie 100%, szum 100%, JPEG 78%, płaski kontrast 20% |
| BRISQUE | niżej lepiej | 44,5 | rozmycia 98–100%, powiększenie 100%, szum 98%, JPEG 93%, płaski 30% |
| MUSIQ | wyżej lepiej | 54 | rozmycia 100%, powiększenie 100%, szum 87%, JPEG 88%, płaski 28% |
| CLIP-IQA | wyżej lepiej | 0,54 | rozmycia 97–98%, powiększenie 98%, szum 77%, JPEG 98%, płaski 62% |
| LAION aesthetic | wyżej lepiej | 4,96 | rozmycie 5 px 100%, rozmycie 2 px 80%, szum 40%, JPEG 72%, płaski 48% |
| `v25` (Aesthetic Predictor V2.5) | wyżej lepiej | 5,40 | szum 97%, JPEG 90%, rozmycie 5 px 90%, powiększenie 48%, rozmycie 2 px 32%, płaski 20% |
| rozstęp jasności (99. minus 1. percentyl) | wyżej lepiej | 0,38 | płaski kontrast: dobre zdjęcia 0,47–0,98, płaskie 0,14–0,29 |

**Werdykt `ocena-obrazu.py`**: liczba miar spośród NIQE, MUSIQ i CLIP-IQA gorszych od progu. Zero: dobry. Jedna: uwaga. Co najmniej dwie albo rozstęp poniżej 0,38: odpada.
Reguła „dwie z trzech” odrzuciła 100% rozmyć i powiększeń, 95% zaszumionych i 95% JPEG-ów jakości 8 (płaski kontrast 32%, resztę łapie rozstęp jasności), a przepuściła 97% dobrych zdjęć (3% błędnych odrzuceń).
Kolejność wykrywania słabości przez miary: rozmycie i powiększenie wykrywają wszystkie; szum i JPEG najlepiej CLIP-IQA i NIQE; płaski kontrast wyłącznie rozstęp jasności.

## Obrazy z generatora

Pomiar orientacyjny: 10 obrazów z Z-Image Turbo (576 × 320; 8 z przykładów paczki `comfyui`, w tym pary tego samego ziarna z różnym opisem, oraz 2 własne w 576 × 320 i 384 × 224, 8 kroków),
ocenionych progami zdjęć z tabeli powyżej (`assets/kalibracja/generowane.tsv`). Wynik: **1 obraz „dobry”, 5 „uwaga”, 4 „odpada”**. Jedyny „dobry” to obraz, który **nie przedstawia zamówionej sceny**
(ImageReward −1,59, CLIP 0,156); obrazy z dobrą kompozycją, krzesłem w całości i miękkim światłem dostały „uwaga” albo „odpada” (własny obraz 384 × 224: NIQE 9,07, CLIP-IQA 0,45).
Przyczyna: grain filmowy i gładkie gradienty wyglądają dla NIQE, MUSIQ i CLIP-IQA jak wada, a tych miar uczono na zdjęciach z aparatu. Wniosek: **dla obrazów z generatora progi zdjęć nie są werdyktem**.
Zgodność z opisem działa za to tak samo jak dla zdjęć: 9 z 10 obrazów ma ImageReward od 0,69 do 1,52 i CLIP od 0,25 do 0,29, a obraz spoza zamówienia ma najniższe wyniki w serii (ImageReward −1,59 w strefie niepewnej, CLIP 0,156 poniżej progu 0,16).
Próba zbudowania zbioru słabych generacji (opisy ogólnikowe, tłok, kadr zbyt ciasny, 2 kroki zamiast 8) nie została dokończona: generowanie na procesorze przy obciążonym serwerze trwało ponad 30 minut na obraz.
Dlatego dla generatora paczka nie podaje progów bezwzględnych, tylko ranking w serii (`scripts/rankinguj-warianty.py`) i procedurę własnej kalibracji (`references/kalibracja.md`).

## Zgodność obrazu z opisem

Pomiar: 60 zdjęć, każde z własnym opisem `opis_ai` (3–6 słów, po angielsku) i z opisem innego zdjęcia; ten sam obraz z trafnym i nietrafnym opisem: ImageReward 58 z 60 par wskazało trafny,
HPSv2.1 59 z 60, CLIP ViT-L/14 57 z 60. AUC: ImageReward 0,976, HPSv2.1 0,966, CLIP 0,957.

| Miara | Zgodny (mediana trafnych) | Strefa niepewna | Niezgodny (90–95% nietrafnych) |
|---|---|---|---|
| ImageReward | powyżej 0 | −2,0 do 0 | poniżej −2,0 (p95 nietrafnych −1,98; p5 trafnych −1,89) |
| HPSv2.1 | co najmniej 0,23 | 0,18–0,23 | poniżej 0,18 (p90 nietrafnych 0,184; p10 trafnych 0,18) |
| CLIP ViT-L/14, cosinus | co najmniej 0,22 | 0,16–0,22 | poniżej 0,16 (p90 nietrafnych 0,16; p10 trafnych 0,16) |

Do rankingu wariantów jednego opisu liczy się różnica wyników w serii, nie próg bezwzględny. Opis krótki, po angielsku: ImageReward czyta 35 tokenów, CLIP 77.

## Ekrany (zrzut pierwszego ekranu, 1280 i 390 px)

Pomiar: 7 stron dobrych i 4 kontrprzykłady w dwóch szerokościach (`references/ocena-ekranow.md`).

| Reguła | Miara | Próg |
|---|---|---|
| kontrast | `kontrast_p10` | poniżej 3,0 odpada; 3,0–4,5 sprawdź w DOM; od 4,5 dobry |
| kolory | `kolory_akcentu` | od 3 uwaga (dobre strony 0–1) |
| przyciski (landing) | wypełnione przyciski w pierwszym ekranie | od 4 uwaga (dobre 0–2) |
| hierarchia | `skala_pisma` | poniżej 1,6 zawsze; landing na 1280 px poniżej 3,0 |
| pustka | `oddech` | powyżej 0,85 (dobre 0,26–0,75) |
| przepełnienie | `przepelnienie_px` | powyżej 0 |

Uwaga widza (`uwaga_*`, `skupienie_uwagi`): bez progów bezwzględnych; różnicy `skupienie_uwagi` ufaj od 0,05, stosunkowi nagłówka od 0,5, stosunkowi przycisku od 1,0 (szum zmierzony po JPEG 85 i przesunięciu 3 × 2 px).

## Kolor

| Miara | Próg |
|---|---|
| ΔE2000 koloru marki w materiale | do 2 zgodny; 2–5 do sprawdzenia; powyżej 5 inny kolor |
| najmniejsze ΔE2000 w palecie po symulacji daltonizmu | od 10 dobre (Okabe-Ito: 10,9–12,6 w najgorszym widzeniu); 7–10 uwaga; poniżej 7 odpada |
| kontrast tekstu zwykłego (z DOM) | co najmniej 4,5; nagłówek od 24 px co najmniej 3,0 |
| kontrast napisu na zdjęciu (z pikseli, pismo od 24 px) | co najmniej 4,5 tekst zwykły, 3,0 nagłówek |

Dryf kompresji: dryf koloru pola jednolitego po JPEG, WebP i AVIF do 1,5; nieprzeliczony profil Display P3 daje 14–22.

## Znak

| Miara | Próg |
|---|---|
| `iou_16` | co najmniej 0,80 |
| `zgubione_32` | 0 |
| `kontrast` | co najmniej 3,0 |
| `elementy` | najwyżej 6 |
| `kolory` | powyżej 4: potrzebna wersja jednobarwna |
| kreska znaku z linii | co najmniej 1/8 szerokości dla 16 px, 1/12 dla 32 px |

## Regresja wizualna

| Zmienione piksele (różnica kanału powyżej 24) | Werdykt |
|---|---|
| 0 | identyczne |
| poniżej 0,2% | drobna |
| 0,2–5% | wyraźna |
| od 5% | układ |

SSIMULACRA 2 nie rozróżnia zmian drobnych od układu na zrzutach stron (68 dla zmiany koloru jednego linku, minus 162 dla przesunięcia o 24 px).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/progi.md`
