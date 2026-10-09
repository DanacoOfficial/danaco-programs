---
name: metabase
description: "Metabase OSS (`metabase`, plik metabase.jar na Javie) — narzędzie BI dla klientów Nexusa: pytania do bazy danych bez znajomości SQL, pulpity (dashboardy), osadzanie wykresów na stronie klienta, alerty i subskrypcje raportów e-mail. Sięgaj po ten skill, gdy zadanie brzmi „zrób pulpit BI nad bazą klienta”, „raporty dla osób bez SQL”, „policz i pokaż w tabeli/na wykresie dane z bazy”, „osadź wykres na stronie”, albo gdy trzeba uruchomić, skonfigurować, przetestować przez REST API lub zbackupować instancję Metabase. Domyślnie startuje z wbudowaną bazą H2 (bez Postgresa) — dobre do demonstracji i pracy tymczasowej w piaskownicy agenta."
license: >
  Metabase Open Source — GNU AGPL-3.0 (silny copyleft sieciowy). Zależności JVM — patrz sekcja 9.
---

# metabase — BI bez SQL dla klientów Nexusa

## 1. Do czego służy i kiedy sięgać

Metabase to gotowa aplikacja analityczna (Business Intelligence) napisana w Clojure/Javie,
dostarczana jako jeden plik `metabase.jar`. Łączy się z bazą danych (Postgres, MySQL, SQLite i
kilkanaście innych silników — sterowniki `postgres`, `mysql`, `sqlite` są wbudowane w tę instalację,
bez doinstalowywania wtyczek) i udostępnia trzy rzeczy, których klienci Nexusa najczęściej potrzebują:

- **Pytania bez SQL** — konstruktor wizualny (kliknij tabelę, filtr, grupowanie) albo natywne
  zapytanie SQL, gdy trzeba więcej precyzji.
- **Pulpity (dashboardy)** — zestaw pytań/wykresów na jednym ekranie, z filtrami globalnymi.
- **Osadzanie** — pojedynczy wykres albo cały pulpit jako `<iframe>` na stronie klienta (w edycji OSS
  osadzanie jest publiczne albo przez podpisany token; białe etykiety/branding własny wymagają już
  płatnej edycji Pro/Enterprise — w OSS zostaje wygląd i logo Metabase).

**Mocne strony:** zero kodu dla osoby zadającej pytanie, REST API pokrywające niemal wszystko, co robi
UI (więc agent może przygotować całą konfigurację programowo), wbudowana baza H2 do pracy
ewaluacyjnej/tymczasowej bez żadnej zależności zewnętrznej, natywne sterowniki do SQLite/Postgres/MySQL
od razu w jednym pliku jar.

**Kiedy NIE używać i czym zastąpić:**
- **Pulpity metryk czasowych/logów systemu, alerty operacyjne** (CPU, ruch strony, logi aplikacji) →
  `grafana` — inny model danych (szeregi czasowe, źródło TestData/Prometheus/Loki), lepsze wykresy
  time-series i alerting oparty o reguły progowe.
- **Eksploracja jednorazowa małego pliku danych bez budowania trwałej aplikacji BI** (szybki profil
  statystyczny CSV, rozkłady, korelacje, braki danych) → `python-analiza` (ydata-profiling) —
  jeden raport HTML zamiast całej instancji serwera.
- **Surowe zapytania SQL do bazy bez warstwy wizualnej** → `psql` (Postgres), `sqlite3` — szybciej,
  bez narzutu JVM, gdy klient i tak dostanie tylko wynik zapytania, nie interaktywny pulpit.
- **Raport/dokument PDF do wydruku** → wyeksportowany CSV/wykres z Metabase warto dalej złożyć przez
  `weasyprint` albo `pdfcpu`, Metabase samo w sobie nie jest narzędziem składu.
- **Analiza danych w Pythonie z pełną kontrolą (pandas, modele)** → `python (dane)`/`python-analiza` —
  Metabase jest dla odbiorcy nietechnicznego, nie dla własnej analizy agenta.

## 2. Uruchamianie na serwerze Nexusa

Polecenie `metabase` jest w `PATH` (`/danaco-nexus/danaco-programs/bin/metabase`) i uruchamia się tak:

