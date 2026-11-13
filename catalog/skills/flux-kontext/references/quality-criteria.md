---
skill: flux-kontext
danaco-id: danaco-id-0035
program: flux-kontext
plik: references/quality-criteria.md
temat: "Po czym poznać dobrą i słabą edycję: kolejność pytań przy oglądaniu, miary i progi, lista kontrolna przed oddaniem"
---

# Kryteria jakości edycji

## Kiedy czytać ten plik

Czytaj po każdej serii szkiców i przed oddaniem finału. Edycja nie ma wzorca „prawidłowego” obrazu; ma trzy własności do sprawdzenia: zmiana zaszła, reszta została, obraz jest czysty.

## Oko: kolejność pytań

Najpierw dwa obrazy obok siebie (`scripts/porownanie.sh` albo plansza z `scripts/warianty.sh`), potem każdy wariant osobno w pełnym rozmiarze (Read na PNG).

| # | Pytanie | Zły znak | Co zrobić |
|---|---|---|---|
| 1 | Czy zmiana, o którą poproszono, jest widoczna bez objaśnienia? | obraz wygląda jak oryginał albo zmiana jest ledwie zauważalna | mocniejsze słowa, guidance 3, rozbij zmianę |
| 2 | Czy to wciąż ten sam obraz (osoba, produkt, kadr, światło główne)? | inna twarz, inny przedmiot, przesunięty kadr | zdanie „zostaje” z konkretami, guidance 2, mniejsza zmiana |
| 3 | Czy zmiana ma ideę z karty zmiany? | poprawna, ale pospolita | wróć do koncepcji, nie poprawiaj słów |
| 4 | Czy nic nie zostało zniekształcone? | ręce, twarz, krawędzie obiektu, napisy, szkło i odbicia | inne ziarno; nie pomaga ani drugi przebieg, ani powiększenie |
| 5 | Czy światło i cień pasują do nowej sceny? | cień w stronę starego źródła, ciepłe odbicia w zimnej scenie | napisz jedno źródło światła w poleceniu |
| 6 | Czy krawędzie wokół zmienionego obszaru są czyste? | aureole, rozmyty ślad po poprzednim obiekcie | inne ziarno lub maska |
| 7 | Czy działa w miniaturze 20%? | zmiana zlewa się z resztą | silniejszy kontrast zmiany |

Kolejność ma znaczenie: pytania 1–3 rozstrzygają o koncepcji i nie da się ich naprawić ziarnem.

## Miary (`scripts/ocena-edycji.sh`)

| Kolumna | Znaczenie | Jak czytać |
|---|---|---|
| `zmienione%` | udział pikseli różnych o więcej niż 10% względem oryginału | zmiana lokalna (przedmiot, kolor obiektu): zwykle 10–40%; zmiana pory dnia lub stylu obejmuje cały kadr, wtedy liczba jest wysoka i nic nie mówi; porównuj warianty tego samego polecenia |
| `stale_zmienione%` | to samo w prostokącie, który miał zostać (`--stale`) | powyżej 5% model ruszył to, co miało zostać; wynik odpada, jeśli to jest tożsamość (twarz, produkt) |
| `ir` | ImageReward między wynikiem a opisem wyniku | ranking wariantów: różnica poniżej 0,15 nie rozstrzyga; poniżej −0,5 wynik nie przedstawia zamówionej sceny |
| `clip` | podobieństwo CLIP wyniku do opisu | poniżej 0,16 odpada, 0,16–0,22 niepewne, od 0,22 zgodny (progi `python-ocena`, `references/progi.md`) |

Opis do `ir` i `clip` opisuje obraz po edycji („a jar on a windowsill, blue evening outside”), nie rozkaz. Miary nie widzą idei ani tożsamości twarzy; oko decyduje, miara rozstrzyga remis
i pokazuje, że wariant ruszył resztę kadru, zanim to zauważysz w serii kilkunastu plików. Pomiary na wariantach rzeczywistej edycji: `references/example-time-of-day-change.md`.

## Progi „oddaj / popraw / wróć”

| Sytuacja | Decyzja |
|---|---|
| pytania 1–3 „tak”, 4–6 bez zarzutu, `stale_zmienione%` do 5% | oddaj |
| jedna wada z pytań 4–7 | jedna poprawka polecenia na tym samym ziarnie |
| pytanie 1, 2 lub 3 „nie” w dwóch kolejnych próbach | zła koncepcja lub zły program: koncepcja zmiany albo maska |
| `ir` poniżej −0,5 we wszystkich wariantach | polecenie nie opisuje sceny; przepisz je |

## Lista kontrolna przed oddaniem

- [ ] zmiana widoczna w minutę, jedna, ta zamówiona;
- [ ] twarz, produkt, kadr i napisy firmy bez zmian (oglądane osobno w pełnym rozmiarze);
- [ ] brak zniekształceń rąk, krawędzi, szkła, napisów;
- [ ] światło spójne z nową sceną;
- [ ] rozmiar i format zgodne ze zleceniem (edycja w 512 px nie jest plikiem do druku);
- [ ] karta zmiany: oryginał, polecenie, ziarno, parametry, oznaczenie „edycja, nie fotografia”, jeśli wynik wychodzi poza zespół.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `flux-kontext` · danaco-id-0035 · plik `references/quality-criteria.md`
