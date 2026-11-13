---
skill: backstop
danaco-id: danaco-id-1004
program: backstop
plik: references/common-agent-mistakes.md
temat: "Czego agent nie robi albo robi źle przy regresji wizualnej, z poprawkami"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Przed oddaniem wyniku i za każdym razem, gdy kusi, żeby „uciszyć” czerwony test.

| Błąd | Skutek | Poprawka |
|---|---|---|
| Podnosi `misMatchThreshold`, żeby test przeszedł | kontrola przestaje łapać regresje, komponent z progiem 5 nie zobaczy zmiany promienia | obejrzeć różnicę; próg zmienia się dopiero po 3 przebiegach z udowodnionym szumem |
| Zatwierdza (`approve`) bez oglądania | błąd wchodzi do wzorca i od tej chwili jest „poprawny” | trójpanel (Read) przed każdym `approve` |
| `reference` zamiast `approve` | kasuje wzorce wszystkich scenariuszy | `approve --filter` albo `reference --filter -i` |
| Zrzut tylko całej strony | zmiana komponentu mieści się w progu (promień 6 na 10 px: strona zielona, sekcja czerwona) | scenariusz sekcji z progiem 0 dla każdego komponentu |
| Nie sprawdza stabilności | pierwszy fałszywy alarm uczy ignorować czerwień | `scripts/stabilnosc.sh` przed pierwszym wzorcem |
| Własny `onReadyScript` bez obsługi hover i klik | stan nie powstaje, zrzut jest zielony i bezwartościowy | hak z `assets/` albo wywołanie pomocnika; obejrzeć wzorzec stanu |
| Wzorzec z innego środowiska | różnice w całym tekście | wzorce i test w tym samym środowisku |
| Czyta kod wyjścia po potoku (`backstop test` z `tail` na końcu) | kontrola zielona przy czerwonym teście | `kontrola-backstop.sh` albo `$?` wprost |
| `report: ["browser"]` albo domyślny `init` | zawieszenie na serwerze bez ekranu | `["CI", "json"]`, `env -u DISPLAY` |
| `backstop init` w katalogu z configiem | nadpisuje istniejący `backstop.json` | generator w pustym katalogu |
| `removeSelectors` dla elementu zmiennego, który ma wysokość | zmienia wymiary strony i psuje układ | `hideSelectors` albo zamrożenie treści |
| Zatwierdza wzorzec z komunikatem 404 lub pustą stroną | kontrola chroni błąd | obejrzeć każdy wzorzec po pierwszym `reference` |
| Szerokości z głowy (320, 414, 1920, 2560) | zbędne zrzuty, wolny przebieg, brak pokrycia przełamań | szerokości z punktów przełamania CSS projektu |
| Raportuje „testy przeszły” bez liczb | niesprawdzalne | `zrzuty=N zgodne=M różne=K` i lista niepokrytych stanów |
| Używa backstopa do jednej strony w pętli pracy | wolno i bez pomiarów | `playwright` z `ocena-wizualna.mjs`, backstop przed scaleniem |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `backstop` · danaco-id-1004 · plik `references/common-agent-mistakes.md`