```
#!/bin/sh
exec /danaco-nexus/danaco-programs/kod/java/jdk-21/bin/java ${MB_JAVA_OPTS:--Xmx2g} -jar \
  /danaco-nexus/danaco-programs/serwery/metabase/program/metabase.jar "$@"
```

Czyli `metabase` to zwykły `java -jar metabase.jar` z domyślnym stertowym limitem 2 GB (nadpisywalnym
przez `MB_JAVA_OPTS`), na JDK 21 Temurin (`/danaco-nexus/danaco-programs/kod/java/jdk-21/bin/java`, ten sam JDK co w
rejestrze pod `java (jdk-21)`). Sam plik `metabase.jar` waży ok. 632 MB (663 086 477 B) — to cała
aplikacja: backend Clojure, frontend zbudowany do zasobów statycznych, sterowniki JDBC.

Zweryfikowana wersja (`metabase version`, 28.09.2026):

```
Metabase v0.63.18.2 (7387f79)
Metabase version: {:date 2026-09-23, :tag v0.63.18.2, :hash 7387f79}
Java version: OpenJDK 64-Bit Server VM 21.0.12.1
```

Samo `metabase version` (podobnie `metabase help`) nie jest natychmiastowe — trzeba doładować i
zarejestrować sterowniki (`:sql`, `:sql-jdbc`, `:mysql`, `:postgres`, `:sqlite`) zanim padnie odpowiedź;
zmierzone **ok. 7,6 s** na tym serwerze dla samego `version`. Pełny start serwera HTTP z pustą bazą H2
(pierwsze wywołanie, migracje Liquibase od zera) zajął **17–21 s** do pierwszej odpowiedzi `200` z
`/api/health` (dwa niezależne pomiary: 17 s i 21 s) — planuj limit czasu zadania z zapasem, licząc też
czas na dalsze kroki API (rzędu kilku sekund każdy).

**Domyślna baza aplikacji to H2** (plik lokalny, silnik wbudowany w JVM) — potwierdzone bezpośrednio
logiem startowym: *„WARNING: Using Metabase with an H2 application database is not recommended for
production deployments… we highly recommend using Postgres, MySQL, or MariaDB instead”*. To dokładnie
pasuje do pracy w piaskownicy agenta: **żadnej bazy zewnętrznej nie trzeba stawiać**, H2 zapisuje się
jako zwykłe pliki `*.mv.db`/`*.trace.db` w katalogu roboczym. Ścieżka pliku H2 kontrolowana jest przez
`MB_DB_FILE` (domyślnie `metabase.db` względem bieżącego katalogu, jeśli zmiennej nie ustawisz).
**Nie łącz tej tymczasowej instancji z produkcyjnym Postgresem serwera Nexusa** — do tego jest
`MB_DB_TYPE=postgres` z `MB_DB_CONNECTION_URI=...`, ale to należy wyłącznie do właściciela infrastruktury,
nie do jednorazowego zadania agenta.

Przy pierwszym starcie Metabase samo rozpakowuje do katalogu roboczego (`./plugins/`) swoją wbudowaną
**Sample Database** — plik SQLite ok. 7 MB (`sample-database.sqlite`) z przykładowymi danymi
sprzedażowymi, widoczny od razu jako gotowe źródło danych `Sample Database` w liście `/api/database`.
To wygodny, zawsze dostępny zestaw danych do szybkiego testu bez przygotowywania własnego pliku — ale
pamiętaj, że ten plik zostaje w katalogu roboczym, więc po teście usuń `plugins/` razem z resztą plików H2, żeby nie zaśmiecać wyniku.

## 3. Warunki pracy i zasady (sprawdzone 02.10.2026)

- Instancja próbna: port z własnego zakresu (`MB_JETTY_PORT=17085`), `MB_JETTY_HOST=127.0.0.1`,
  `MB_JAVA_OPTS=-Xmx1200m`, `MB_DB_FILE` w katalogu roboczym, `MB_CHECK_FOR_UPDATES=false`,
  `MB_ANON_TRACKING_ENABLED=false`. Start do `/api/health` = 200: **19–23 s**, cały skrypt
  `scripts/start_i_test.sh 17085` (setup, baza SQLite, karta, CSV, zatrzymanie) — **25,8 s**.
