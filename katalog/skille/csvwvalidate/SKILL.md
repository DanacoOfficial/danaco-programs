---
name: csvwvalidate
description: "Waliduje pliki CSV względem metadanych CSVW (W3C CSV on the Web, csvw 4.1): typy i ograniczenia kolumn (minimum, format, required), unikalność klucza głównego, klucze obce między tabelami; wypisuje OK albo FAIL z kodem wyjścia 1 dla błędów wartości i 2 dla błędów kluczy, -v podaje wiersz i przyczynę, -l dopuszcza puste klucze obce. Sięgaj po ten skill, gdy zbiór CSV ma metadane CSVW, trzeba sprawdzić spójność kilku powiązanych plików CSV albo dać warunek w skrypcie lub CI. Walidację z czytelnym raportem i schematem Data Package robi frictionless."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0124
  program: csvwvalidate
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "csvw 4.1.0"
---

# csvwvalidate

Polecenie pakietu `csvw` 4.1.0 (środowisko `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`,
pakiet jest tam zależnością). Sprawdza dokładnie to, co zapisano w metadanych — szkic z
`csvwdescribe` bez dopisanych ograniczeń przepuści błędne wartości.

## Kiedy csvwvalidate, a kiedy inny program

- Zbiór z metadanymi CSVW, powiązane tabele z kluczami obcymi, kontrola w skrypcie: `csvwvalidate`.
- Raport błędów w tabeli lub JSON, reguły `pattern`, `enum`, polskie liczby z przecinkiem: `frictionless validate`.
- JSON zgodny ze schematem JSON Schema: `jsonschema`.

## Wynik i kody wyjścia

| Wynik | Kod | Znaczenie |
|---|---|---|
| `OK` | 0 | wszystkie tabele zgodne |
| `FAIL` | 1 | zła wartość (typ, `minimum`, format) |
| `FAIL` | 2 | błąd klucza: powtórzony klucz główny albo brak wartości wskazywanej kluczem obcym |

`-v` dopisuje przyczyny (`dup.csv:3 duplicate primary key: 1`, `Invalid column value: -5 … value must
be >= 0`), `-l` (lax) przepuszcza puste klucze obce. Argument to plik metadanych albo sam CSV (wtedy
sprawdzana jest tylko struktura).

## Przepisy

### Poprawny zbiór i zła wartość

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvwvalidate ludzie-metadata.json
printf 'id,imie,wiek,miasto\n4,Ewa,-5,Łódź\n' > ludzie.csv
csvwvalidate -v ludzie-metadata.json || echo "kod=$?"
# oczekiwane: OK
# oczekiwane: value must be >= 0
# oczekiwane: kod=1
```

### Klucz główny i klucz obcy

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvwvalidate sklep-metadata.json
printf 'id,klient,kwota\n10,1,5.00\n11,9,7.00\n' > zamowienia.csv
csvwvalidate -v sklep-metadata.json || echo "kod=$?"
printf 'id,imie,wiek,miasto\n1,Anna,31,Łódź\n1,Jan,25,Kraków\n' > ludzie.csv
csvwvalidate -v ludzie-metadata.json || echo "kod=$?"
# oczekiwane: OK
# oczekiwane: Key `9` not found in table ludzie.csv
# oczekiwane: duplicate primary key: 1
# oczekiwane: kod=2
```

### Pusty klucz obcy i tryb -l

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
printf 'id,klient,kwota\n10,1,5.00\n11,,7.00\n' > zamowienia.csv
csvwvalidate sklep-metadata.json || echo "kod=$?"
csvwvalidate -l sklep-metadata.json
# oczekiwane: kod=2
# oczekiwane: OK
```

### Skrócony raport błędów

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
printf 'id,imie,wiek,miasto\n4,Ewa,-5,Łódź\n' > ludzie.csv
bash "$SKILL_DIR/scripts/raport-bledow.sh" ludzie-metadata.json || echo "kod=$?"
# oczekiwane: value must be >= 0
# oczekiwane: wynik: błąd wartości
# oczekiwane: kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `OK` mimo złych danych | szkic z `csvwdescribe` bez ograniczeń | dopisz `minimum`, `format`, `required`, `primaryKey` |
| sam `FAIL` bez przyczyny | brak `-v` | `csvwvalidate -v` |
| błąd klucza obcego przy pustej komórce | domyślnie pusty klucz to błąd | `-l`, gdy brak powiązania jest dopuszczalny |
| plik nie znaleziony | `url` względny wobec metadanych | uruchamiaj z metadanymi obok CSV |

Opis z przyczynami jest długi (`Datatype(common_props=…)`); w raporcie dla klienta podaj plik, numer
wiersza i regułę, nie cały komunikat.

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/dane-wzorcowe.sh` | gdy potrzebny wzór: tworzy w bieżącym katalogu `ludzie.csv`, `zamowienia.csv`, `ludzie-metadata.json` (jedna tabela z `minimum` i `primaryKey`) i `sklep-metadata.json` (grupa z kluczem obcym `klient` → `ludzie.id`) |
| `references/diagnoza-wynikow.md` | gdy `FAIL` wymaga wyjaśnienia, wynik `OK` budzi wątpliwość albo trzeba opisać błąd klientowi: komunikaty, kody, przypadki przepuszczone |
| `scripts/raport-bledow.sh` | gdy potrzebny skrócony raport: `csvwvalidate -v` bez opisu `Datatype(…)`, z klasą błędu i zachowanym kodem wyjścia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvwvalidate` · danaco-id-0124 · plik `SKILL.md`
