---
name: metabase
description: "Uruchamia Metabase OSS 0.63 (BI na Javie): pytania do baz bez SQL i natywne SQL, pulpity z filtrami, eksport wyników do CSV, JSON i XLSX, osadzanie wykresu u klienta podpisanym tokenem, pełna obsługa przez REST API; tymczasowa instancja startuje z wbudowaną bazą H2 i sterownikami SQLite, PostgreSQL i MySQL. Sięgaj po ten skill, gdy trzeba zrobić pulpit BI nad bazą klienta, raport dla osób bez SQL, osadzić wykres na stronie, przygotować pytania i pulpity programowo przez API albo zrobić kopię bazy aplikacji. Metryki i logi w czasie to grafana, szybka przeglądarka tabel datasette, raport-strona z kodu evidence, analiza w kodzie python-analiza."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka: java -jar z -Xmx2g); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0151
  program: metabase
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "0.63.18.2"
---

# metabase

`metabase` → nakładka uruchamiająca `/danaco-nexus/danaco-programs/serwery/metabase/program/metabase.jar`
na JDK 21 z `MB_JAVA_OPTS` (domyślnie `-Xmx2g`). Każde wywołanie ładuje sterowniki: `metabase version`
trwa 8–20 s, start serwera do `/api/health` 20–40 s (zależnie od obciążenia serwera).

## Kiedy metabase, a kiedy inny program

| Zadanie | Program |
|---|---|
| pulpit BI i pytania bez SQL dla klienta, osadzanie wykresu | `metabase` |
| metryki i logi w czasie, alerty progowe | `grafana` |
| szybkie przejrzenie tabel SQLite w przeglądarce | `datasette` |
| raport-strona generowany z SQL i Markdown | `evidence-nowy` |
| jednorazowa analiza lub profil pliku | `python-analiza`, `duckdb` |
| sam wynik zapytania | `psql`, `sqlite3` |

## Zasady instancji na serwerze

- Instancja jest tymczasowa i należy do zadania: katalog projektu albo `$TMPDIR`, nie stała usługa.
- Zawsze `MB_JETTY_HOST=127.0.0.1` i wolny port spoza 3000; dostęp człowieka przez tunel SSH.
- `MB_DB_FILE` i `MB_PLUGINS_DIR` w katalogu zadania — inaczej H2 i 7 MB Sample Database lądują
  w katalogu bieżącym.
- `MB_ANON_TRACKING_ENABLED=false` i `MB_CHECK_FOR_UPDATES=false` — bez telemetrii i ruchu do sieci.
- Hasło administratora losowe, w pliku 0600; nie wypisuj go ani identyfikatora sesji.
- Zatrzymuj po PID z `$!` (nakładka robi `exec java`), nigdy `pkill -f metabase` — trafia cudze instancje.
- Konto Metabase do bazy klienta tylko z prawem odczytu; ciężkie raporty na widokach, nie na tabelach transakcyjnych.

## Przepisy

### Wersja

```bash przepis
nice -n 10 metabase version 2>/dev/null | grep -m1 -o 'Metabase v0.63[0-9.]*'
# oczekiwane: Metabase v0.63.18.2
# limit: 300
```

### Pełny cykl przez API: setup, baza SQLite, zapytanie, karta, CSV

```bash przepis
timeout 600 bash "$SKILL_DIR/scripts/cykl-proby.sh" 17185
cat wynik.csv
test -e plugins -o -e metabase-app-db.mv.db || echo posprzatane
# oczekiwane: dataset: completed, wierszy 3
# oczekiwane: Łódź,150.0
# oczekiwane: Gdańsk,30.0
# oczekiwane: posprzatane
# limit: 660
```

Skrypt kończy instancję po PID i usuwa bazę H2 i `plugins/`, więc w katalogu zostają tylko `wynik.csv` i `metabase.log`.

### Serializacja instancji niedostępna w OSS

```bash przepis
MB_DB_FILE="$PWD/app" MB_PLUGINS_DIR="$PWD/plugins" nice -n 10 metabase export ./eksport > eksport.log 2>&1 || echo "kod=$?"
grep -o 'only available in Metabase Enterprise Edition' eksport.log | head -1
# oczekiwane: kod=1
# oczekiwane: only available in Metabase Enterprise Edition
# limit: 300
```

Kopię pytań i pulpitów rób przez API (`GET /api/card/:id`, `GET /api/dashboard/:id` do plików JSON),
a całej bazy aplikacji — `metabase dump-to-h2 PLIK` przy zatrzymanym serwerze.

### Instancja dla człowieka na czas pokazu

```bash przepis-bez-uruchomienia
# powód: serwer działa do ręcznego zatrzymania, a przeglądarka człowieka łączy się tunelem SSH
export MB_JETTY_HOST=127.0.0.1 MB_JETTY_PORT=17300 MB_DB_FILE="$PWD/metabase-app-db" MB_PLUGINS_DIR="$PWD/plugins"
export MB_ANON_TRACKING_ENABLED=false MB_CHECK_FOR_UPDATES=false
nice -n 10 metabase > metabase.log 2>&1 & echo $! > metabase.pid
# u człowieka: ssh -L 17300:127.0.0.1:17300 danaco-nexus, potem http://127.0.0.1:17300
```

## Dobry pulpit

1. Jedna karta — jedno pytanie biznesowe; nazwa mówi co i za jaki okres („Przychód netto, ostatnie 30 dni”).
2. Filtry pulpitu podpięte do wszystkich kart, rozsądne wartości domyślne (bieżący miesiąc).
3. Wykres do pytania: trend — linia, porównanie — słupki poziome posortowane, pojedyncza liczba z porównaniem do poprzedniego okresu.
4. Kontrola: liczba wierszy i sumy w eksporcie CSV zgodne z `SELECT COUNT(*)`, `SUM(…)` na źródle.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `POST /api/dataset` zwraca 202 | tak działa API | sprawdzaj `"status":"completed"` |
| `setup-token` pusty | baza H2 z poprzedniej próby | nowy `MB_DB_FILE` albo logowanie `POST /api/session` |
| HTTP 400 przy setupie | hasło nie spełnia polityki | litery wielkie i małe, cyfra, długość |
| baza SQLite nie działa | ścieżka względna w `details.db` | ścieżka bezwzględna |
| `plugins/` i `metabase.db.mv.db` w katalogu projektu | brak `MB_PLUGINS_DIR`, `MB_DB_FILE` | ustaw obie zmienne |
| `dump-to-h2` blokuje plik | serwer korzysta z tej samej bazy H2 | najpierw zatrzymaj serwer |
| parametr ignorowany, HTTP 400 `missing required key` | brak `id` parametru | `id` z `template-tags` |
| odbiorca widzi dane innych klientów w osadzeniu | parametr `enabled` zamiast `locked` | `locked` i krótki `exp` tokenu |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/cykl-proby.sh` | gotowy, sprawdzony cykl tymczasowej instancji (start, setup, baza, zapytanie, karta, CSV, zatrzymanie); wzór do własnej automatyzacji |
| `references/api-i-cli.md` | zmienne `MB_*`, polecenia CLI, REST API, parametry kart, pulpit z filtrem, osadzanie z parametrami `locked` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `metabase` · danaco-id-0151 · plik `SKILL.md`