- Zatrzymanie wyłącznie własnego procesu: PID z `$!` przy starcie (nakładka robi `exec java`)
  albo z `ss -ltnp | /usr/bin/grep :17085`. **Nie używaj `pgrep -f metabase.jar`/`pkill -f`** —
  trafia w cudze instancje i we własną powłokę (wzorzec jest w jej wierszu poleceń).
- Sekrety (hasło administratora, `X-Metabase-Session`, klucz osadzania) tylko w plikach 600;
  skrypty nie wypisują sesji (poprawione 02.10.2026).

### 3.1 Co odróżnia dobry pulpit

1. **Jedna liczba — jedno pytanie biznesowe**: nazwa karty mówi, co liczy i za jaki okres
   („Przychód netto, ostatnie 30 dni”), opis — skąd dane i jakie wykluczenia.
2. **Filtry pulpitu podpięte do wszystkich kart** (parametry z mapowaniem), wartości domyślne
   sensowne (bieżący miesiąc), a nie „wszystko od początku świata”.
3. **Wykres dopasowany do pytania**: trend — linia; porównanie kategorii — słupki poziome
   posortowane; udział — słupek 100% lub tabela (koło tylko dla 2–4 części); pojedynczy wskaźnik
   — liczba z porównaniem do poprzedniego okresu.
4. **Zapytania lekkie**: agregaty po stronie bazy, indeksy na kolumnach filtrów; ciężkie raporty
   na widoku zmaterializowanym, nie na tabelach transakcyjnych w godzinach pracy.
5. **Bezpieczeństwo**: konto Metabase do bazy tylko z prawem odczytu; osadzanie z parametrami
   `locked` dla danych per klient (§3.2).

### 3.2 Parametry, pulpit z filtrem i osadzanie (OSS)

Pytanie natywne z parametrem opcjonalnym (`[[ … ]]` znika, gdy parametr pusty):

```python
card = api('POST', '/api/card', {'name': 'Suma wg miasta', 'display': 'table', 'visualization_settings': {},
  'dataset_query': {'type': 'native', 'database': 2, 'native': {
    'query': 'SELECT miasto, SUM(kwota) AS suma FROM sprzedaz [[WHERE miasto = {{miasto}}]] GROUP BY miasto ORDER BY suma DESC',
    'template-tags': {'miasto': {'id': 'a1b2', 'name': 'miasto', 'display-name': 'Miasto', 'type': 'text', 'required': False}}}}}, s)
api('POST', f'/api/card/{cid}/query', {}, s)
# [['Łódź', 150.0], ['Kraków', 70.0], ['Gdańsk', 30.0]]
api('POST', f'/api/card/{cid}/query', {'parameters': [{'id': 'a1b2', 'type': 'category',
    'target': ['variable', ['template-tag', 'miasto']], 'value': 'Łódź'}]}, s)
# [['Łódź', 150.0]]   (bez pola "id" w parametrze: HTTP 400 "missing required key")
```

Pulpit z filtrem: `POST /api/dashboard` z `parameters: [{id:'p1', slug:'miasto', type:'string/='}]`,
potem `PUT /api/dashboard/{id}` z `dashcards: [{id: -1, card_id, row, col, size_x, size_y,
parameter_mappings: [{parameter_id: 'p1', card_id, target: ['variable', ['template-tag','miasto']]}]}]`
(sprawdzone: 1 karta, 1 mapowanie).

**Osadzanie statyczne** (dostępne w wersji OSS): start z `MB_ENABLE_EMBEDDING=true` i
`MB_EMBEDDING_SECRET_KEY=<64 znaki hex z pliku>`, karta: `PUT /api/card/{id}` z
`enable_embedding: true` i `embedding_params`. Serwer aplikacji klienta podpisuje token JWT
(HS256) `{"resource": {"question": id}, "params": {...}, "exp": …}` i wstawia
`/embed/question/<token>` w `<iframe>`. Sprawdzone przez `GET /api/embed/card/<token>/query`:

