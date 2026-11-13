---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/common-agent-mistakes.md
temat: "Błędy typowe agenta przy maszynowej ocenie wyniku wizualnego: jedna liczba, zły próg dla populacji, miara bez oka, optymalizowanie pod miarę; każdy błąd z poprawką"
---
# Błędy typowe agenta przy ocenie

## Kiedy czytać ten plik

Sięgnij po ten plik przed pierwszym pomiarem w zadaniu i po każdym wyniku, który wydaje się dziwny. Każdy błąd ma objaw, przyczynę i poprawkę zmierzoną albo wynikającą z pomiaru.

## 1. Jedna liczba zamiast reguł na wady

**Błąd:** agent liczy jedną miarę (NIQE albo notę estetyki) i traktuje ją jako ocenę całości. Zmierzono: każda z miar stron osobno rozdziela dobre i słabe tylko częściowo
(AUC 0,55–0,96), bo każda słaba strona jest słaba inaczej. **Poprawka:** osobna reguła na każdą wadę i wszystkie naraz (`ocena-ekranu.py`, kolumna `uwagi`); dla obrazów reguła „dwie z trzech miar”.

## 2. Progi dla zdjęć na obrazach z generatora

**Błąd:** `ocena-obrazu.py` ma progi dla fotografii. Na 12 obrazach z `comfyui` (przykłady paczki, filmowy grain, miękkie światło) werdykt „dobry” dostał jeden, „uwaga” osiem, „odpada” trzy, w tym obraz z całym krzesłem
i miękkim światłem, który oko ocenia jako dobry (NIQE 6,9, MUSIQ 52,5, CLIP-IQA 0,49: grain i gładkie gradienty wyglądają dla tych miar jak wada). **Poprawka:** dla serii z generatora nie używaj progów zdjęć jako werdyktu;
rankinguj warianty w serii i porównuj zgodność z opisem (`references/ocena-obrazow.md`).

## 3. Model estetyki dla znaku i strony

**Błąd:** `ocena-estetyki` albo `laion_aes` jako sędzia logo lub układu strony. Zmierzono (`v25`, 1280 px): strona z kontrprzykładów `slaby-d` (blady tekst, 1,3 kontrastu) 4,09, a dobry cennik 3,50; znaki
Nexusa 4,2–4,5, a cienkie koła, które znikają w 16 px, 4,05. Model uczono na zdjęciach. **Poprawka:** strony ocenia `ocena-ekranu.py`, znaki `test-znaku.py`, a estetyka służy do rankingu zdjęć i obrazów tej samej klasy.

## 4. Porównywanie liczb z różnych rozmiarów i klas

**Błąd:** NIQE jednej sceny w 256 px (8,6), w 640 px (3,9) i po powiększeniu do 1280 px (5,7) to trzy różne liczby; agent porównuje je jak równe. **Poprawka:** ten sam rozmiar
(`ocena-obrazu.py` zmniejsza do 640 px) i ta sama klasa materiału.

## 5. Absolutne progi mapy uwagi

**Błąd:** „stosunek uwagi na przycisku 3, więc dobrze”. Pusta strona z jednym bladym napisem dostała stosunek 12 (średnia mapy bliska zera), a dobry cennik 2,5. **Poprawka:** miary uwagi tylko do porównania
dwóch wariantów tej samej strony, z progiem szumu (`skupienie_uwagi` ±0,05); `references/mapa-uwagi.md`.

## 6. Pomiar tylko szerokości 1280 px

**Błąd:** zrzut i miary na jednej szerokości. Zmierzono: „szablon AI” i wersja 1 strony z przykładu pętli nie miały uwag na 1280 px w kategorii przepełnienia, a na 390 px wystawały o 375 i 55 px.
**Poprawka:** zawsze 1280 i 390 px (`references/ocena-ekranow.md`).

## 7. Miara przeczy oku, a agent wierzy mierze

