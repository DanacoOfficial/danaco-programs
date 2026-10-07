---
skill: muzea-cc0
danaco-id: danaco-id-0583
program: muzea-cc0
plik: references/prefiksy-metadane-i-pulapki.md
temat: "muzea-cc0: prefiksy identyfikatorów met aic smithsonian, plik JSON z metadanymi, opcja --szer, klucz Smithsonian i limit DEMO_KEY, łańcuch od wyszukania do publikacji"
---

# Prefiksy, metadane i pułapki muzea-cc0

**Kiedy czytać ten plik.** Sięgnij po niego, gdy `pobierz` kończy się dziwnym błędem, potrzebujesz podpisu pod grafiką z pliku `.json`, nie zmienia się wielkość pobranego pliku albo Smithsonian zwraca puste wyniki. Fakty z rejestru (zweryfikowano 2026-10-01) i z pomiarów 02.10.2026.

## Prefiksy identyfikatorów

| Prefiks | Muzeum | Przykład |
|---|---|---|
| `met:` | The Metropolitan Museum of Art | `met:436535` |
| `aic:` | Art Institute of Chicago | `aic:182672` |
| `smithsonian:` | Smithsonian | `smithsonian:…` |

- Wpisuj prefiks dokładnie w tej postaci, małymi literami.
- Polecenie `pobierz` przyjmuje mieszankę prefiksów w jednej liście, np. `muzea-cc0 pobierz met:200854 aic:840 -o materialy`.
- Nieznany prefiks nie daje czytelnego komunikatu: program traktuje go jako Smithsonian i kończy się błędem `HTTP 429` z `OVER_RATE_LIMIT`. Przy takim błędzie najpierw sprawdź pisownię prefiksu, a dopiero potem limity.
- Nieistniejący numer obiektu daje czytelny błąd z API muzeum, np. `Met: blad HTTP 404` z komunikatem `ObjectID not found`, i kod wyjścia 1.

## Plik z metadanymi

Obok obrazu program zapisuje plik `.json` z polami:

| Pole | Treść |
|---|---|
| `tytul` | tytuł dzieła |
| `autor` | autor, z zachowaniem zapisu w oryginalnym alfabecie |
| `data` | rok lub okres powstania |
| `strona` | adres obiektu w kolekcji muzeum |
| `zrodlo` | identyfikator z prefiksem |
| `licencja` | `CC0 (domena publiczna)` |
| `plik_zrodlowy` | adres pliku obrazu u źródła |

Znaki spoza alfabetu łacińskiego (np. japońskie imię Hokusaia) są zapisywane poprawnie. Z tego pliku zbudujesz podpis pod grafiką bez ręcznej korekty kodowania.

## Opcja --szer

- `--szer` jest parametrem zapytania do API muzeum; nie gwarantuje zmniejszenia pobranego pliku.
- W jednej z prób pobranie z `--szer 800` dało plik w oryginalnym rozmiarze.
- Sprawdź rzeczywisty rozmiar pobranego pliku i w razie potrzeby zmniejsz go osobnym krokiem (`magick -resize`).

## Smithsonian

- Bez własnego klucza program używa `DEMO_KEY` o niskim limicie. Przy częstych zapytaniach wskaż klucz zmienną `SMITHSONIAN_API_KEY`.
- Wyniki Smithsonian bywają puste: filtr przepuszcza tylko media oznaczone CC0, a takich jest mało. Pusty wynik może też oznaczać wyczerpany limit.
- Szukaj po angielsku i przejdź na Met lub AIC, gdy Smithsonian milczy.

## Łańcuch od wyszukania do publikacji

1. `muzea-cc0 szukaj "art nouveau poster" -z met -n 5` przegląda kandydatów.
2. `muzea-cc0 pobierz met:ID -o zrodlo` pobiera wybrany obiekt.
3. `magick zrodlo/met-ID.jpg -resize 1080x1080^ -gravity center -extent 1080x1080 kwadrat.jpg` kadruje obraz.
4. `caesiumclt` kompresuje wynik pod publikację.
5. Treść pliku `.json` trafia do dokumentacji projektu jako dowód źródła.

Do usunięcia dodatkowych metadanych przed dalszym użyciem służy `mat2`, a do stylizacji materiału archiwalnego `didder` lub `gmic`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `muzea-cc0` · danaco-id-0583 · plik `references/prefiksy-metadane-i-pulapki.md`