| `embedding_params.miasto` | Wynik |
|---|---|
| `enabled` | odbiorca może sam podać `?miasto=Kraków` → `[['Kraków', 70.0]]` — **każdy z linkiem widzi każde miasto** |
| `locked`, wartość w tokenie `Gdańsk` | `[['Gdańsk', 30.0]]`; próba `?miasto=Kraków` → HTTP 400 `You can only specify a value for :miasto in the JWT.` |
| zmieniony podpis tokenu | odrzucony |

Dla danych per klient (multi-tenant) parametr identyfikujący klienta zawsze `locked`, token
krótkotrwały (`exp` minuty), klucz osadzania tylko po stronie serwera aplikacji.

## 4. Przegląd opcji istotnych w praktyce

Najważniejsze zmienne środowiskowe (pełna tabela w `references/api-i-cli.md`):

| Zmienna | Działanie |
|---|---|
| `MB_JETTY_PORT` / `MB_JETTY_HOST` | port i adres nasłuchu HTTP (domyślnie 3000 / wszystkie interfejsy) |
| `MB_JAVA_OPTS` | opcje JVM przekazywane przez nakładkę `bin/metabase`, domyślnie `-Xmx2g` |
| `MB_DB_FILE` | ścieżka pliku aplikacyjnej bazy H2 (domyślnie `metabase.db` w CWD) |
| `MB_DB_TYPE`, `MB_DB_CONNECTION_URI` | przełączenie bazy aplikacji na Postgres/MySQL (produkcja — nie w piaskownicy) |
| `MB_ANON_TRACKING_ENABLED` | telemetria anonimowa do Metabase, Inc. — wyłącz (`false`) |
| `MB_CHECK_FOR_UPDATES` | sprawdzanie nowej wersji przy starcie — wyłącz (`false`) |
| `MB_EMOJI_IN_LOGS`, `MB_COLORIZE_LOGS` | kosmetyka logu (emoji 🚚/kolory ANSI) — wyłącz dla czystszego logu do parsowania |
| `MB_SESSION_SECRET_KEY` | podpis sesji; bez niej log ostrzega, że sesje da się podrobić — nieistotne dla instancji jednorazowej na czas testu |
| `MB_ENCRYPTION_SECRET_KEY` | szyfrowanie danych logowania do baz w bazie aplikacji |
| `MB_PLUGINS_DIR` | katalog na wtyczki/Sample Database (domyślnie `./plugins` względem CWD) |

Kluczowe końcówki REST API użyte w przepisach (pełna lista w `references/api-i-cli.md`):

| Endpoint | Działanie |
|---|---|
| `GET /api/health` | `{"status":"ok"}` gdy serwer gotowy — pętla oczekiwania |
| `GET /api/session/properties` | ok. 135 kluczy konfiguracji, w tym `setup-token` (pusty/`null`, gdy setup już wykonany) |
| `POST /api/setup` | jednorazowe dokończenie konfiguracji: konto admina + preferencje → zwraca sesję |
| `POST /api/database` | dodanie źródła danych (silnik, nazwa, `details`) |
| `POST /api/dataset` | zapytanie ad-hoc (MBQL albo natywne SQL) bez zapisywania jako pytanie |
| `POST /api/card` | zapisanie zapytania jako trwałego „pytania” (karty) |
| `POST /api/card/:id/query/csv` | wynik zapisanej karty jako plik CSV |
| `GET /api/database` | lista podłączonych źródeł danych |

Uwierzytelnienie API: nagłówek `X-Metabase-Session: <id-sesji>` (identyfikator zwrócony przez
`/api/setup` albo `/api/session` przy logowaniu istniejącym kontem) — nie `Authorization: Bearer`.

## 5. Przepisy krok po kroku (przetestowane 28.09.2026, skrypt ponownie 02.10.2026)

Wszystkie przepisy testowano w jednym ciągłym skrypcie (start → API → zamknięcie), dokładnie jak
powinien wyglądać pojedynczy przebieg próbny. Gotowy, dostosowany do piaskownicy skrypt
(bez elementów specyficznych dla współdzielonego serwera testowego autorów) jest w
`scripts/start_i_test.sh`.

