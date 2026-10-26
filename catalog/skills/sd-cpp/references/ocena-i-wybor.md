---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/ocena-i-wybor.md
temat: "Pętla wzroku i pomiaru: jak oglądać wygenerowane obrazy, co mierzą skrypty, progi jakości, wybór wariantu, przejście do modelu docelowego i powiększenia"
---

# Ocena i wybór

## Kiedy czytać ten plik

Czytaj po każdej serii wariantów i przed oddaniem obrazu. Generator nie wie, co narysował: proces kończy się sukcesem także wtedy, gdy kubek ma dwa uszy, a hasło
na szyldzie to wymyślone litery. Ocena składa się z dwóch rzeczy, które się uzupełniają: oka (Ty oglądasz plik) i miar (skrypt liczy to, czego oko nie widzi
w serii kilkunastu obrazów).

## Pętla wzroku

1. Po serii otwórz planszę (`plansza.png`) narzędziem Read: cztery kierunki w wierszach, ziarna w kolumnach. Odpowiedz sobie na pytanie „która idea?”, nie „który
   ładniejszy”.
2. Wybrane obrazy otwórz osobno, każdy w pełnym rozmiarze. Plansza zmniejsza detale i chowa błędy geometrii.
3. Odpowiedz na pytania z listy niżej, na piśmie, w kolejności. Kolejność ma znaczenie: pierwsze trzy pytania decydują o koncepcji i nie da się ich naprawić
   promptem, ostatnie trzy to szczegóły.
4. Uruchom `scripts/ocena-wariantow.sh KATALOG` i porównaj liczby ze swoim wyborem. Rozbieżność jest informacją: sprawdź, co widzi miara, a Ty nie.
5. Zdecyduj: oddaj, popraw jedną rzecz na tym samym ziarnie albo wróć do koncepcji (dwie nieudane próby oznaczają błąd w koncepcji lub kadrze, nie w słowach).

## Lista pytań przy oglądaniu

| # | Pytanie | Zły znak | Co zrobić |
|---|---|---|---|
| 1 | Czy widać ideę z karty koncepcji bez objaśnienia? | obraz wygląda jak banał branży | wróć do koncepcji, nie poprawiaj słów |
| 2 | Czy podmiot jest cały i w umówionym miejscu kadru? | ucięty słoik, ręka, twarz | zdanie o kadrze, inne ziarno |
| 3 | Czy jest miejsce na tekst lub przycisk po właściwej stronie? | podmiot na całej szerokości | zdanie o wolnej przestrzeni, mierz `spokoj_L`/`spokoj_P` |
| 4 | Czy geometria jest poprawna? | dwa uchy, sześć palców, zrośnięte nogi, okna pod złym kątem | inne ziarno; `img2img` tego nie naprawia |
| 5 | Czy światło ma jedno źródło i spójny cień? | cienie w dwie strony | opisz jedno źródło i kierunek |
| 6 | Czy paleta pasuje do marki? | przypadkowe plamy koloru | nazwij paletę w prompcie albo skoryguj barwę w `magick` |
| 7 | Czy napisy są poprawne? | zmienione litery, wymyślone słowa | usuń napis z obrazu i dołóż go w `magick` |
| 8 | Czy działa w miniaturze 20%? | zlewa się w plamę | silniejszy kontrast podmiotu z tłem |
| 9 | Czy nie przypomina cudzego znanego dzieła, logo albo osoby? | rozpoznawalne cudze elementy | inne ziarno i prompt; nie publikuj |

Miniaturę zrobisz tak: `magick obraz.png -resize 20% -filter point -resize 500% mini.png`.

## Co mierzy `scripts/ocena-wariantow.sh`

| Kolumna | Znaczenie | Wartość podejrzana |
|---|---|---|
| `jasn`, `kontr` | średnia i rozrzut jasności | jasn poniżej 0,03 lub powyżej 0,97, kontr poniżej 0,02: kadr jednolity, błąd wykonania |
| `swiatla%`, `cienie%` | piksele obcięte do bieli lub czerni | powyżej 2%: werdykt UWAGA |
| `spokoj_L`, `spokoj_P` | energia detalu w lewym i prawym pasie (35% szerokości) | poniżej 1,5 gładkie tło pod tekst, powyżej 4 zajęte |
| `estetyka` | `ocena-estetyki` v25, skala ok. 1–10 | porównuj tylko warianty tej samej sceny i klasy |
| `werdykt` | OK, UWAGA, USZKODZONY | kod wyjścia 1 przy USZKODZONY |

Zmierzone na serii pasieki (Z-Image-Turbo, 512 × 288, 8 obrazów): gładka ściana pod nagłówek miała `spokoj_L` 0,4–0,5, zajęty blat stołu 6,6–8,8, niebo 2,4–3,1.
Miara wyłapała kierunek „cień lipy” bez miejsca na tekst, zanim zrobiło to oko.

Estetyka ma ograniczony zasięg. Rozstęp w serii wyniósł 4,9–5,8; model karze wady techniczne (rozmycie, szum), a nie brak idei. Wnioski:

- nota poniżej około 4,5 przy innych w okolicy 5,5 to sygnał, żeby przyjrzeć się obrazowi (w serii pasieki najniższy obraz miał dwa podobne ule zamiast jednego);
- różnica poniżej 0,3 nie rozstrzyga niczego;
- wysoka nota nie oznacza zgodności z briefem. Kolejność: najpierw oko (idea, kadr), potem miara, na końcu estetyka jako rozstrzygnięcie remisu;
- grafiki płaskie i logotypy dostają niskie noty z natury modelu: nie ocenia się nimi grafiki wektorowej.

## Wybór wariantu

Wybierasz w tej kolejności, a każdy krok odrzuca część obrazów:

1. odrzuć USZKODZONY i obrazy z błędem geometrii (pytanie 4);
2. odrzuć obrazy, w których nie widać idei (pytanie 1) albo brak miejsca na tekst (pytanie 3);
3. z reszty wybierz według pytań 5–8;
4. remis rozstrzygnij estetyką i miniaturą;
5. zapisz uzasadnienie jednym zdaniem w karcie koncepcji.

## Finał: model docelowy i powiększenie

Szkic wybiera ideę i kompozycję. Finał dodaje szczegół. Dwie drogi:

| Droga | Kiedy | Uwaga |
|---|---|---|
| ten sam model, większy rozmiar | model szybki wystarcza jakością | to samo ziarno w innym rozmiarze daje inną scenę; obejrzyj wynik od nowa |
| `--hires` albo ESRGAN na wybranym szkicu | kompozycja jest już dobra | kompozycja zostaje; wynik `--hires` w `references/powiekszanie.md` |
| model mocniejszy (Qwen-Image 2512 z Lightning) z tym samym promptem | finał z wieloma elementami lub napisem w scenie | inny model to inna scena: nowa pętla wzroku |

Zasada: po zmianie modelu, rozmiaru albo liczby kroków wracasz do pętli wzroku, bo to nowy obraz.

## Dokumentowanie wyniku

Do klienta idzie komplet: obraz, `receptury.tsv` albo metadane PNG (`scripts/parametry-png.sh`), karta koncepcji (`assets/karta-koncepcji.yaml`)
i adnotacja, że to wizualizacja wygenerowana. Dzięki temu wariant da się odtworzyć i poprawić.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/ocena-i-wybor.md`
