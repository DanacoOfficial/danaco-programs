---
skill: python-ocena
danaco-id: danaco-id-0985
program: python-ocena
plik: references/evaluation-workflow.md
temat: "Przepływ pracy z maszynową oceną: kontrakt akceptacji przed wykonaniem, warianty, odsiew, miary specjalistyczne, oko, jedna poprawka na iterację, warunki stopu, wybór miar do materiału"
---
# Przepływ oceny

## Kiedy czytać ten plik

Sięgnij po ten plik na początku każdego zadania, w którym wynik wizualny ma przejść przez pomiar: obraz, baner, strona, ekran, znak, paleta. Opisuje kolejność kroków i decyzje na każdym z nich.

## Zasada: ocena służy iteracji, nie uzasadnianiu

Model Claude bez pomiaru zatrzymuje się na pierwszej wersji, która „wygląda w porządku”, albo poprawia na ślepo. Pomiar zamienia to w pętlę: wada ma liczbę, poprawka ma
efekt w tej liczbie, a próg mówi, kiedy skończyć. Dwie rzeczy pozostają poza pomiarem i należą do Ciebie: **idea** (czy wynik coś znaczy) i **oko** (czy obraz jest wiarygodny i bez błędów,
których miary nie znają: dodatkowy palec, krzywy napis, krzesło bez nogi).

## Krok 0: koncepcja i kontrakt akceptacji

1. **Koncepcja** (`myslenie-koncepcyjne`, karta koncepcji programu wykonawczego): rdzeń projektu, kilka idei w jednym zdaniu, test koncepcji. Bez tego pętla optymalizuje poprawny, płaski wynik.
2. **Kontrakt akceptacji**: zapisz przed pierwszym wariantem, w pliku roboczym, wiersze „miara, próg, skąd próg” dla materiału, który robisz. Wzór:

| Materiał | Miary i progi (źródło: `references/progi.md`) |
|---|---|
| zdjęcie, obraz z generatora | werdykt `ocena-obrazu.py` nie `odpada`; zgodność z opisem co najmniej w strefie „częściowa”; obejrzany w 100% i w miniaturze |
| baner z napisem | jak wyżej, plus kontrast napisu co najmniej 4,5 (`kontrast-napisu.py`), napis w oknie z `miejsce-na-tekst.py` |
| strona, sekcja | `ocena-ekranu.py` bez uwag w 1280 i 390 px, obejrzane zrzuty |
| ekran aplikacji | `ocena-ekranu.py --rodzaj aplikacja` bez uwag, obejrzane zrzuty |
| znak, ikona | `test-znaku.py` zalicza na jasnym i ciemnym tle, obejrzany w 16, 32 i 256 px |
| paleta niosąca informację | `paleta-cvd.py` kod 0, etykiety przy elementach, gdy któraś para ma poniżej 10 |
| zmiana w istniejącej stronie | `regresja-wizualna.py`: zmiana tylko w oczekiwanym miejscu |

## Krok 1: warianty

Liczba wariantów zależy od kosztu: obraz z generatora na procesorze kosztuje minuty, więc 4 kierunki × 2 ziarna (8 obrazów); strona lub sekcja kosztuje sekundy, więc 3 warianty o różnych ideach,
nie 3 warianty jednej. Warianty różnią się **ideą**; miary rozstrzygają tylko między tymi, które idea już uprawnia.

## Krok 2: odsiew tani

Cała seria jednym wywołaniem (modele wczytują się raz): `ocena-obrazu.py` dla obrazów, `ocena-ekranu.py` dla zrzutów. Wariant z werdyktem `odpada` albo z uwagami wypada. Jeśli odpadły
wszystkie warianty, nie zmieniaj progów: zmień zlecenie generatora albo CSS i powtórz (krok 5).

## Krok 3: zgodność z zamówieniem (obrazy)

`zgodnosc.py` z krótkim opisem po angielsku: czy obraz przedstawia to, co zamówiono. Ocalałe warianty z wynikiem w strefie „niezgodny” odpadają, resztę rangujesz po wyniku zgodności.
Zgodność z opisem nie jest zgodnością z ideą: opis podaje podmiot, idea mówi, co obraz znaczy.

## Krok 4: miary specjalistyczne

Po odsiewie, dla ocalałych: kolor marki (`kolor-marki.py`), odróżnialność palety (`paleta-cvd.py`), miejsce na napis (`miejsce-na-tekst.py`), mapa uwagi, test znaku, ranking estetyki (`ocena-estetyki`).

## Krok 5: poprawka jednej rzeczy

Skrypt wskazuje wadę (kolumna `uwagi`, werdykt, miara poniżej progu). Poprawiasz **jedną wadę** i mierzysz ponownie. Poprawianie wielu rzeczy naraz uniemożliwia ustalenie, co zadziałało.
Dla generatora: jedna zmiana w opisie na tym samym ziarnie (to samo ziarno w innym rozmiarze daje inną scenę, `comfyui`).

## Krok 6: oko

Obejrzyj finalistę jako plik obrazu (Read na PNG) w pełnym rozmiarze i w miniaturze 320 px, dla stron w obu szerokościach. Zapisz w jednym zdaniu, co widzisz i czego miary nie wykryły
(w przykładzie `references/example-page-iteration.md`: stykające się napisy w nagłówku). Obraz z generatora oglądaj pod kątem anatomii, kadru, napisów i artefaktów.

## Krok 7: koniec i zapis

Pętla kończy się, gdy **kontrakt jest spełniony** i oko nie wskazuje wad, albo gdy zadziałał warunek stopu:

| Warunek stopu | Działanie |
|---|---|
| dwie iteracje bez poprawy tej samej miary | wróć do koncepcji (krok 0), nie do ustawień |
| trzy iteracje w jednym kierunku | zatrzymaj, zmień kierunek na inny pod względem idei |
| miara poprawia się, a oko mówi „gorzej” | wygrywa oko; zapisz, że miara jest tu zawodna (np. „plaski” obraz o niskim kontraście zamierzonym) |
| wszystkie warianty poniżej progu, a próg wynika z pomiaru | nie obniżaj progu; zmień materiał |

Zapisz wynik: tabela pomiarów (TSV), zdanie o decyzji i kontrakt. Dla kolejnych zadań tego samego klienta zapisz też własne progi (`kalibruj-progi.py`, `references/kalibracja.md`).

## Wybór miar do materiału

| Materiał | Skrypty | Czego nie używać |
|---|---|---|
| zdjęcie, obraz z generatora | `ocena-obrazu.py`, `zgodnosc.py`, `ocena-estetyki` | progów dla zdjęć na obrazach z generatora |
| zrzut strony lub ekranu | `zrzut-ramki.mjs`, `ocena-ekranu.py`, `regresja-wizualna.py` | modeli estetyki (nie znają układu), bezwzględnych progów mapy uwagi |
| baner | `miejsce-na-tekst.py`, `kontrast-napisu.py`, mapa uwagi | `kolor-marki.py` na obrazie z generatora jako dowodu koloru |
| znak, ikona | `test-znaku.py`, `kolor-marki.py` | modeli estetyki (niskie noty prostych znaków) |
| wykres, paleta | `paleta-cvd.py`, `daltonizm.py` | samego koloru jako nośnika informacji |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-ocena` · danaco-id-0985 · plik `references/evaluation-workflow.md`