**1. Wersja i dostępność.**
```
metabase version
```
Wynik: `Metabase v0.63.18.2 (7387f79)`, ok. 7,6 s (narzut ładowania sterowników JVM/Clojure).

**2. Start tymczasowej instancji na niestandardowym porcie, z konfiguracją zmiennych środowiskowych.**
```
export MB_JETTY_PORT=48113 MB_JETTY_HOST=127.0.0.1 MB_JAVA_OPTS="-Xmx1200m" \
       MB_DB_FILE="$PWD/metabase-app-db" MB_ANON_TRACKING_ENABLED=false \
       MB_CHECK_FOR_UPDATES=false MB_EMOJI_IN_LOGS=false MB_COLORIZE_LOGS=false
metabase > metabase.log 2>&1 &
for i in $(seq 1 60); do
  sleep 3
  curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:48113/api/health | grep -q 200 && break
done
curl -s http://127.0.0.1:48113/api/health
```
Wynik: proces w tle, `{"status":"ok"}` po 17–21 s od startu (dwa pomiary). Log potwierdza rejestrację
sterowników `sql-jdbc`, `mysql`, `postgres`, `sqlite` i ostrzeżenie o H2 (sekcja 2).

**3. Odczyt tokenu konfiguracji z `/api/session/properties`.**
```
curl -s http://127.0.0.1:48113/api/session/properties | python3 -c \
  "import json,sys; d=json.load(sys.stdin); print(d['setup-token'])"
```
Wynik: UUID tokenu (np. `a1200b17-1303-412b-9a6d-9a7bf3cea9d1`) — potrzebny w kroku 4. Odpowiedź ma
135 kluczy (wersja, ustawienia regionalne, flagi funkcji) — parsuj przez `python3`/`jq`, nie regexem.

**4. Dokończenie konfiguracji (setup) i uzyskanie sesji.**
```
curl -s -X POST http://127.0.0.1:48113/api/setup -H "Content-Type: application/json" -d '{
  "token": "<setup-token z kroku 3>",
  "user": {"first_name":"Nexus","last_name":"Agent","email":"nexus-proba@example.com","password":"NexusProba-2026!"},
  "prefs": {"site_name":"Nexus Proba","site_locale":"pl","allow_tracking":false}
}'
```
Wynik: HTTP 200, `{"id":"<uuid-sesji>"}`. Ten `id` idzie do nagłówka `X-Metabase-Session` we
wszystkich dalszych wywołaniach. Hasło musi spełniać domyślną politykę złożoności Metabase (małe/wielkie
litery, cyfra, długość) — zbyt proste hasło zwraca 400 z opisem błędu w polu `errors.password`.

**5. Przygotowanie małej przykładowej bazy SQLite i podłączenie jej jako źródła danych.**
```
sqlite3 przyklad.sqlite "CREATE TABLE sprzedaz (produkt TEXT, kwota REAL, data TEXT);
INSERT INTO sprzedaz VALUES ('Pakiet Start',199.0,'2026-09-01'),('Pakiet Pro',499.0,'2026-09-05');"

curl -s -X POST http://127.0.0.1:48113/api/database -H "Content-Type: application/json" \
  -H "X-Metabase-Session: $SESSION" -d "{\"engine\":\"sqlite\",\"name\":\"Przyklad sprzedazy\",
  \"details\":{\"db\":\"$PWD/przyklad.sqlite\"}}"
```
Wynik: HTTP 200, obiekt bazy z `"id":2` (id 1 to zawsze wbudowana `Sample Database`), silnik
`sqlite` — sterownik gotowy bez dodatkowej instalacji. Ścieżka w `details.db` musi być **bezwzględna**.

