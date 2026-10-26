---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/ocena-i-eksport.md
temat: "Eksport PNG z Penpota, oglądanie, pomiar python-ocena, osiem pytań, progi i lista kontrolna"
---

# Ocena wyniku

Kiedy czytać ten plik: po każdej budowie ekranu i przed oddaniem. Oko jest ostatecznym pomiarem: wymiary odczytane z API tuż po zmianie bywają przed
przeliczeniem układu (wysokość tabeli odczytana zaraz po budowie różniła się od wysokości po przeliczeniu), a eksport pokazuje stan faktyczny.

## Pętla

1. `mcp-klient.py URL eksport ID ekran.png` (ID planszy z `execute_code`; `page` eksportuje całą stronę). Eksport robi renderer Penpota, więc
   kroje i układy są takie, jakie zobaczy klient.
2. **Read na PNG.** Odpowiedz na osiem pytań: (1) co jest bohaterem ekranu i czy widać to w 2 sekundy; (2) ile jest poziomów hierarchii pisma (min. 3);
   (3) ile miejsc ma akcent (1–3); (4) czy odstępy mają rytm, czy grupy są oddzielone; (5) czy tekst jest czytelny w miniaturze; (6) czy ekran wygląda jak
   produkt tej dziedziny, a nie szablon; (7) czy dane są realistyczne; (8) czego brakuje (stany, filtry, akcja główna).
3. Pomiar: skrypt `ocena-ekranu.py` z paczki `python-ocena`, uruchamiany poleceniem `python-ocena ocena-ekranu.py --rodzaj aplikacja ekran.png` (reguły pikselowe: kolory akcentu, kontrast,
   oddech, krawędzie; bez pliku `.json` ramek nie liczy uwagi widza). Wzór: kolory akcentu 0, oddech 0,70, przepełnienie 0, uwagi „-”.
4. Popraw jedną wadę w pliku `.js`, uruchom ponownie, wróć do 1. Po trzech iteracjach bez poprawy wróć do koncepcji.

## Progi (ekran aplikacji, plansza 1280)

| Miara | Próg | Skąd |
|---|---|---|
| kontrast tekstu | co najmniej 4,5:1 (tekst ≤ 13 px: sprawdź APCA) | WCAG, `apca-kontrast` |
| akcent | 1–3 miejsca | metoda `shadcn` i wzory Nexusa |
| skala pisma | największe/podstawowe ≥ 2,4 | `siatka-i-tokeny.md` |
| oddech (udział pustego tła) | poniżej 0,85 (powyżej ekran jest pusty); wzór 0,70 | `ocena-ekranu.py` |
| przepełnienie | 0 px | `ocena-ekranu.py` |
| komponenty | każdy powtarzalny element jest instancją | przegląd warstw |
| tokeny | każdy kolor ekranu ma token lub kolor biblioteki | `execute_code`: zestawienie `fills` |

## Lista kontrolna przed oddaniem

- Koncepcja zapisana (karta, 5 wierszy); ekran ją realizuje, nie tylko poprawnie wygląda.
- Zestaw tokenów, kolory biblioteki, komponenty ze stanami; wzorce poza ekranem.
- Plansze nazwane rolami; brak „Rectangle 12”; brak ręcznych `x/y` w układach.
- Eksport PNG obejrzany; osiem pytań z odpowiedziami; pomiar bez uwag.
- Plik `.penpot` zapisany w katalogu projektu **przed** `stop`; otwarcie pliku sprawdzone odczytem archiwum (`files/<id>.json`).
- W raporcie: co zrobiono, co sprawdzono liczbą, czego plik nie ma.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/ocena-i-eksport.md`
