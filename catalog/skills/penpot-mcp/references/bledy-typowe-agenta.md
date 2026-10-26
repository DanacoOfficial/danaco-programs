---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle w Penpocie przez MCP: złe i dobre przykłady, diagnoza objawów"
---

# Błędy typowe agenta w Penpocie

Kiedy czytać ten plik: gdy wynik jest poprawny technicznie, ale płaski, albo gdy coś w pliku nie działa.

## Błędy projektowe

| Błąd | Złe | Dobre |
|---|---|---|
| ekran bez idei | domyślny Inter, szarości, niebieski przycisk, tabela w karcie | koncepcja przed kształtami; para krojów z uzasadnieniem, jeden akcent z rolą (pilne) |
| kolory wpisane w kod | `fillColor: "#7C5CFF"` w trzydziestu miejscach | stała `T` i tokeny; zmiana palety to jedna linia i `applyToken` dla elementów motywu |
| ręczne `x/y` w układzie | pozycje liczone w głowie, przesuwają się przy zmianie tekstu | plansze flex, `gap` i `padding` z tokenów |
| kopie zamiast komponentów | pięć wierszy sklonowanych | `komponent.instance()` |
| tylko stan idealny | brak błędu, pusty, ładowania | wzorzec każdego stanu poza ekranem i w osobnych planszach |
| zmyślone dane | tekst zastępczy, „+12%” w kafelkach | dane z dziedziny: sygnatury, daty po polsku |
| nazwy domyślne | „Board”, „Rectangle 12” | role: „Menu”, „Tabela spraw” |
| puste pół ekranu | tabela u góry, reszta pusta (oddech wzoru 0,70 to dolna granica akceptowalności) | filtry, panel szczegółów, stan pusty; plansza dopasowana do treści |
| ekran tylko pulpitowy | jedna plansza 1280 | druga plansza 390 z jedną kolumną |

## Błędy procesowe

| Błąd | Skutek | Naprawa |
|---|---|---|
| zgłoszenie zmiany bez dowodu | plik się nie zmienił | sukces to wynik `execute_code` bez błędu plus obejrzany eksport |
| masowa zmiana bez próby na jednym elemencie | sto zepsutych kształtów | jeden element, `export_shape`, potem pętla |
| skrypt niepowtarzalny | „A set with the same name already exists” po poprawce | czyść stronę, szukaj zestawu po nazwie, usuwaj komponenty po `path` |
| `remove()` wzorca komponentu | biblioteka pusta, instancje osierocone | wzorce na planszy poza ekranem |
| `stop` przed eksportem | plik przepada (woluminy usunięte) | `eksport PLIK.penpot` przed `stop` |
| praca w cudzym projekcie na istniejących planszach | klient traci wersję | nowa plansza, nazwy semantyczne |

## Objaw, przyczyna, naprawa (instancja i połączenie)

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `No Penpot plugin instances are currently connected` | wtyczka nie połączona albo karta zamknięta | `penpot-jednorazowy.sh status`; plik `gotowe` w katalogu roboczym; restart `stop`/`start` |
| w konsoli przeglądarki błąd CORS na `manifest.json` | serwer wtyczki bez nagłówków CORS | użyj `serwer-wtyczki.py`, nie `http.server` |
| `short-name ... did not resolve` | podman bez rejestrów | nazwy obrazów z `docker.io/` (plik w `assets/`) |
| `admin-console ... manifest unknown` | wersja 2.17.0 nie ma obrazu | zależność usunięta w pliku z `assets/`; błąd w `compose.log` jest znany |
| `start` czeka na połączenie wtyczki i kończy błędem | port 4400 lub 4402 zajęty | poczekaj na zwolnienie; porty są zaszyte we wtyczce |
| `Value not valid` | zła sygnatura | `penpot_api_info` dla typu i składnika, potem `kod-plugin-api.md` |
| tekst w eksporcie w innym kroju niż zamówiony | nazwa kroju spoza biblioteki Penpota | sprawdź `penpot.fonts.findByName("Nazwa")` przed użyciem, kroje do wyboru: Source Serif 4, Inter, Fraunces, Newsreader, DM Sans, IBM Plex Sans (sprawdzone) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/bledy-typowe-agenta.md`