**6. Zapytanie ad-hoc SQL bez zapisywania (natywne, przez `/api/dataset`).**
```
curl -s -X POST http://127.0.0.1:48113/api/dataset -H "Content-Type: application/json" \
  -H "X-Metabase-Session: $SESSION" -d '{"database":2,"type":"native",
  "native":{"query":"SELECT produkt, COUNT(*) AS liczba, SUM(kwota) AS suma FROM sprzedaz GROUP BY produkt ORDER BY suma DESC"}}'
```
Wynik: **HTTP 202** (nie 200!) z ciałem `{"status":"completed", "data":{"rows":[...]}}` — traktuj
`status=="completed"` jako sukces, nie sam kod HTTP. Wynik testowy: 3 wiersze pogrupowane poprawnie.
Zapytanie ad-hoc **nie wymaga** czekania na synchronizację/skan schematu bazy — działa natychmiast po
dodaniu bazy w kroku 5.

**7. Zapisanie zapytania jako trwałego pytania (karty).**
```
curl -s -X POST http://127.0.0.1:48113/api/card -H "Content-Type: application/json" \
  -H "X-Metabase-Session: $SESSION" -d '{"name":"Sprzedaz wg produktu","display":"table",
  "visualization_settings":{},"dataset_query":{"database":2,"type":"native",
  "native":{"query":"SELECT produkt, COUNT(*) AS liczba, SUM(kwota) AS suma FROM sprzedaz GROUP BY produkt ORDER BY suma DESC"}}}'
```
Wynik: HTTP 200, `{"id":40,"name":"Sprzedaz wg produktu",...}` — numer karty rośnie globalnie (nie od
1 dla nowej instancji), bo część numeracji zużywają wewnętrzne migracje/domyślne treści Metabase.

**8. Eksport wyniku karty do CSV.**
```
curl -s -X POST http://127.0.0.1:48113/api/card/40/query/csv -H "X-Metabase-Session: $SESSION" \
  -o wynik.csv
```
Wynik: plik 87 B, treść dokładnie odzwierciedlająca zapytanie:
```
produkt,liczba,suma
Pakiet Enterprise,1,1499.0
Pakiet Pro,2,998.0
Pakiet Start,2,398.0
```
Ten sam wzorzec (`POST /api/card/:id/query/{csv,json,xlsx}`) działa dla dowolnej zapisanej karty.

**9. Lista podłączonych baz — potwierdzenie wbudowanej Sample Database.**
```
curl -s http://127.0.0.1:48113/api/database -H "X-Metabase-Session: $SESSION" | \
  python3 -c "import json,sys; [print(d['id'],d['name'],d['engine']) for d in json.load(sys.stdin)]"
```
Wynik: `2 Przyklad sprzedazy sqlite` oraz `1 Sample Database sqlite` — Metabase zawsze ma gotowy
zestaw demonstracyjny bez żadnej konfiguracji, przydatny jako zapasowe źródło do szybkiego testu.

**10. Backup konfiguracji instancji przez CLI (`dump-to-h2`).**
```
metabase dump-to-h2 ./kopia-zapasowa
```
Wynik: exit 0, log `Dump complete`, plik `kopia-zapasowa.mv.db` (2,2 MB w teście — kopiuje **całą**
zawartość bieżącej bazy aplikacji, łącznie z dodanymi bazami/kartami/ustawieniami) w **11,7 s**.
Uruchamiaj to, gdy serwer HTTP jest **zatrzymany** (CLI otwiera tę samą bazę bezpośrednio) albo na
osobnym pliku `MB_DB_FILE`, żeby uniknąć blokady pliku H2 przez działający proces serwera.

**11. Weryfikacja ograniczenia CLI `export`/`import` do edycji Enterprise.**
```
metabase export ./eksport-testowy
```
Wynik zweryfikowany: proces kończy się błędem `Command failed with exception: The 'v2-dump!' command
is only available in Metabase Enterprise Edition.` — pełna serializacja instancji do katalogu
(kolekcje, pulpity, model danych) **nie działa w OSS**. Jedyny działający mechanizm kopii zapasowej w
OSS to para `dump-to-h2`/`load-from-h2` (krok 10) — **`load-from-h2` opisany tu na podstawie
`metabase help`, nie uruchomiony wprost w tej sesji** (wymaga docelowej bazy Postgres/MySQL
skonfigurowanej zmiennymi `MB_DB_*`, poza zakresem testu w piaskownicy).

