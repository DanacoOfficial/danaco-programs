---
skill: api-pl
danaco-id: danaco-id-0093
program: api-pl
plik: references/inpost-furgonetka-ceidg.md
temat: "Punkty InPost (filtry dosłowne, stronicowanie, najbliższe punkty), przesyłki ShipX, Furgonetka i CEIDG z tokenem"
---

# InPost, Furgonetka i CEIDG

## Kiedy czytać ten plik

Gdy szukasz punktów odbioru InPost, wynik „Znaleziono: 0” wydaje się podejrzany, potrzebujesz punktów
najbliżej adresu albo pracujesz z przesyłkami InPost, kontem Furgonetki lub wyszukiwaniem w CEIDG.

## Punkty InPost: filtry są dosłowne

Sprawdzone 10.10.2026:

| Wywołanie | Wynik |
|---|---|
| `api-pl inpost punkty --miasto Kraków --ile 2` | `Znaleziono: 778` i dwa wiersze |
| `api-pl inpost punkty --miasto Krakow` | `Znaleziono: 0`, kod 0 |
| `api-pl --json inpost punkty --kod 01-494` | `count` 14 |
| `api-pl inpost punkty --kod 01494` | także 14 (kod bez myślnika jest przyjmowany) |
| `api-pl --json inpost punkty --typ pop --miasto Kraków` | `count` 108 |

- Nazwa miasta musi mieć polskie znaki; `Warszawa` działa, bo ich nie ma, co myląco sugeruje, że zapis
  bez znaków jest bezpieczny.
- Zero wyników kończy się kodem 0 — to nie jest błąd składni ani dowód braku punktów w okolicy.
- `Znaleziono:` to liczba wszystkich dopasowań, `--ile` ogranicza tylko wypisane wiersze.
- Bez `--miasto` i `--kod` zapytanie obejmuje całą krajową bazę (ponad 32 tysiące punktów); zawsze filtruj.
- `--typ parcel_locker` (domyślnie) to paczkomaty, `--typ pop` — punkty obsługi w sklepach i kioskach.
- Odpowiedź `--json` jest stronicowana: klucze `href`, `count`, `page`, `per_page`, `total_pages`, `items`,
  `meta`; `items` nie zawiera wszystkich dopasowań naraz.

## Punkty najbliżej kodu pocztowego

`api-pl` nie liczy odległości. Publiczne API ShipX robi to parametrem `relative_post_code`:

```bash
curl -s "https://api-shipx-pl.easypack24.net/v1/points?relative_post_code=00-340&max_distance=1000&per_page=5" \
 | jq -r '.items[] | "\(.name)\t\(.distance) m\t\(.address.line1)"'
```

Do formularza zamówienia podawaj 3–5 najbliższych punktów z odległością, nie listę całego miasta.

## Przesyłki InPost i Furgonetka

```bash
api-pl inpost organizacje
api-pl inpost przesylka 123456789
api-pl inpost zapytanie GET "/v1/organizations/ORG_ID/shipments?status=delivered"
api-pl furgonetka konto
api-pl furgonetka zapytanie POST /packages --plik paczka.json
```

- Tokeny: `INPOST_TOKEN` (Manager Paczek klienta), `FURGONETKA_TOKEN` (OAuth2 aplikacji klienta). Na
  danaco-nexus nie są ustawione; bez nich program kończy się kodem 1 i komunikatem `Brak klucza: ustaw
  zmienną …`.
- `INPOST_URL=https://sandbox-api-shipx-pl.easypack24.net` przestawia na środowisko testowe ShipX. POST na
  produkcji tworzy realną przesyłkę i koszt — najpierw piaskownica.
- GET jest bezpieczny; POST, PUT i DELETE w `zapytanie` zmieniają stan konta przewoźnika. Przed wysłaniem
  pokaż użytkownikowi ciało żądania.
- `--plik` musi być poprawnym JSON (`jq . paczka.json` przed wysłaniem); błąd składni kończy się śladem
  stosu Pythona, nie błędem API.
- Te podpolecenia zawsze wypisują surowy JSON, niezależnie od `--json`.

## CEIDG

```bash
api-pl ceidg --nip 1234567890
api-pl ceidg --nazwa "Kowalski"
```

Wymaga `CEIDG_TOKEN` (bezpłatny token JWT z dane.biznes.gov.pl). Jednoosobowa działalność i wspólnicy spółki
cywilnej są w CEIDG, nie w KRS. Wynik zawiera dane osób fizycznych — pobieraj je w konkretnym celu i trzymaj
w katalogu projektu albo `$TMPDIR`, nie w `~`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `api-pl` · danaco-id-0093 · plik `references/inpost-furgonetka-ceidg.md`
