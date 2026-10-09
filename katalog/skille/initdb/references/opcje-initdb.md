---
skill: initdb
danaco-id: danaco-id-0143
program: initdb
plik: references/opcje-initdb.md
temat: "Opcje initdb: kodowanie, dostawca ICU i polskie sortowanie, konto superużytkownika, uwierzytelnianie, sumy kontrolne, katalog danych"
---

# Opcje initdb

## Kiedy czytać ten plik

Czytaj go, gdy zakładasz klaster na stałe dla projektu, wybierasz sortowanie, kodowanie lub sposób
uwierzytelniania, albo gdy `initdb` odmawia pracy. Uruchamianie klastra próbnego, porty i zatrzymywanie opisuje
`references/klaster-probny.md`, a przepisy `SKILL.md`.

## Wywołanie wzorcowe dla klastra projektu

```bash
initdb -D /danaco-nexus/danaco-projects/sklep/pg/dane --locale-provider=icu --icu-locale=pl-PL -E UTF8 -U admin \
  --auth-local=peer --auth-host=scram-sha-256
```

Znaczenie opcji:

| Opcja | Znaczenie |
|---|---|
| `-D KATALOG` | katalog danych klastra; musi być pusty lub nie istnieć |
| `--locale-provider=icu` | sortowanie i porównywanie napisów przez bibliotekę ICU, a nie glibc |
| `--icu-locale=pl-PL` | polskie reguły sortowania |
| `-E UTF8` (`--encoding`) | kodowanie baz w klastrze |
| `-U NAZWA` | nazwa superużytkownika klastra |
| `--auth-local=METODA` | uwierzytelnianie połączeń przez gniazdo, np. `peer` |
| `--auth-host=METODA` | uwierzytelnianie połączeń TCP, np. `scram-sha-256` |
| `--auth=METODA` | jedna metoda dla obu rodzajów połączeń, np. `trust` dla klastra próbnego |
| `--locale=pl_PL.UTF-8` | sortowanie według locale systemu (dostawca libc) |

Sumy kontrolne stron są domyślnie włączone (kontrola: `SHOW data_checksums` zwraca `on`, a `pg_controldata`
pokazuje wersję sum 1). Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je w pomocy programu
(`initdb --help`).

## Polskie sortowanie

Dostawca ICU daje polską kolejność niezależną od locale systemu. Pomiar na klastrze założonym z
`--locale-provider=icu --icu-locale=pl-PL`: wartości „Ala, Łódź, Zenon, Żaba” sortują się po polsku. Sortowanie
`C` daje inną kolejność bajtową: „Gdańsk, Wrocław, Łódź, Żagań” zamiast „Gdańsk, Łódź, Wrocław, Żagań”.

Dlaczego ICU, a nie glibc:

1. Locale `pl_PL.UTF-8` jest w systemie, więc `initdb --locale=pl_PL.UTF-8` działa.
2. Kolejność sortowania glibc zależy od wersji biblioteki. Zmiana glibc przy aktualizacji systemu potrafi po
   cichu uszkodzić indeksy tekstowe.
3. ICU nie zależy od wersji glibc, więc polska kolejność jest przewidywalna.

Nazwa sortowania w SQL to `COLLATE "pl-PL-x-icu"`. Dostępne nazwy sprawdzisz zapytaniem
`SELECT collname FROM pg_collation WHERE collname LIKE 'pl%'`.

## Superużytkownik i uwierzytelnianie

Bez opcji `-U` superużytkownik nazywa się tak jak konto, które uruchomiło `initdb` (`admin` albo `agent`). Przy
`--auth-local=peer` zalogujesz się tylko z tego konta systemowego. Dlatego w klastrze projektu ustaw nazwę
superużytkownika świadomie i zapisz ją w dokumentacji projektu.

`initdb` bez opcji `--auth` ustawia uwierzytelnianie `trust` dla połączeń lokalnych. To akceptowalne tylko dla
klastra próbnego z gniazdem w prywatnym katalogu. W klastrze projektu ustaw `--auth-local=peer` i
`--auth-host=scram-sha-256`. Wynik zapisuje się w pliku `pg_hba.conf` w katalogu danych, więc po założeniu
klastra sprawdź, że w pliku jest metoda `scram-sha-256`.

## Katalog danych

1. Katalog `-D` musi być pusty lub nie istnieć. Niepusty katalog kończy się odmową z komunikatem, że katalog
   istnieje, ale nie jest pusty.
2. Katalog musi należeć do konta, które uruchomi serwer. Nie zakładaj klastra przez `sudo` jako root.
3. Klaster projektu trzymaj w katalogu projektu (na przykład `/danaco-nexus/danaco-projects/sklep/pg/dane`), a klaster próbny
   w `$TMPDIR` lub w katalogu sesji. Nie zakładaj klastrów na dysku systemowym ani w katalogu domowym.
4. Po założeniu zapisz w `README.md` katalogu: cel, port, katalog gniazda, konto superużytkownika.

## Kiedy nie initdb

- Kopię istniejącego klastra przygotowuje `pg_basebackup`.
- Lekka baza w jednym pliku bez serwera to `sqlite3` lub `duckdb`.
- Nowa baza w istniejącym klastrze to `createdb`, a nie nowy klaster.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `initdb` · danaco-id-0143 · plik `references/opcje-initdb.md`
