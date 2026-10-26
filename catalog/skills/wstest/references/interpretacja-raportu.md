---
skill: wstest
danaco-id: danaco-id-1283
program: wstest
plik: references/interpretacja-raportu.md
temat: "Interpretacja raportu Autobahn"
---

# Interpretacja raportu Autobahn

Kiedy czytać ten plik: po przebiegu `fuzzingclient`, gdy trzeba ocenić wyniki grup przypadków i zdecydować, które odstępstwa serwera są błędem.

## Wyniki przypadku

| Wynik | Znaczenie | Zaliczony |
|---|---|---|
| `OK` | zachowanie zgodne ze specyfikacją | tak |
| `NON-STRICT` | zachowanie dopuszczalne, ale mniej ścisłe niż zalecane | tak |
| `INFORMATIONAL` | przypadek opisowy, zależny od implementacji (np. czas zamknięcia) | tak |
| `UNIMPLEMENTED` | funkcja opcjonalna nieobsługiwana (kompresja) | tak |
| `FAILED` | naruszenie RFC 6455 | nie |

Raport HTML (`index.html`) pokazuje macierz kolorów; plik `index.json` zawiera te same dane dla skryptów, a `<agent>_case_<N>_<M>.json` pełny zapis ramek przypadku.

## Grupy przypadków

| Grupa | Zakres |
|---|---|
| 1 | ramki tekstowe i binarne różnych rozmiarów |
| 2 | ping i pong |
| 3 | zarezerwowane bity RSV |
| 4 | kody operacyjne (opcode) zarezerwowane |
| 5 | fragmentacja wiadomości |
| 6 | walidacja UTF-8 (także w kawałkach i w zamknięciu) |
| 7 | zamykanie połączenia i kody zamknięcia |
| 9 | wydajność i duże ładunki |
| 10 | automatyczna fragmentacja |
| 12, 13 | kompresja permessage-deflate |

## Pomiar odniesienia (11.10.2026)

Serwer Pythona `websockets` bez kompresji, grupy 1–7 i 10, 247 przypadków, 12,9 s: 232 OK, 11 NON-STRICT, 3 INFORMATIONAL, 1 FAILED. Niezaliczony 7.1.5 (zamknięcie z ramką kontrolną rozbitą na fragmenty). Serwer `echoserver` zestawu zalicza przypadki 1.1 i 6.1 w całości (11 z 11).

## Ocena

1. Zaakceptuj przebieg bez `FAILED`. Każdy `FAILED` zapisz razem z identyfikatorem i opisem przypadku z pliku JSON.
2. Porównuj liczby między wersjami serwera, nie pojedyncze kolory.
3. Przypadki `9.*` wykonuj osobno, bo ładunki do 16 MB obciążają serwer i trwają długo.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `wstest` · danaco-id-1283 · plik `references/interpretacja-raportu.md`
