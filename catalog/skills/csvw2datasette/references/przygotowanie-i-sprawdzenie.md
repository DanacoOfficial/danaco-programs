---
skill: csvw2datasette
danaco-id: danaco-id-0119
program: csvw2datasette
plik: references/przygotowanie-i-sprawdzenie.md
temat: "Pliki wynikowe csvw2datasette, zachowanie przy istniejącej bazie, typy i identyfikatory wierszy w bazie, sprawdzenie bez serwera i przygotowanie publikacji"
---

# Przygotowanie zbioru CSVW dla Datasette

## Kiedy czytać ten plik

Czytaj go, gdy zbiór CSVW ma trafić do przeglądarki Datasette, gdy `csvw2datasette` kończy się błędem,
gdy w bazie widać nieoczekiwane kolumny albo typy albo gdy trzeba sprawdzić wynik, zanim ktokolwiek
uruchomi serwer. Zapisy sprawdzono na serwerze (csvw 4.1.0, Datasette 0.65.5).

## Co powstaje

| Plik w katalogu `-o` | Zawartość |
|---|---|
| `datasette.db` | baza SQLite: tabele nazwane jak pliki CSV (`klienci.csv`), typy kolumn, klucze |
| `datasette-metadata.json` | tylko `title` i `description`, pobrane z `dc:title` i `dc:description` grupy tabel |

Na końcu polecenie wypisuje komunikat z adresem `http://localhost:8001/` i propozycją wywołania `datasette`;
nie uruchamia serwera. Typy i klucze w bazie tworzy ten sam mechanizm co w `csvw2sqlite` (typy `integer`
→ `INTEGER`, `decimal` → `REAL`, `date` → tekst); szczegóły i błędy ładowania opisuje
paczka `csvw2sqlite`.

## Zachowanie przy istniejącej bazie

W odróżnieniu od `csvw2sqlite` polecenie `csvw2datasette` nie zastępuje istniejącego pliku `datasette.db`:
kończy się błędem `ValueError: db file already exists, use force=True to overwrite`. Ponowną konwersję
wykonaj w nowym katalogu albo usuń stary plik (przez kosz, `rm` z pełną ścieżką). Skrypt
`scripts/przygotuj-katalog.sh` sprawdza to przed konwersją, tworzy katalog i wypisuje tabele z liczbami wierszy.

## Typy i identyfikatory wierszy w bazie

- Kolumna opisana typem `number` (taki typ nadaje szkic z `csvwdescribe` kwotom) trafia do bazy jako
  tekst: w odpowiedzi JSON wartość `120.5` jest napisem `"120.5"`. Dla liczb ustaw `decimal`.
- Tabela bez `primaryKey` ma w odpowiedzi API dodatkowe pole `rowid`; tabela z kluczem głównym go nie ma.
- Daty mają postać `2026-01-05T00:00:00` (tekst).

## Sprawdzenie bez serwera

Tryb `--get` polecenia `datasette` zwraca odpowiedź bez uruchamiania serwera i portu. Kropka w nazwie
tabeli musi być zapisana w adresie jako `~2E`; adres z kropką daje odpowiedź 404.

```bash
datasette -i katalog/datasette.db -m katalog/datasette-metadata.json --get '/datasette/zamowienia~2Ecsv.json?_shape=array&_size=1'
datasette -i katalog/datasette.db -m katalog/datasette-metadata.json --get '/-/metadata.json'
datasette -i katalog/datasette.db --get '/datasette/zamowienia~2Ecsv.json?klient=1&_shape=array&_col=nr'
```

Pierwsze zwraca wiersz z polami `rowid`, `nr`, `klient`, `kwota`, `data`; drugie metadane zbioru
(`{"title": "Sklep", "description": "Klienci i zamówienia"}` — polskie litery jako `\uXXXX`, jak w całym
JSON z Datasette); trzecie filtr po kolumnie. Nazwa bazy w adresie to nazwa pliku bez rozszerzenia
(`datasette`). Adres z kropką w nazwie tabeli (`zamowienia.csv.json`) zwraca 404.

## Przygotowanie publikacji

1. Uzupełnij metadane CSVW (`dc:title`, `dc:description`, typy `decimal`, klucze) — przez
   `csvwdescribe` i skrypt z jego paczki.
2. `bash "$SKILL_DIR/scripts/przygotuj-katalog.sh" zbior-metadata.json wyniki-ds`.
3. Sprawdź adresy trybem `--get` (wyżej).
4. Ustawienia bezpieczeństwa publikacji (wyłączony SQL ad-hoc, tylko odczyt, limit czasu, serwer
   na `127.0.0.1` i na czas pokazu) opisuje paczka `datasette`; nie uruchamiaj serwera na stałe.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `csvw2datasette` · danaco-id-0119 · plik `references/przygotowanie-i-sprawdzenie.md`
