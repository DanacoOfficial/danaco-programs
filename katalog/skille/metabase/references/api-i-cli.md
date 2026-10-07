# Metabase — pełna tabela zmiennych środowiskowych, podkomend CLI i przykłady API

Materiał uzupełniający do `SKILL.md`. Wszystko zweryfikowane na ns341156 (`metabase version`,
`metabase help`, testowa instancja na porcie 48113) 28.09.2026, Metabase v0.63.18.2.

## Pełna tabela zmiennych środowiskowych `MB_*` użytych lub istotnych w praktyce

| Zmienna | Domyślna wartość | Działanie |
|---|---|---|
| `MB_JETTY_PORT` | `3000` | port HTTP |
| `MB_JETTY_HOST` | wszystkie interfejsy | adres nasłuchu; `127.0.0.1` ogranicza do loopbacku |
| `MB_JAVA_OPTS` | (nakładka `bin/metabase` ustawia `-Xmx2g`, jeśli nie podano) | dowolne opcje JVM, np. `-Xmx1200m` |
| `MB_DB_TYPE` | `h2` | `h2`, `postgres`, `mysql` — silnik bazy aplikacji |
| `MB_DB_FILE` | `metabase.db` w CWD | ścieżka pliku H2 (tylko gdy `MB_DB_TYPE=h2`) |
| `MB_DB_CONNECTION_URI` | — | connection string, gdy `MB_DB_TYPE` to postgres/mysql |
| `MB_ANON_TRACKING_ENABLED` | `true` | telemetria anonimowa do Metabase, Inc. |
| `MB_CHECK_FOR_UPDATES` | `true` | sprawdzanie nowej wersji przy starcie (ruch sieciowy) |
| `MB_EMOJI_IN_LOGS` | `true` | emoji w logu (🚚 itp.) |
| `MB_COLORIZE_LOGS` | `true` | kolory ANSI w logu |
| `MB_SESSION_SECRET_KEY` | losowy/niepodpisany | podpis ciasteczek sesji |
| `MB_ENCRYPTION_SECRET_KEY` | — | klucz szyfrowania danych logowania do baz w bazie aplikacji |
| `MB_PLUGINS_DIR` | `./plugins` | katalog na wtyczki i wbudowaną Sample Database |
| `MB_SITE_URL` | — | publiczny URL instancji (linki w e-mailach, osadzanie) |
| `MB_ADMIN_EMAIL` | — | adres kontaktowy admina pokazywany użytkownikom |
| `MB_PASSWORD_COMPLEXITY` | `normal` | `weak`/`normal`/`strong` — polityka haseł kont |
| `MB_ENABLE_PUBLIC_SHARING` | `true` | zezwolenie na publiczne linki do pytań/pulpitów |
| `MB_ENABLE_EMBEDDING` | `true` | zezwolenie na osadzanie przez `<iframe>` z podpisanym tokenem |
| `MB_EMBEDDING_SECRET_KEY` | — | klucz podpisujący tokeny osadzania |
| `MB_REDIRECT_ALL_REQUESTS_TO_HTTPS` | `false` | wymuszenie przekierowania na HTTPS |
| `MB_LOAD_ANALYTICS_CONTENT` | `true` | ładowanie wewnętrznego pulpitu analityki użycia Metabase |

## Pełna lista podkomend `metabase help` (v0.63.18.2)

