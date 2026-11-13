---
skill: metabase
danaco-id: danaco-id-0151
program: metabase
plik: references/api-and-cli.md
temat: "Zmienne MB_*, polecenia CLI, REST API, parametry kart, pulpit z filtrem i osadzanie statyczne"
---

# Metabase: zmienne, CLI, API i osadzanie

Kiedy czytać ten plik: gdy konfigurujesz instancję zmiennymi `MB_*`, budujesz pytania i pulpity przez
REST API, przygotowujesz osadzanie wykresu u klienta albo potrzebujesz polecenia CLI (kopia H2,
reset hasła, szyfrowanie).

## Zmienne środowiskowe

| Zmienna | Domyślnie | Działanie |
|---|---|---|
| `MB_JETTY_PORT`, `MB_JETTY_HOST` | `3000`, wszystkie interfejsy | port i adres; zawsze `127.0.0.1` i wolny port |
| `MB_JAVA_OPTS` | `-Xmx2g` (nakładka) | opcje JVM |
| `MB_DB_FILE` | `./metabase.db` | plik bazy aplikacji H2 |
| `MB_DB_TYPE`, `MB_DB_CONNECTION_URI` | `h2` | baza aplikacji Postgres/MySQL (instalacja stała, decyzja właściciela) |
| `MB_PLUGINS_DIR` | `./plugins` | wtyczki i rozpakowana Sample Database (ok. 7 MB) |
| `MB_ANON_TRACKING_ENABLED`, `MB_CHECK_FOR_UPDATES` | `true` | telemetria i sprawdzanie wersji w sieci — ustaw `false` |
| `MB_EMOJI_IN_LOGS`, `MB_COLORIZE_LOGS` | `true` | `false` dla czystego dziennika |
| `MB_SESSION_SECRET_KEY` | brak | podpis sesji (min. 16 znaków) dla instancji dłużej działających |
| `MB_ENCRYPTION_SECRET_KEY` | brak | szyfrowanie danych logowania do baz klienta |
| `MB_ENABLE_EMBEDDING`, `MB_EMBEDDING_SECRET_KEY` | — | osadzanie statyczne i klucz podpisu tokenów |
| `MB_ENABLE_PUBLIC_SHARING` | `true` | publiczne linki — dla danych klienta wyłącz |
| `MB_PASSWORD_COMPLEXITY` | `normal` | polityka haseł kont |

Zmienne ustawiaj przed każdym uruchomieniem, także poleceń CLI: każde z nich otwiera tę samą bazę
aplikacji i bez `MB_DB_FILE` założy nową, pustą bazę w bieżącym katalogu.

## Polecenia CLI (`metabase help`, v0.63.18.2)

| Polecenie | Działanie |
|---|---|
| `version` | wersja i środowisko (ok. 20 s pod obciążeniem — ładuje sterowniki) |
| `dump-to-h2 PLIK [-k] [-p]` | kopia bazy aplikacji do pliku H2; uruchamiaj przy zatrzymanym serwerze |
| `load-from-h2 …` | wczytanie kopii H2 do bazy docelowej z `MB_DB_*` |
| `migrate up\|down\|print\|release-locks` | migracje bazy aplikacji |
| `reset-password E-MAIL` | token resetu hasła konta |
| `enable-encryption`, `rotate-encryption-key`, `remove-encryption` | szyfrowanie bazy aplikacji |
| `api-documentation`, `config-template`, `environment-variables-documentation` | generowanie dokumentacji |
| `export`, `import` | serializacja instancji — tylko Enterprise; w tej instalacji `Command failed … only available in Metabase Enterprise Edition`, kod 1 |

Kopia zawartości pulpitów i pytań bez `export`: `GET /api/card/:id` i `GET /api/dashboard/:id` jako pliki JSON.

## REST API

Całą konfigurację, którą człowiek robi w przeglądarce, da się wykonać przez API — dzięki temu pulpit
dla klienta można przygotować skryptem, sprawdzić i odtworzyć na nowej instancji bez klikania.

Nagłówek uwierzytelnienia: `X-Metabase-Session: <id>` (z `POST /api/setup` albo `POST /api/session`), nie `Authorization`.

| Wywołanie | Uwaga |
|---|---|
| `GET /api/health` | `{"status":"ok"}`, gdy serwer gotowy |
| `GET /api/session/properties` | `setup-token` (pusty po wykonanym setupie) |
| `POST /api/setup` | konto administratora i preferencje; zwraca sesję; hasło musi spełnić politykę |
| `POST /api/database` | `{"engine":"sqlite","name":…,"details":{"db":"/ścieżka/bezwzględna"}}`; sterowniki `sqlite`, `postgres`, `mysql` wbudowane |
| `POST /api/dataset` | zapytanie ad hoc; **HTTP 202**, sukces poznasz po `"status":"completed"` |
| `POST /api/card` | zapis pytania (karty); numeracja kart nie zaczyna się od 1 |
| `POST /api/card/:id/query/{csv,json,xlsx}` | eksport wyniku karty |

## Parametr opcjonalny w pytaniu natywnym

`[[ … ]]` znika, gdy parametr pusty. Wywołanie z wartością wymaga pola `id` parametru (bez niego HTTP 400):

```json
{"query": "SELECT miasto, SUM(kwota) FROM sprzedaz [[WHERE miasto = {{miasto}}]] GROUP BY miasto",
 "template-tags": {"miasto": {"id": "a1b2", "name": "miasto", "display-name": "Miasto", "type": "text"}}}
```

`POST /api/card/:id/query` z `{"parameters":[{"id":"a1b2","type":"category","target":["variable",["template-tag","miasto"]],"value":"Łódź"}]}`
zwraca tylko wiersz Łodzi (sprawdzone 02.10.2026).

Pulpit z filtrem: `POST /api/dashboard` z `parameters: [{id: "p1", slug: "miasto", type: "string/="}]`, potem
`PUT /api/dashboard/:id` z `dashcards: [{id: -1, card_id, row, col, size_x, size_y, parameter_mappings:
[{parameter_id: "p1", card_id, target: ["variable", ["template-tag", "miasto"]]}]}]`.

## Osadzanie statyczne

Osadzanie pokazuje gotowy wykres lub pulpit na stronie klienta bez logowania do Metabase. Bezpieczeństwo
zależy wyłącznie od tego, które parametry są zablokowane w tokenie i jak krótko token jest ważny.

Start z `MB_ENABLE_EMBEDDING=true` i `MB_EMBEDDING_SECRET_KEY` (64 znaki hex z pliku 0600), karta:
`PUT /api/card/:id` z `enable_embedding: true` i `embedding_params`. Serwer aplikacji klienta podpisuje
JWT HS256 `{"resource":{"question":ID},"params":{…},"exp":…}` i wstawia `/embed/question/<token>` w `<iframe>`.

| `embedding_params.miasto` | Zachowanie (sprawdzone 02.10.2026) |
|---|---|
| `enabled` | odbiorca sam poda `?miasto=Kraków` — każdy z linkiem widzi każde miasto |
| `locked` | wartość tylko z tokenu; próba `?miasto=…` daje HTTP 400 `You can only specify a value for :miasto in the JWT.` |

Dla danych wielu klientów parametr identyfikujący klienta zawsze `locked`, token krótkotrwały, klucz
tylko po stronie serwera aplikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `metabase` · danaco-id-0151 · plik `references/api-and-cli.md`
