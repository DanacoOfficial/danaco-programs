---
skill: quicktype
danaco-id: danaco-id-0843
program: quicktype
plik: references/pomiary.md
temat: "Pomiary: ile kodu generator zastępuje, ile błędów łapie i jak odtworzyć każdą liczbę"
---

# Pomiary: co generator zastępuje

Kiedy czytać ten plik: gdy raportujesz, ile pracy ręcznej i ryzyka zastąpiło narzędzie; gdy sprawdzasz, czy
liczby z paczki zgadzają się na twoim zadaniu; gdy dobierasz liczbę próbek albo opcje.

## Spis treści

1. Metoda i granice pomiaru
2. Ile kodu powstaje z ilu danych
3. Ile błędów łapie generator, a ile wnosi ślepe zaufanie
4. Języki docelowe obok siebie
5. Kod wygenerowany w potoku z kontrolą
6. Zmiana masowa po wygenerowaniu (ast-grep)
7. Siostrzane generatory: mnożnik wejścia na wyjście
8. Jak odtworzyć

## 1. Metoda i granice pomiaru

- **Dane**: `scripts/generuj-probki.py` zapisuje deterministyczne odpowiedzi API faktur (zmienność jak w
  prawdziwym API: pola opcjonalne i zerowalne, liczba raz całkowita, raz ułamkowa, wartości rzadkie,
  mapa o zmiennych kluczach). Próbki i sprawdzian pochodzą z różnych ziaren.
- **Sprawdzian**: 400 świeżych odpowiedzi (200 w pomiarze języków). Odpowiedź jest „odrzucona”, gdy
  konwerter wygenerowany z próbek rzuci wyjątek na poprawnych danych. To miara fałszywych alarmów, czyli
  tego, co w produkcji wygląda jak awaria.
- **Odpowiednik pracy ręcznej**: typy z jednej albo trzech odpowiedzi, czyli to, co agent pisze po obejrzeniu
  kilku plików. Nie mierzono czasu człowieka; liczby dotyczą wierszy i odrzuceń.
- **Granica**: dane są syntetyczne, a pomiar dotyczy jednego kontraktu. Zachowanie trzeba potwierdzić na
  własnych próbkach, a miary (odrzucenia, różnica schematów) uruchomić na zadaniu.
- Sprzęt: współdzielony serwer, polecenia z `nice -n 10`, do 4 wątków.

## 2. Ile kodu powstaje z ilu danych

Z 12 próbek (pliki zapisywane przez API, nie pisane) i pliku poprawek (14 wierszy) `zbuduj-typy.sh` zapisuje
w kilka sekund:

| Wynik | Wiersze |
|---|---|
| TypeScript z konwerterami (`faktura.gen.ts`) | 277 (w tym 48 wierszy samych interfejsów) |
| Zod | 70 |
| Go | 85 |
| Python | 244 |
| Rust (serde) | 119 |
| razem pięć języków | 795 |

W TypeScript 229 wierszy to walidacja w czasie działania (`Convert.toFaktura` rzuca wyjątek z nazwą
pola). Nikt nie pisze jej ręcznie do 34 pól w 6 typach, a bez niej `JSON.parse(...) as Faktura` niczego
nie sprawdza. Wejście człowieka to 14 wierszy poprawek (nazwy, wyliczenia, wzorce).

## 3. Ile błędów łapie generator, a ile wnosi ślepe zaufanie

Odrzucone z 400 świeżych odpowiedzi; 5 zestawów próbek na wiersz (średnia, min–max):

| Próbek | domyślne | `--no-enums` | schemat dopracowany |
|---|---|---|---|
| 1 | 399,0 (396–400) | 399,0 | brak |
| 3 | 290,2 (197–387) | 290,2 | brak |
| 12 | 53,6 (15–102) | 0,0 | 0,0 |
| 40 | 6,4 (0–15) | 0,0 | 0,0 |
| 100 | 0,4 (0–2) | 0,0 | 0,0 |

Jak to czytać:

- Typy z 1–3 próbek (to, co powstaje z oglądania kilku plików) odrzucają prawie wszystkie poprawne dane.
  Generator z **12** próbkami i `--no-enums` odrzuca zero.
