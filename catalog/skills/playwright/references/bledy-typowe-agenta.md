---
skill: playwright
danaco-id: danaco-id-1046
program: playwright
plik: references/bledy-typowe-agenta.md
temat: "Błędy typowe agenta przy ocenie wizualnej i e2e"
---

# Błędy typowe agenta przy ocenie wizualnej i E2E

## Kiedy czytać ten plik

Zanim oddasz stronę lub test; lista tego, czego agent zwykle nie robi i co robić zamiast.


| Błąd | Skutek | Zamiast tego |
|---|---|---|
| oddaje stronę bez jednego zrzutu | poziomy pasek na telefonie, obcięty tekst, pusta sekcja — nikt tego nie widział | zrzut w 375, 768 i 1280 po każdej zmianie, obejrzany przez Read |
| robi zrzut, ale go nie ogląda | pomiary zgłaszają zero błędów, a strona jest goła lub nijaka | po raporcie obejrzyj PNG i odpowiedz na osiem pytań (`petla-wzroku.md`) |
| uznaje „zero błędów” za sukces | spełnione minimum, brak jakości | pomiar to dolna granica; ostrzeżenia o hierarchii pisma oznaczają płaski projekt |
| sprawdza tylko szerokość 1280 | układ rozsypuje się na telefonie | 375 jest pierwszym zrzutem do oglądania |
| poprawia kilka rzeczy naraz | nie wiadomo, co pomogło, co zepsuło | jedna zmiana na obrót, porównanie z poprzednim zrzutem |
| czeka `waitForTimeout` przed zrzutem | zrzut losowo przed załadowaniem czcionek lub danych | `await page.evaluate(() => document.fonts.ready)`, `networkidle`, asercja na element końcowy |
| `outline: none` bez zamiennika | fokus niewidoczny, test klawiaturą czerwony | `:focus-visible` z obrysem 2 px |
| kontrast „na oko” | szary tekst 2,8:1 wygląda dla autora dobrze | próg 4,5:1 z pomiaru; tło z gradientu mierz próbkowaniem pikseli zrzutu |
| zatwierdza wzorzec hurtem po każdej różnicy | regresja przestaje cokolwiek chronić | `roznica-*.png` oglądasz, zatwierdzasz świadomie jedną zmianę |
| test e2e tylko ścieżki szczęśliwej | stan błędu i pusty wyglądają źle albo zawieszają stronę | mock 500, pusta lista, opóźnienie (`e2e-sciezki-krytyczne.md`) |
| `force: true`, `test.only`, `retries` zamiast naprawy | maskowanie usterki | napraw przyczynę; diagnoza w `diagnoza-i-stabilnosc.md` |
| wzorzec z jednego silnika dla wszystkich | fałszywe czerwone w WebKit | wzorzec per silnik (nazwa pliku ma silnik) |
| przeglądarka na porcie z puli zajętej lub bez zamknięcia | zwisające procesy na współdzielonym serwerze | port powyżej 20000, `trap … EXIT`, `workers: 2` |

## Dwa zdania do zapamiętania

Pomiar mówi, czego strona nie powinna robić; tylko oko mówi, czy robi to, co powinna. Raport maszynowy
bez obejrzanego zrzutu jest połową oceny.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `playwright` · danaco-id-1046 · plik `references/bledy-typowe-agenta.md`
