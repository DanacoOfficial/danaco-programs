---
skill: dropdb
danaco-id: danaco-id-0128
program: dropdb
plik: references/kopia-i-odtworzenie.md
temat: "Kopia przed usunięciem bazy i odtworzenie: pg_dump, pg_restore, czasy zmierzone, weryfikacja odtworzenia, klaster próbny do prób"
---

# Kopia przed usunięciem i odtworzenie bazy

## Kiedy czytać ten plik

Czytaj go, gdy usuwasz bazę po to, by odtworzyć ją od zera z kopii (`dropdb`, `createdb`, `pg_restore`), gdy
trzeba zweryfikować, że kopia nadaje się do odtworzenia, albo gdy chcesz bezpiecznie przećwiczyć usuwanie na
klastrze próbnym. Zasady wyboru celu i opcji `-f` są w `references/bezpieczne-usuwanie-bazy.md`.

## Formaty kopii logicznej

| Polecenie | Format | Odtwarzanie |
|---|---|---|
| `pg_dump -d baza -Fc -f baza.dump` | własny skompresowany | `pg_restore`, także równolegle `-j` i wybiórczo |
| `pg_dump -d baza -Fd -j 4 -f baza.dir` | katalog plików | `pg_restore`, równolegle |
| `pg_dump -d baza -f baza.sql` | zwykły SQL | tylko przez `psql` |

Formaty `-Fc` i `-Fd` pozwalają odtwarzać wybiórczo: `pg_restore -l` wypisuje spis, po edycji listy używa się
`-L`. Zrzut SQL z PostgreSQL 18 zaczyna się od polecenia `\restrict <token>`, które blokuje meta-polecenia
`psql` w zrzucie z niezaufanego źródła. Nie usuwaj tych wierszy w zrzutach od klientów.

## Zmierzone czasy

Pomiar na bazie z 2 mln wierszy (266 MB tabel i indeksy) z 02.10.2026:

| Polecenie | Czas i rozmiar |
|---|---|
| `pg_dump -d sklep -Fc -f sklep.dump` | 4,2 s, 47,7 MB |
| `pg_dump -d sklep -Fd -j 4 -f sklep.dir` | 3,0 s |
| `createdb sklep2 && pg_restore -d sklep2 -j 4 sklep.dump` | 3,0 s; 2 mln wierszy i 9 indeksów odtworzone |
| `pg_basebackup -D kopia -Fp -Xstream -c fast` | 1,2 s, 972 MB (cały klaster) |

`pg_dump` to kopia logiczna: przenośna między wersjami, ale odtwarzanie dużych baz jest wolniejsze.
`pg_basebackup` to kopia fizyczna całego klastra: ta sama wersja główna, szybki powrót.

## Odtworzenie bazy od zera

```bash
pg_dump -d sklep -Fc -f sklep.dump
dropdb sklep
createdb sklep
pg_restore -d sklep -j 4 sklep.dump
```

Kolejność ma znaczenie: kopię wykonuje się i sprawdza przed `dropdb`. Jeśli kopia jest pusta albo uszkodzona,
nie usuwaj bazy.

## Weryfikacja odtworzenia

Odtworzenie sprawdzaj liczbą wierszy i sumą kontrolną kluczowych kolumn:

```sql
SELECT count(*), md5(string_agg(id::text, ',' ORDER BY id)) FROM tabela;
```

Wynik porównaj z wynikiem sprzed usunięcia. Dla większych baz sprawdź także liczbę indeksów i ograniczeń.
`pg_amcheck -d baza --heapallindexed` (po `CREATE EXTENSION amcheck` w tej bazie) kończy się kodem 0, gdy nie
wykryje uszkodzeń.

## Klaster próbny do ćwiczenia usuwania

Operację usuwania ćwicz na klastrze próbnym zakładanym w `$TMPDIR`. Skrypt `scripts/klaster-probny.sh`
zakłada klaster z superużytkownikiem `test`, uruchamia go na gnieździe w katalogu `klaster/sock` bez TCP i na
losowym porcie zapisanym w `klaster/port`, a po pracy go zatrzymuje. Zmienne `PGHOST`, `PGPORT` i `PGUSER`
pozwalają wołać `psql`, `createdb` i `dropdb` bez dalszych flag. Pamiętaj o limicie długości ścieżki gniazda
uniksowego (około 107 znaków).

## Dobre praktyki

1. Kopię przed usunięciem rób do katalogu roboczego i sprawdzaj jej rozmiar.
2. Odtwarzaj kopię na osobnej bazie próbnej, zanim usuniesz oryginał, jeśli oryginał jest cenny.
3. Po odtworzeniu porównaj liczby wierszy i sumy kontrolne.
4. Nie przechowuj kopii w katalogu domowym ani w katalogu projektu bez opisu w `README.md`.
5. Kopie trwałe i harmonogram kopii należą do zatwierdzonej automatyzacji, a nie do pojedynczego polecenia
   `dropdb`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dropdb` · danaco-id-0128 · plik `references/kopia-i-odtworzenie.md`
