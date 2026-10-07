---
skill: muzea-cc0
danaco-id: danaco-id-0583
program: muzea-cc0
plik: references/pomiary-i-wyniki-muzeow.md
temat: "muzea-cc0: pomiary wyszukiwania i pobierania w The Met, Art Institute of Chicago i Smithsonian, rozmiary plików, czasy, dobór fraz zapytań po angielsku"
---

# Pomiary i wyniki wyszukiwania w muzeach

**Kiedy czytać ten plik.** Sięgnij po niego, gdy oceniasz czas i wielkość wyniku, dobierasz frazę zapytania albo wybierasz muzeum do konkretnego typu materiału. Pomiary z 02.10.2026 oraz próby z rejestru z 01.10.2026.

## Wyniki pomiarów

| Polecenie | Czas | Wynik |
|---|---|---|
| `muzea-cc0 szukaj "botanical illustration" -z wszystkie -n 4` | 7,5 s | 12 obiektów z trzech muzeów; identyfikatory `met:…`, `aic:…`, `smithsonian:…` |
| `muzea-cc0 pobierz met:697703 aic:38927 smithsonian:… --szer 3000` | 3,6 s | 3 pliki |
| `muzea-cc0 szukaj "art nouveau poster" -z met -n 3` | poniżej 1 s | trzy trafienia z tytułem, autorem i rokiem |
| `muzea-cc0 szukaj "ornament" -z wszystkie -n 2` | — | po dwa trafienia z Met i AIC w jednym wywołaniu |
| `muzea-cc0 szukaj "art nouveau poster" -n 2` | — | po 2 pozycje z Met i z AIC, także z konta agent |

## Rozmiary pobranych plików

| Muzeum | Rozmiar pobrania | Uwaga |
|---|---|---|
| The Met | 2822×3650 px | oryginał z katalogu obrazów muzeum |
| Art Institute of Chicago | 1853×2250 px | tyle ma oryginał; pojedynczy plik około 2,6 MB |
| Smithsonian | 2000×1601 px | zależnie od obiektu |

- Pojedynczy obraz ma od kilkuset kilobajtów do kilkudziesięciu megabajtów.
- Przy pobieraniu wielu obiektów naraz pilnuj miejsca w katalogu projektu.
- Do publikacji w sieci zmniejsz pobrany oryginał (`magick -resize`) i skompresuj.

## Dobór frazy

- Zapytania pisz po angielsku i opisowo: `botanical illustration`, `art nouveau poster`, `japanese woodblock wave`.
- Szukaj nazwy motywu, techniki albo epoki, a nie nazwy nowoczesnego produktu.
- Dla znanego dzieła wpisz tytuł lub nazwisko autora.
- Gdy wyników jest za mało, zmień frazę na ogólniejszą.

## Które muzeum do czego

| Potrzeba | Muzeum |
|---|---|
| ornamenty, grafiki, projekty mebli i wzory | The Met (`-z met`) |
| odbitki japońskie, plakaty, grafika | Art Institute of Chicago (`-z aic`) |
| różnorodne zbiory, jeśli ma się klucz | Smithsonian (`-z smithsonian`) |
| pierwsze rozpoznanie tematu | wszystkie (`-z wszystkie`), z małym `-n` |

Domyślne `-z wszystkie` pyta trzy muzea po kolei, a Met pobiera każdy obiekt osobno; gdy liczy się czas, zawęź zapytanie do jednego muzeum (`-z aic`).

## Przykładowe wyniki

- Wyszukiwanie `japanese wave` w AIC dało trzy odbitki słynnego dzieła Hokusaia: `aic:77333`, `aic:89503`, `aic:24645`.
- Wyszukiwanie `art nouveau poster` w Met dało m.in. `met:392369`, projekt sofy w stylu art nouveau.
- Pobranie `met:436535` dało obraz „Wheat Field with Cypresses” Vincenta van Gogha wraz z plikiem `.json`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `muzea-cc0` · danaco-id-0583 · plik `references/pomiary-i-wyniki-muzeow.md`