- Domyślne wnioskowanie wyliczeń wnosi własny błąd: przy 12 próbkach 54 z 400 odrzuceń to wyłącznie
  rzadkie wartości statusu i kraju zapisane jako typ zamknięty. Maleje z liczbą próbek, ale nie znika.
- Schemat dopracowany poprawkami ma wyliczenia z dokumentacji (wszystkie wartości), więc rzadka
  wartość nie jest odrzucana.

Ta sama miara na schemacie dopracowanym uzupełnia `jsonschema` (wzorce, których kod nie egzekwuje):
0 z 200 świeżych odpowiedzi niezgodnych ze schematem; odpowiedź po zmianie dostawcy daje m.in. wiersze ze
ścieżką pola (`$.kwota_brutto type`, `$ additionalProperties`, `$.rabat_procent type`).

## 4. Języki docelowe obok siebie

Z tych samych 12 próbek i poprawek (czas obejmuje schemat surowy, poprawki i generację jednego języka):

| Język | Wiersze | Czas | Sprawdzenie |
|---|---|---|---|
| TypeScript | 277 | ok. 1,0 s | `tsc --noEmit` bez błędów; 200/200 świeżych przyjętych |
| Zod | 70 | ok. 1,1 s | `deno` z `npm:zod@3`: 200/200 świeżych przyjętych |
| Go | 85 | ok. 1,0 s | `go vet` bez błędów; 200/200 (Go nie wymaga pól) |
| Python | 244 | ok. 1,0 s | import i parsowanie: 200/200 |
| Rust | 119 | ok. 1,1 s | `cargo build --offline` (serde w pamięci konta): 200/200 |

Różnice, które liczą się przy wyborze: konwerter TypeScript i Python sprawdzają typy w czasie działania
(Python przez `assert`, który znika przy `python -O`), Go i Rust przyjmują odpowiedź, jeśli pola
pasują do typów (Go nie wymaga pól wymaganych), Zod pomija nieznane pola, konwerter TypeScript je
odrzuca (opcja `--runtime-typecheck-ignore-unknown-properties` zmienia to na tolerancję).

## 5. Kod wygenerowany w potoku z kontrolą

Projekt próbny (`scripts/projekt-z-wygenerowanym.sh`): model Pythona wygenerowany z 12 próbek
(246 wierszy), 13 wierszy rozliczeń napisanych ręcznie, 4 testy:

| Ustawienie kontroli | Pokrycie zmian | Mutanty zabite | Lint | Wynik |
|---|---|---|---|---|
| bez `ignoruj` | 66,3% (130/196) | 40,0% (18/45) | błąd w pliku wygenerowanym | BLAD |
| `ignoruj = ["*_gen.py"]`, słabe testy | 100,0% (9/9) | 85,7% (12/14) | czysto | OK, 2 mutanty do zabicia |
| `ignoruj`, dopisany przypadek zaokrąglenia | 100,0% (9/9) | 100,0% (14/14) | czysto | OK |

25 z 27 przeżytych mutantów bez `ignoruj` leżało w pliku wygenerowanym i nic nie mówiło o jakości
własnego kodu; pozostałe 2 dotyczyły rozliczeń. Z `ignoruj` kontrola mierzy wyłącznie to, co napisał człowiek, i wskazuje realną lukę
(zaokrąglenie do groszy).

## 6. Zmiana masowa po wygenerowaniu (ast-grep)

Drzewo próbne: 60 plików TypeScript, w każdym 4 funkcje z `JSON.parse(...) as Faktura` (jedna z nich przez
`as unknown as`), razem 240 miejsc. Reguły z `assets/ast-grep/`:

| Krok | Wynik |
|---|---|
| skan przed | 240 trafień |
| `ast-grep scan -U` | 0,06 s, wszystkie 240 zamienione na `Convert.toFaktura(tekst)` |
| skan po | 0 trafień |
| `tsc --noEmit` po | 0 błędów |