**12. Zatrzymanie instancji i sprzątanie.**
```
kill "$MB_START_PID"          # PID zapamiętany przy starcie: metabase > mb.log 2>&1 & MB_START_PID=$!
for i in $(seq 1 20); do kill -0 "$MB_START_PID" 2>/dev/null || break; sleep 0.5; done
ss -ltn | /usr/bin/grep -c ':17085 '      # 0 = port zwolniony
rm -rf plugins metabase-app-db.mv.db metabase-app-db.trace.db metabase.log przyklad.sqlite wynik.csv
```
Sprawdzone 02.10.2026 w `scripts/start_i_test.sh`: proces kończy się w kilka sekund, port wolny.

## 6. Jakość studyjna, wydajność, limity, pułapki

- **Start JVM dominuje czas, nie sama logika Metabase** — nawet `metabase version`/`help` (bez
  serwera HTTP) to ok. 7,6 s samego ładowania. Nie traktuj długiego oczekiwania jako oznaki błędu,
  dopóki nie przekroczy realistycznego zakresu (do ok. 30–40 s na pierwszy start z pustą bazą H2).
- **`plugins/sample-database.sqlite` (ok. 7 MB) pojawia się automatycznie w katalogu roboczym** przy
  pierwszym starcie — w piaskownicy to nowy plik wynikowy zadania, jeśli go nie usuniesz. Nie jest to
  błąd ani wyciek danych, to zamierzona wbudowana baza demonstracyjna Metabase.