**Błąd:** `skupienie_uwagi` spadło po wprowadzeniu dużej cyfry jako bohatera strony; agent „naprawia” to, cofając dobry projekt. Przyczyna: miara liczyła `h1`, a bohaterem była cyfra. **Poprawka:**
wskaż cel (`--cel SELEKTOR`), a gdy po tym miara nadal przeczy oku, wygrywa oko; zapisz, że miara była tu zawodna.

## 8. Optymalizacja pod miarę

**Błąd:** „im wyższy kontrast, tym lepiej”. W przykładzie pętli wersja 1 miała `kontrast_p10` 11,84, a wersja 2, lepsza, 6,41: hierarchia powstała z przygaszonego tekstu pomocniczego.
Podobnie wysoka nota zgodności z opisem nie oznacza dobrego obrazu. **Poprawka:** progi są warunkiem koniecznym (od 4,5), nie celem do maksymalizacji; cel to kontrakt akceptacji i obejrzany wynik.

## 9. Pomiar zamiast oglądania

**Błąd:** werdykt „zalicza” bez obejrzenia pliku. Zmierzono, że miary przepuściły stronę z nazwą i podpisem stykającymi się w nagłówku na telefonie; widać to dopiero w zrzucie.
**Poprawka:** każdy finalista jest oglądany (Read na PNG) w pełnym rozmiarze i w miniaturze, z jednym zdaniem o tym, czego miary nie wykryły.

## 10. Zmiana wielu rzeczy naraz

**Błąd:** po trzech uwagach agent przepisuje stronę lub prompt od nowa. **Poprawka:** jedna wada, jedna zmiana, pomiar; dwie iteracje bez poprawy to powrót do koncepcji (`references/evaluation-workflow.md`, krok 7).

## 11. Progi dobrane po zobaczeniu wyniku

**Błąd:** próg obniżany, bo „wszystkie warianty odpadły”. **Poprawka:** kontrakt akceptacji przed pierwszym wariantem; gdy wszystkie odpadły, zmieniasz materiał (opis generatora, CSS), nie próg.

## 12. Kolor marki zaufany generatorowi i pamięci

**Błąd:** `#754DF7` w prompcie generatora albo „mniej więcej ten fiolet” w CSS. **Poprawka:** kolor marki z obszaru nakładanego w `magick` albo z tokenu, a zgodność sprawdza `kolor-marki.py`
(ΔE do 2 zgodny; kompresja JPEG, WebP i AVIF zmienia kolor pola do 1,5, a nieprzeliczony profil Display P3 o 14–22).

## 13. Palety kodowane samym odcieniem

**Błąd:** wykres w standardowej palecie (tab10, Set1, Dark2) albo czerwień i zieleń jako „dobrze” i „źle”. Zmierzono: po symulacji daltonizmu najmniejsze ΔE w najgorszym widzeniu to 1,2 (tab10), 3,3 (Dark2), 4,0 (Set1) i 4,6 (czerwień i zieleń),
wobec 10,9 dla palety Okabe-Ito. **Poprawka:** `paleta-cvd.py`, etykiety przy elementach, druga cecha (kształt, wzór).

## 14. Opisy po polsku i długie prompty w CLIP i ImageReward

**Błąd:** pełny prompt generatora jako opis zgodności. ImageReward czyta ok. 35 tokenów, CLIP 77; reszta jest ucinana, a opis o kadrze i nastroju obniża wynik. **Poprawka:** jedno krótkie zdanie po angielsku
o podmiocie i miejscu (zmierzone wyniki: `references/ocena-obrazow.md`).

## 15. Kilka ciężkich modeli naraz

**Błąd:** ImageReward, HPS, LAION i serwer generowania jednocześnie. **Poprawka:** jedna rodzina modeli naraz; `zgodnosc.py` ładuje po kolei i zwalnia pamięć.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/common-agent-mistakes.md`