Ręczna edycja to 240 zmian w 60 plikach bez dowodu kompletności. Skan z liczbą trafień przed i po jest
tym dowodem; kompilator dopełnia go, wskazując przy małych projektach zbędny import (przykład w
`references/przyklady-wygenerowany-kod-w-potoku.md`).

## 7. Siostrzane generatory: mnożnik wejścia na wyjście

Jeden kontrakt faktur w czterech postaciach (`assets/kontrakt-faktur/`): OpenAPI 3.0 (143 wiersze), SQL
(33 wiersze schematu i 29 zapytań), Protobuf (70 wierszy), próbki JSON. `scripts/mnoznik-generatorow.sh`:

| Narzędzie | Wejście | Wyjście | Pliki | Czas | Mnożnik | Sprawdzenie |
|---|---|---|---|---|---|---|
| sqlc (SQLite, Go) | 72 | 325 | 3 | 0,2 s | 4,5 | `go vet` bez błędów |
| oapi-codegen (Go, strict) | 150 | 1263 | 1 | 0,1 s | 8,4 | modele, klient, serwer |
| openapi-generator (Python) | 143 | 4052 | 26 | 1–5 s | 28,3 | klient |
| openapi-generator (TypeScript, fetch) | 143 | 1332 | 12 | 1–4 s | 9,3 | `tsc` bez błędów |
| openapi-generator (Go) | 143 | 3567 | 13 | 1–4 s | 24,9 | klient |
| kiota (Python) | 143 | 701 | 11 | 1 s | 4,9 | klient z pakietami kiota |
| kiota (TypeScript) | 143 | 582 | 4 | 1 s | 4,1 | klient z pakietami kiota |
| buf (Protobuf, Python) | 74 | 54 | 1 | 0,2 s | 0,7 | wymaga pakietu protobuf |
| quicktype (TS, Go, Python) | 14 | 606 | 3 | 1–2 s | 43 | `tsc` bez błędów |

Wiersze wejścia liczone bez nagłówków i stopek paczki (komentarze `skill:`, `danaco-id:`, `plik:`, klucze `_skill` i `_stopka`). Czas to jedno uruchomienie po rozgrzaniu pamięci podręcznych; zależy od obciążenia serwera.

Uwagi: mnożnik quicktype liczy tylko wiersze poprawek, bo próbki zbiera API, a nie człowiek; porównuje się
więc ręczną pracę, nie rozmiar danych. Wynik `buf` w Pythonie to zserializowany deskryptor, więc krótszy
od wejścia nie znaczy „mniej pracy”. Liczba wierszy nie jest jakością: openapi-generator w Pythonie daje
26 plików wokół tego samego kontraktu, który kiota opisuje 11 plikami.

## 8. Jak odtworzyć

```bash
# pomiar 3: odrzucenia (ok. 1 minuta)
bash $SKILL_DIR/scripts/pomiar-zbioru.sh "$TMPDIR/pomiar-zbioru" $SKILL_DIR/assets/poprawki-faktura.json
# pomiar 2 i 4: języki
bash $SKILL_DIR/scripts/pomiar-jezykow.sh "$TMPDIR/pomiar-jezykow" $SKILL_DIR/assets/poprawki-faktura.json
# pomiar 5: kontrola
bash $SKILL_DIR/scripts/projekt-z-wygenerowanym.sh "$TMPDIR/projekt-kontrola" slaby
# pomiar 6: drzewo 60 plików z rzutowaniami (potem reguły z assets/ast-grep)
bash $SKILL_DIR/scripts/zbuduj-typy.sh -p probki -t Faktura -o drzewo/src -d $SKILL_DIR/assets/poprawki-faktura.json -l ts
bash $SKILL_DIR/scripts/drzewo-rzutowan.sh drzewo 60 4
# pomiar 7: siostrzane generatory
bash $SKILL_DIR/scripts/mnoznik-generatorow.sh "$TMPDIR/mnoznik"
```

Wiersze pomiaru 3 powstają z 5 ziaren; przy innej liczbie ziaren średnie się przesuną, ale kolejność
(ślepe zaufanie gorsze niż `--no-enums`, `--no-enums` równe schematowi dopracowanemu) pozostaje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `quicktype` · danaco-id-0843 · plik `references/pomiary.md`