| Podkomenda | Działanie | Dostępność |
|---|---|---|
| `version` | wypisuje wersję i środowisko (Java, OS, kraj, język) | OSS |
| `help [nazwa]` | pomoc ogólna albo dla konkretnej podkomendy | OSS |
| `api-documentation` | generuje HTML/JSON dokumentacji API (Scalar) ze schematów Malli | OSS |
| `command-documentation` | generuje plik Markdown z opisem wszystkich podkomend CLI | OSS |
| `config-template` | generuje przykładowy plik konfiguracji YAML z domyślnymi ustawieniami | OSS |
| `driver-methods [_docs]` | lista multimetod, które może zaimplementować sterownik bazy | OSS |
| `drop-entity-ids` | usuwa entity ID z modeli serializowalnych (migracja z serializacji v1) | OSS |
| `generate-openapi-spec` | generuje specyfikację OpenAPI ze schematów Malli | OSS |
| `seed-entity-ids` | dodaje entity ID do modeli, które ich nie mają | OSS |
| `migrate {up,force,down,down-force,print,release-locks}` | migracje schematu bazy aplikacji | OSS |
| `reset-password <e-mail>` | resetuje hasło użytkownika po adresie e-mail | OSS |
| `enable-encryption` | włącza szyfrowanie danych w bazie aplikacji kluczem z `MB_ENCRYPTION_SECRET_KEY` | OSS |
| `remove-encryption` | odszyfrowuje dane (wymaga aktualnego `MB_ENCRYPTION_SECRET_KEY`) | OSS |
| `rotate-encryption-key <nowy-klucz>` | zmiana klucza szyfrowania (min. 16 znaków) | OSS |
| `dump-to-h2 <plik> [-k] [-p]` | kopiuje bieżącą bazę aplikacji do nowego pliku H2 | OSS — **zweryfikowano działanie** |
| `load-from-h2 <connection-string>` | ładuje dane z pliku H2 do docelowej bazy (Postgres/MySQL) skonfigurowanej zmiennymi `MB_DB_*` | OSS — opisane z `help`, **nie uruchomione w tej sesji** (wymaga realnego docelowego serwera) |
| `export <ścieżka> [opcje]` | pełna serializacja instancji (kolekcje, pulpity, model danych) do katalogu | **tylko Enterprise — zweryfikowano błąd w OSS** |
| `import <ścieżka> [opcje]` | odtworzenie instancji z serializacji `export` | **tylko Enterprise** (ta sama zależność co `export`) |

Dodatkowo (z sekcji „Some other commands you might find useful” w `metabase help`):

```
java -cp metabase.jar org.h2.tools.Shell -url jdbc:h2:/path/to/metabase.db
```

Otwiera bezpośrednią konsolę SQL do pliku bazy aplikacji H2 — przydatne do awaryjnej inspekcji/naprawy
bez uruchamiania całego serwera HTTP (np. odczyt tabeli `core_user`, żeby sprawdzić, czy setup w ogóle
się wykonał, bez logowania się przez API).

**Zweryfikowany komunikat błędu przy próbie `export` w OSS** (dosłowny tekst z testu):
```
Caused by: java.io.FileNotFoundException: Could not locate metabase_enterprise/serialization/cmd__init.class...
Command failed with exception: The 'v2-dump!' command is only available in Metabase Enterprise Edition.
```

## Rozszerzony przykład `GET /api/session/properties`

Odpowiedź ma ok. 135 kluczy. Pola najbardziej przydatne dla agenta automatyzującego setup:

```json
{
  "setup-token": "a1200b17-1303-412b-9a6d-9a7bf3cea9d1",
  "version": {"date": "2026-09-23", "tag": "v0.63.18.2", "hash": "7387f79"},
  "run-mode": null,
  "site-name": "Metabase",
  "site-locale": "en",
  "token-features": {"embedding": false, "whitelabel": false, "..." : "..."}
}
```

`setup-token` jest `null`, gdy instancja miała już wykonany setup wcześniej (np. gdy plik `MB_DB_FILE`
z poprzedniego zadania przypadkiem przetrwał) — sprawdzaj to przed próbą `POST /api/setup`, bo
ponowne wywołanie z tokenem `null`/nieprawidłowym zwróci błąd zamiast utworzyć konto. `token-features`
pokazuje, że w edycji OSS pola takie jak `embedding`/`whitelabel` (białe etykiety) są `false` —
dokładnie zgodnie z opisem licencji w `SKILL.md`.

## Wzorzec pełnego cyklu w jednym poleceniu `curl` do zapytania i odczytu wyniku

```bash
RESP=$(curl -s -X POST "http://127.0.0.1:48113/api/dataset" \
  -H "Content-Type: application/json" -H "X-Metabase-Session: $SESSION" \
  -d '{"database":2,"type":"native","native":{"query":"SELECT 1"}}')
STATUS=$(echo "$RESP" | python3 -c "import json,sys;print(json.load(sys.stdin).get('status'))")
if [ "$STATUS" = "completed" ]; then echo "OK"; else echo "BŁĄD: $RESP" >&2; exit 1; fi
```

Ten wzorzec (sprawdzenie pola `status`, nie kodu HTTP) jest bezpieczny do wklejenia do dowolnego
skryptu agenta budującego pytania programowo — patrz też pułapka w `SKILL.md` sekcja 6 (HTTP 202).
