---
name: csvw2datasette
description: "Przygotowuje zbiór CSV opisany metadanymi CSVW (W3C, csvw 4.1) do przeglądania w Datasette: zapisuje datasette.db (SQLite z tabelami nazwanymi jak pliki, typami i kluczami obcymi) i datasette-metadata.json z tytułem i opisem zbioru (dc:title, dc:description), do katalogu -o, który musi istnieć. Sięgaj po ten skill, gdy zbiór otwartych danych z metadanymi CSVW ma być pokazany klientowi jako przeglądarka WWW z filtrowaniem i SQL. Sam serwer uruchamia datasette; CSV bez metadanych wczytaj sqlite-utils, a bazę bez pliku metadanych da csvw2sqlite."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0119
  program: csvw2datasette
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "csvw 4.1.0"
---

# csvw2datasette

Polecenie pakietu `csvw` 4.1.0 (środowisko `/danaco-nexus/danaco-programs/dzwiek/glos/srodowisko`,
pakiet jest tam zależnością). Nie uruchamia serwera — na końcu tylko podpowiada
`datasette ds/datasette.db --metadata ds/datasette-metadata.json` i port 8001.

## Kiedy csvw2datasette, a kiedy inny program

- Zbiór CSVW do przeglądarki Datasette z tytułem i opisem: `csvw2datasette`, potem `datasette`.
- Sama baza SQLite z więzami: `csvw2sqlite`.
- CSV bez metadanych: `sqlite-utils insert … --csv`, potem `datasette`.

## Składnia

```bash
mkdir -p ds && csvw2datasette -o ds zbior-metadata.json
datasette ds/datasette.db --metadata ds/datasette-metadata.json -p <wolny port>
```

Bez `-o` pliki trafiają do bieżącego katalogu; nieistniejący katalog `-o` kończy się
`sqlite3.OperationalError: unable to open database file`.

## Przepisy

### Baza i metadane dla Datasette

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
mkdir ds && csvw2datasette -o ds sklep-metadata.json > /dev/null
ls ds
python3 -c "import sqlite3; print(sqlite3.connect('ds/datasette.db').execute('select name from sqlite_master where type=\"table\" order by name').fetchall())"
# oczekiwane: datasette-metadata.json
# oczekiwane: [('ludzie.csv',), ('zamowienia.csv',)]
```

### Tytuł i opis zbioru

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
jq '. + {"dc:title": "Sklep", "dc:description": "Klienci i zamówienia"}' sklep-metadata.json > opisany.json
mkdir ds && csvw2datasette -o ds opisany.json > /dev/null
jq -c . ds/datasette-metadata.json
# oczekiwane: {"title":"Sklep","description":"Klienci i zamówienia"}
```

Bez `dc:title` i `dc:description` na poziomie grupy plik metadanych jest pusty (`{}`).

### Brak katalogu wyjściowego

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
csvw2datasette -o nie-ma sklep-metadata.json 2> blad.txt || echo "kod=$?"
tail -1 blad.txt
# oczekiwane: kod=1
# oczekiwane: unable to open database file
```

### Katalog wynikowy z kontrolą istniejącej bazy

```bash przepis
bash "$SKILL_DIR/scripts/dane-wzorcowe.sh"
bash "$SKILL_DIR/scripts/przygotuj-katalog.sh" sklep-metadata.json wyniki-ds
bash "$SKILL_DIR/scripts/przygotuj-katalog.sh" sklep-metadata.json wyniki-ds || echo "kod=$?"
# oczekiwane: tabela "ludzie.csv": liczba wierszy 3
# oczekiwane: nie nadpisze
# oczekiwane: kod=1
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| 404 pod `/datasette/ludzie.csv` | kropka w nazwie tabeli | adres `ludzie~2Ecsv` |
| pusty opis w przeglądarce | brak `dc:title`/`dc:description` w grupie | dopisz przez `jq` |
| `unable to open database file` | katalog `-o` nie istnieje | `mkdir -p` |
| `ValueError: db file already exists` | `datasette.db` w katalogu `-o` już jest; polecenie go nie nadpisuje | nowy katalog `-o` albo usunięcie starej bazy przez kosz |
| serwer nie działa | polecenie tylko przygotowuje pliki | `datasette … -p <port>` na czas pokazu, nie na stałe |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/dane-wzorcowe.sh` | gdy potrzebny wzór: tworzy w bieżącym katalogu `ludzie.csv`, `zamowienia.csv`, `ludzie-metadata.json` (jedna tabela z `minimum` i `primaryKey`) i `sklep-metadata.json` (grupa z kluczem obcym `klient` → `ludzie.id`) |
| `references/przygotowanie-i-sprawdzenie.md` | gdy konwersja kończy się błędem, typy lub `rowid` w bazie zaskakują albo trzeba sprawdzić wynik trybem `--get` przed publikacją |
| `scripts/przygotuj-katalog.sh` | gdy trzeba bezpiecznie utworzyć katalog wynikowy: odmawia nadpisania bazy i wypisuje tabele z liczbami wierszy |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2datasette` · danaco-id-0119 · plik `SKILL.md`
