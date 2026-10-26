---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do pliku .penpot: koncepcja, siatka i tokeny, komponenty, ekran, eksport, ocena, przekazanie"
---

# Przepływ pracy: ekran w Penpocie

Kiedy czytać ten plik: na początku każdego zlecenia „zrób makietę”, „zaprojektuj ekran”, „przygotuj plik Penpot”.
Penpot daje coś, czego nie daje HTML: **plik, który projektant klienta otwiera i edytuje** (plansze, układy flex, tokeny,
komponenty, biblioteka). Dlatego liczy się struktura pliku, nie tylko obraz.

| # | Krok | Wynik | Kontrola |
|---|---|---|---|
| 0 | `wzorce-przegladaj arkusz -k interfejsy-aplikacji` (3 arkusze), 3 cechy i 3 banały | notatka | hook wymaga przeglądu przed pracą wizualną |
| 1 | koncepcja ekranu (`koncepcja-ekranu.md`) | karta: rdzeń, 3 idee, wybór, uzasadnienie | idea nazwana jednym zdaniem |
| 2 | instancja (`instancja-penpot.md`) | działający MCP | `execute_code` zwraca wynik |
| 3 | siatka i tokeny (`siatka-i-tokeny.md`) | zestaw tokenów i kolory biblioteki | każdy kolor ekranu ma token |
| 4 | komponenty i warianty (`komponenty-i-warianty.md`) | wzorce poza ekranem | instancje w tabeli, nie kopie |
| 5 | ekran w układach flex | plansza 1280 (i 390) | brak ręcznych `x/y` w układzie |
| 6 | eksport PNG i oglądanie (`ocena-i-eksport.md`) | `export_shape`, Read | osiem pytań, pomiar |
| 7 | poprawa jednej wady, powrót do 6 | najwyżej 3 iteracje | próg z listy kontrolnej |
| 8 | zapis `.penpot` i oddanie | plik w katalogu projektu | `eksport` przed `stop` |
| 9 | przekazanie do kodu (`przekazanie-do-kodu.md`) | tokeny dla `shadcn`/`tailwindcss` | tylko gdy zlecenie obejmuje kod |

## Decyzje na każdym etapie

- **Brak człowieka z projektem klienta:** stawiasz Penpota jednorazowo i oddajesz plik `.penpot`. Jest projekt klienta i jego
  przeglądarka: tunel SSH i wtyczka u niego (opis w `SKILL.md`), zmiany na nowej planszy.
- **Ekran ma być oglądany, nie edytowany** (podgląd, prototyp do kliknięcia): HTML z `tailwindcss` jest szybszy; Penpot wybierasz,
  gdy klient potrzebuje pliku do dalszej pracy.
- **Warianty kierunku:** trzy różne idee budujesz jako trzy plansze w jednym pliku (`Kierunek A/1280`), tokeny wspólne
  zestawy `kierunek-a`, `kierunek-b`; wybór po eksporcie i ocenie, niewybrane plansze usuwasz przed oddaniem.
- **Dane na ekranie:** realistyczne i z dziedziny zlecenia (sygnatury spraw, kwoty po polsku), nigdy tekst zastępczy i zmyślone
  metryki w kafelkach.
- **Skrypt, nie dziesięć wywołań:** cały ekran jako jeden plik `.js` uruchamiany `mcp-klient.py kod`, powtarzalny (czyści
  stronę, nie dubluje zestawów). Poprawka to edycja pliku i ponowne uruchomienie, nie łatanie planszy ręcznie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/przeplyw-pracy.md`
