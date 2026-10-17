---
skill: danaco-web-katalog
danaco-id: danaco-id-0099
program: danaco-web-katalog
plik: references/bledy-typowe-agenta.md
temat: "Błędy typowe agenta przy składaniu stron z gotowców Danaco: piętnaście przypadków z poprawkami, od wyboru po oddanie"
---

# Błędy typowe agenta

Kiedy czytać ten plik: przed wyborem gotowca i po pierwszym zrzucie. Każdy punkt to zachowanie obserwowane przy składaniu stron z
katalogu: objaw, przyczyna, poprawka.

| # | Błąd | Dlaczego szkodzi | Poprawka |
|---|---|---|---|
| 1 | `szukaj hero`, pierwszy wynik, bez oglądania | Kit domyślnie zwraca 20 pozycji w kolejności katalogu, nie dopasowania | arkusz kandydatów (`arkusz-kandydatow.py`), rubryka 0–2, trzech kandydatów |
| 2 | wyszukiwanie bez `--kolekcja`, wniosek „nie ma” | domyślnie przeszukiwany jest tylko Kit | `--kolekcja`, `--rodzaj blok` albo `szablon` |
| 3 | wynik tekstowy zamiast `--json` | opisy są skrócone, brak ścieżek i zrzutów | zawsze `--json` przy pracy agenta |
| 4 | preset po nazwie branży, motyw z pierwszej pozycji listy | wszystkie strony z presetu wyglądają tak samo | trzy motywy porównane na zrzutach, w tym jeden spoza listy presetu |
| 5 | oddany tekst domyślny: „Porozmawiajmy o Twoim projekcie” w piekarni | typ `home` bez sekcji dokłada generyczny blok | `replace: true` i własne sekcje, `--zakazane` w pomiarze |
| 6 | zmieniona tylko nazwa w `site.yaml` | w `content/` zostaje fikcyjna marka, adresy e-mail, domena w stopce | `podmien-marke.py`, potem `grep -ri` na `dist` |
| 7 | kolor marki wpisany do `--color-primary` bez sprawdzenia | akcent jako tekst linku ma 4,24:1 na kremowym tle motywu (próg 4,5:1) | `blok-marki.py --motyw`, który dobiera stopień skali z kontrolą na wszystkich tłach |
| 8 | edycja `kit/themes` albo `kit/sections` | Kit jest tylko do odczytu, zmiany znikają albo kończą się błędem zapisu | praca na kopii w projekcie |
| 9 | wklejony blok z kolekcji do witryny z Kitu | drugi system stylów: inne promienie, kolory, odstępy | przepisz na tokeny Kitu albo użyj sekcji Kitu |
| 10 | wymyślone liczby w sekcji statystyk („500+ klientów”) | niszczą wiarygodność, a klient to zauważy | tylko liczby z karty koncepcji; bez dowodu usuń sekcję |
| 11 | sekcja z przykładowymi `props` z katalogu (muzeum, kancelaria) w nowej witrynie | obca treść w produkcji | każde pole `props` zastąp własną treścią i sprawdź `grep` po fragmentach przykładu |
| 12 | `Placeholder` zostawiony jako „zdjęcie” | atrapa na pierwszym ekranie | wariant sekcji bez obrazu albo prawdziwe zdjęcie z `alt` |
| 13 | tryb ciemny niezmierzony | kontrast, obrazy i akcent w ciemnym trybie mają inne wartości | `kontrola-witryny.cjs --tryb dark` i zrzuty |
| 14 | zrzut szablonu z serwera deweloperskiego Next | wykresy puste, nakładki błędów | `next build` i `next start`, 9 s oczekiwania, `serwer.log` przy nieudanej odpowiedzi |
| 15 | deklaracja „gotowe” bez pomiaru i oglądania zrzutu | wady widoczne na zrzucie przechodzą dalej | kontrola po kroku 6 przepływu, raport z liczbami z uruchomienia |

## Przykład złe → dobre: strona główna piekarni

Złe (preset bez przeróbki): hero „Bistro sezonowe w Lublinie” z atrapą okna, sześć kart „Od czego zacząć” z identycznymi
strzałkami, w środku puste pole, CTA „Porozmawiajmy o Twoim projekcie”, nazwa „Bistro Sól” w stopce i w adresie e-mail.
Dobre (po przeróbce): jeden nagłówek w skali 7,8 × treść na 1280 px z jedną fazą w kolorze marki, trzy numerowane zasady, trzy kroki z
czasem, CTA „Zamów bochenek, a odłożymy go na piątek”, nazwa marki podmieniona wszędzie, kontrast ≥ 5,9:1. Przebieg:
`references/przyklad-piekarnia.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-web-katalog` · danaco-id-0099 · plik `references/bledy-typowe-agenta.md`