- **`POST /api/dataset` zwraca HTTP 202, nie 200`** — sprawdzaj pole `status` w JSON (`"completed"`),
  nie sam kod HTTP, żeby nie potraktować poprawnego wyniku jako błędu.
- **`export`/`import` (pełna serializacja) to funkcja wyłącznie Enterprise** — jeśli klient prosi o
  „pełny backup pulpitów do repozytorium git”, w OSS trzeba to złożyć ręcznie: eksport CSV/JSON
  poszczególnych kart przez API plus zapis definicji `dataset_query` każdej karty (dostępnej przez
  `GET /api/card/:id`) jako plików JSON w repozytorium — nie ma gotowego jednopoleceniowego
  odpowiednika `export`.
- **Hasło administratora ma politykę złożoności** — zbyt proste hasło w `POST /api/setup` kończy się
  HTTP 400 z czytelnym opisem w `errors.password`; ustawiaj hasła z wielką/małą literą, cyfrą i
  minimalną długością od razu, żeby nie powtarzać kroku.
- **`MB_SESSION_SECRET_KEY` niepodane → ostrzeżenie w logu** o możliwości podrobienia sesji przez
  osobę z dostępem do pliku bazy aplikacji — nieistotne przy jednorazowej instancji zamykanej po
  teście, ale warto wiedzieć, że to nie jest błąd wymagający naprawy w tym kontekście.
- **Zatrzymuj po PID, nie po wzorcu** — `pkill -f`/`pgrep -f metabase.jar` dopasowuje cały wiersz
  poleceń: trafia w cudze instancje i we własną powłokę (§3, krok 12).
- **Rozmiar pliku H2** rośnie z użyciem — świeża baza po samym setupie i jednym połączeniu/pytaniu to
  ok. 460 KB (`.mv.db`) + 140 KB (`.trace.db`); po `dump-to-h2` kopia miała 2,2 MB (dodatkowe domyślne
  dane seedowane przy tworzeniu nowego pliku H2, nie błąd narzędzia).

## 7. Łączenie z innymi programami i weryfikacja wyniku

- **Przygotowanie danych źródłowych**: `sqlite3` do zbudowania małego pliku demonstracyjnego (krok 5),
  albo eksport fragmentu realnych danych klienta do SQLite, jeśli oryginalne źródło (Postgres
  produkcyjny) jest poza zasięgiem zadania agenta.
- **Parsowanie odpowiedzi API**: `jq` albo `python3 -c "import json..."` — obie dostępne w PATH, JSON
  z Metabase bywa duży (np. `/api/session/properties` to dziesiątki KB), nie parsuj go regexem/`grep`.
- **Dalsza obróbka eksportu CSV**: `python-analiza`/`python (dane)` do dalszej analizy, albo
  `weasyprint`/`pdfcpu` do złożenia zestawienia w PDF do wysyłki klientowi.
- **Weryfikacja wyniku**: `curl -s .../api/health` → `{"status":"ok"}` (serwer żyje), `curl -s
  .../api/database` → obecność oczekiwanej bazy z poprawnym `engine`, `curl -s -o plik.csv
  .../query/csv` → sprawdź rozmiar (`wc -c`) i pierwszy wiersz nagłówka CSV zgodny z kolumnami
  zapytania. Kod wyjścia samego `curl` (`$?`) potwierdza tylko, że żądanie HTTP doszło — sprawdzaj też
  treść odpowiedzi (pole `status`/`errors`), nie tylko brak błędu sieciowego.
- **Bramka jakości przed przekazaniem klientowi**: porównaj liczbę wierszy w CSV z `SELECT COUNT(*)`
  na źródle (`sqlite3 przyklad.sqlite "SELECT COUNT(*) FROM sprzedaz"`), żeby upewnić się, że
  agregacja w pytaniu Metabase nie zgubiła/nie zduplikowała danych.

## 8. Licencja

**Metabase Open Source Edition — GNU Affero General Public License v3.0 (AGPL-3.0)** — silny copyleft
sieciowy: jeśli zmodyfikowany kod Metabase jest udostępniany użytkownikom przez sieć (np. jako usługa
SaaS), trzeba udostępnić źródła tych modyfikacji. Dla typowego użycia w Nexusie (uruchomienie
niezmodyfikowanej instancji jako narzędzia dla klienta, bez redystrybucji zmodyfikowanego kodu
Metabase) AGPL nie nakłada dodatkowych obowiązków ponad standardowe used-as-a-tool, ale **jeśli
projekt przewiduje modyfikację kodu źródłowego Metabase albo głębokie osadzenie jako część
sprzedawanego produktu, potraktuj to jako istotne ograniczenie prawne wymagające konsultacji**, nie
jako czystą wolną licencję w stylu MIT/Apache. Białe etykiety (własne logo/kolory zamiast marki
Metabase) i pełna serializacja `export`/`import` są zastrzeżone dla płatnych edycji Pro/Enterprise —
w OSS zostaje domyślny wygląd Metabase.

**Zastrzeżenie zweryfikowane w praktyce:** plik `LICENSE.txt` leżący w samym katalogu głównym
zbudowanego `metabase.jar` zawiera pełny tekst **Apache License 2.0**, nie AGPL — to najprawdopodobniej
kolizja nazw plików przy budowaniu jednego dużego „uberjara” z dziesiątek zależności (Leiningen/Clojure,
widoczne po licznych katalogach `META-INF/leiningen/.../README.md` w archiwum), gdzie jedna z
bibliotek trzecich niosła plik o tej samej nazwie na tym samym miejscu w archiwum — **to nie jest
license samego projektu Metabase**. Rzeczywiste licencje wszystkich zależności trzecich są zebrane w
`license-backend-third-party.txt` (ok. 2,1 MB) i `license-frontend-third-party.txt` (ok. 3,4 MB)
wewnątrz jara. Właściwa licencja projektu (AGPL-3.0) jest potwierdzona w lokalnej dokumentacji
instalacji na serwerze Nexusa (`/danaco-nexus/danaco-programs/serwery/metabase/README.md`, pole „Licencja”) i w
publicznym repozytorium projektu Metabase — nie polegaj wyłącznie na pliku `LICENSE.txt` wewnątrz
skompilowanego archiwum przy tego typu wieloskładnikowych paczkach JVM.

## 9. Materiały uzupełniające

`references/api-i-cli.md` — pełna tabela zmiennych środowiskowych `MB_*`, pełna lista podkomend CLI
(`metabase help`) z opisem każdej, oraz rozszerzony przykład odpowiedzi `/api/session/properties`.
`scripts/start_i_test.sh` — gotowy skrypt startu tymczasowej instancji i przejścia przez cały cykl
(setup → baza → pytanie → CSV → zamknięcie) dostosowany do pojedynczego przebiegu
(bez elementów specyficznych dla współdzielonej maszyny testowej autorów skilli).
