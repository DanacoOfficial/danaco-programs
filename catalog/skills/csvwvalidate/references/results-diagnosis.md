---
skill: csvwvalidate
danaco-id: danaco-id-0124
program: csvwvalidate
plik: references/results-diagnosis.md
temat: "Komunikaty csvwvalidate, kody wyjścia, przypadki, które przechodzą mimo błędów, i sposób raportowania"
---

# Diagnoza wyników csvwvalidate

## Kiedy czytać ten plik

Czytaj go, gdy `csvwvalidate` zwraca `FAIL`, gdy wynik `OK` budzi wątpliwość (dane wyglądają na złe)
albo gdy trzeba opisać klientowi, który wiersz i która reguła zawiodły. Zapisy sprawdzono na serwerze
(csvw 4.1.0) na zbiorze z regułami `minimum`, `maximum`, `format`, `minLength`, `maxLength`, `required`,
`primaryKey` i `foreignKeys`.

## Komunikaty i kody

| Sytuacja | Komunikat z `-v` | Kod |
|---|---|---|
| wartość poza zakresem | `Invalid column value: 1500 …; value must be <= 1000` | 1 |
| wartość niezgodna ze wzorcem `format` napisu | `Invalid column value: ab123 …; invalid lexical value for string: ab123` | 1 |
| napis krótszy niż `minLength` (dłuższy niż `maxLength`) | `Invalid column value: a …; value must have at least length 2` | 1 |
| data niezgodna z `format` | `Invalid column value: 02.01.2026 …` (bez dopisku o przyczynie) | 1 |
| tekst w kolumnie liczbowej | `Invalid column value: abc …; invalid lexical value for decimal: abc` | 1 |
| pusta komórka w kolumnie `required` | `required column value is missing` | 1 |
| kolumna w pliku, której nie opisano | `Column number mismatch` i `Unspecified column "extra" in table a.csv` | 1 |
| brak w pliku kolumny oznaczonej `required` | `a.csv is missing required columns {'nazwa'}` | 1 |
| nagłówek o innej nazwie niż w metadanych | `Unspecified column "ident" in table a.csv` | 1 |
| powtórzony klucz główny | `a.csv:3 duplicate primary key: 1` | 2 |
| klucz obcy bez wiersza w tabeli docelowej | `zamowienia.csv:2 Key 7 not found in table klienci.csv` | 2 |
| brak pliku CSV wskazanego w `url` | ślad stosu i `FileNotFoundError: … 'brak.csv'` | 1 |
| brak pliku metadanych | ślad stosu i `FileNotFoundError: … 'nie-ma.json'` | 1 |
| niedomknięty cudzysłów w CSV | ślad stosu i `_csv.Error: unexpected end of data` | 1 |

Komunikaty o błędzie wartości zawierają wartość i opis typu, ale nie numer wiersza; numer podają tylko
błędy kluczy (`plik:wiersz`). Wiersz złej wartości znajdziesz, szukając tej wartości w pliku CSV.
Numeracja `plik:wiersz` uwzględnia wiersz nagłówka (pierwszy wiersz danych ma numer 2).

## Przypadki, w których wynik `OK` nie dowodzi poprawności

| Sytuacja | Zachowanie |
|---|---|
| plik z metadanymi nie jest poprawnym JSON (np. `{`) | traktowany jak plik CSV; wynik `OK`, kod 0 |
| podano sam plik CSV | sprawdzana jest tylko struktura; wynik `OK` |
| w pliku CSV jest mniej kolumn niż w metadanych, a brakująca kolumna nie jest `required` | wynik `OK` |
| metadane bez ograniczeń (szkic z `csvwdescribe`) | sprawdzane są tylko typy |

Przed uznaniem zbioru za zwalidowany sprawdź więc, że argumentem jest plik metadanych z
ograniczeniami, a nie CSV albo uszkodzony JSON.

## Raport skrócony

`bash "$SKILL_DIR/scripts/raport-bledow.sh" METADANE.json` uruchamia `csvwvalidate -v`, usuwa z komunikatów
opis `Datatype(…)`, zachowuje kod wyjścia i dopisuje wiersz `wynik:` z klasą błędu. Przykład wyniku:

```
FAIL
Invalid column value: 1500 ; value must be <= 1000
wynik: błąd wartości, struktury albo pliku (kod 1); sprawdź wiersze z numerem wiersza lub wartością
```

W raporcie dla klienta podawaj: plik, numer wiersza (dla kluczy) albo wartość (dla typów), regułę
(`maximum 1000`, `primaryKey id`, `foreignKey klient → klienci.id`) i liczbę zawodzących wierszy.

## Tryb `-l`

Opcja `-l` (`--lax`) dopuszcza puste wartości klucza obcego. Powtórzony klucz główny i klucz wskazujący
brakujący wiersz nadal kończą się kodem 2. Używaj jej tylko wtedy, gdy brak powiązania wynika z modelu
danych (zamówienie bez przypisanego klienta), a nie z braków w pliku.

## Typowy przebieg w skrypcie

1. `csvwvalidate zbior-metadata.json` — sam kod wyjścia jako kontrola (`|| exit`).
2. Przy kodzie różnym od zera ponowne uruchomienie przez `raport-bledow.sh`.
3. Przy kodzie 1 sprawdź kolejno: istnienie plików z `url`, zgodność nagłówka z nazwami kolumn,
   zakresy i wzorce; przy kodzie 2 sprawdź unikalność kluczy i istnienie wierszy docelowych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvwvalidate` · danaco-id-0124 · plik `references/results-diagnosis.md`
