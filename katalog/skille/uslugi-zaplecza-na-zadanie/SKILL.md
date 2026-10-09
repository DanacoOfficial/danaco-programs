---
name: uslugi-zaplecza-na-zadanie
description: Sześć usług zaplecza uruchamianych na żądanie, per projekt, tylko na 127.0.0.1 — śledzenie OpenTelemetry (jaeger), szyna komunikatów (nats-server), broker AMQP (rabbitmq-server), REST z PostgreSQL (postgrest), wyszukiwarka pełnotekstowa (typesense-server) i PHP FastCGI (php-fpm8.5) za Caddy.
---

# Usługi zaplecza na żądanie (jaeger, nats-server, rabbitmq-server, postgrest, typesense-server, php-fpm8.5)

## Do czego służy

Sześć niezależnych serwerów, które w Danaco łączy jeden wzorzec organizacyjny:
**żadna nie działa jako stała usługa systemowa** — każda startuje na żądanie,
w katalogu konkretnego projektu, nasłuchuje wyłącznie na `127.0.0.1` i kończy
działanie, gdy projekt jej nie potrzebuje. To świadoma decyzja architektoniczna
Danaco (opisana wprost w `/danaco-nexus/danaco-programs/serwery/README.md`): infrastruktura
samego Nexusa leży gdzie indziej (`/danaco/uslugi`), a katalog `serwery/` to
narzędzia dla PROJEKTÓW KLIENTÓW.

- **jaeger** — zbiera ślady OpenTelemetry (OTLP) i pokazuje je w interfejsie
  WWW; diagnostyka „gdzie ginie czas" w łańcuchu zapytań HTTP/mikrousług.
- **nats-server** — lekka szyna komunikatów pub/sub z JetStream (trwałe
  strumienie, magazyn klucz-wartość) do komunikacji między usługami projektu.
- **rabbitmq-server** — broker AMQP 0-9-1/MQTT/STOMP z panelem zarządzania;
  kolejka zadań dla aplikacji wymagającej integracji z RabbitMQ.
- **postgrest** — generuje pełne REST API wprost ze schematu PostgreSQL
  (filtry, wybór kolumn, uprawnienia przez role bazy) bez pisania kontrolerów.
- **typesense-server** — wyszukiwarka pełnotekstowa z tolerancją literówek,
  facetami i wyszukiwaniem wektorowym — jedna binarka, dane w katalogu projektu.
- **php-fpm8.5** — PHP FastCGI Process Manager: pule PHP per projekt za Caddy
  (`php_fastcgi`) dla WordPressa, Laravela i sklepów.

Wszystkie sześć ma w `/danaco-nexus/danaco-programs/serwery/<nazwa>/README.md` gotowy,
zwięzły opis z dokładną komendą startową i potwierdzeniem wcześniejszej
weryfikacji na ns341156 — ten skill odtwarza i samodzielnie potwierdza każdy z
tych przebiegów własnymi danymi testowymi, dokumentując też dwie realne
pułapki środowiskowe, które te README jeszcze nie w pełni opisywały.

## Kiedy NIE używać

- Do stawiania **stałej, produkcyjnej** instancji którejkolwiek z tych usług
  na tym koncie — wzorzec Danaco to instancja per projekt, uruchamiana na czas
  potrzeby i zatrzymywana (`kill`/`rabbitmqctl stop`/`pg_ctl stop`), nie
  długo działający proces w tle poza kontekstem konkretnego zlecenia.
- Do instalacji którejkolwiek usługi jako **jednostki systemd** (`systemctl
  enable`) — to zmiana konfiguracji systemu poza zakresem zwykłego zlecenia;
  php-fpm8.5 ma nawet wyłączoną własną usługę systemową specjalnie z tego
  powodu (potwierdzone w README: „usługa php8.5-fpm zatrzymana i wyłączona").
- Do nasłuchiwania na innym adresie niż `127.0.0.1` bez wyraźnej potrzeby —
  wszystkie testy w tym skillu celowo wiążą usługi tylko z localhost, zgodnie
  z konwencją opisaną w `serwery/README.md`.
- Do pracy na **prawdziwej bazie/kolejce produkcyjnej** Danaco — każdy test w
  tym skillu używa własnego, tymczasowego klastra PostgreSQL (port 5588) albo
  własnego, izolowanego węzła (RabbitMQ z `RABBITMQ_BASE` w katalogu testowym),
  nigdy współdzielonej infrastruktury.
- Gdy zadanie potrzebuje Meilisearch zamiast Typesense — README typesense
  wprost zaznacza: „obok Meilisearch (P1) — wybrać jedno per projekt", nie oba
  naraz dla tej samej funkcji wyszukiwania.

## Uruchamianie na serwerze

```bash
/danaco-nexus/danaco-programs/bin/jaeger version
/danaco-nexus/danaco-programs/bin/nats-server --version
/danaco-nexus/danaco-programs/bin/rabbitmqctl version
/danaco-nexus/danaco-programs/bin/postgrest --version
/danaco-nexus/danaco-programs/bin/typesense-server --version
/usr/sbin/php-fpm8.5 --version
```

Wszystkie testy w tym skillu (start/zapytanie/zatrzymanie pojedynczej usługi
na małych danych) są operacjami lekkimi (sekundy) — nie wymagają
`flock .../ciezki-proces.lock`. Jedyny zauważalny koszt to miejsce na dysku:
`initdb` dla PostgreSQL tworzy pełny klaster (kilkadziesiąt MB) nawet dla
jednej tabeli testowej — do posprzątania razem z resztą katalogu roboczego po
zakończeniu testów.

## Przegląd opcji

### jaeger

- Bez argumentów: tryb **all-in-one** z magazynem w pamięci — OTLP gRPC na
  `4317`, OTLP HTTP na `4318`, interfejs WWW/API na `16686`.
- `--config plik.yaml` — konfiguracja niestandardowa (np. magazyn Badger
  zamiast pamięci, dla trwałości między restartami).
- API v3 (`/api/v3/services`, `/api/v3/traces`) — wymaga dla zapytań o ślady
  **obowiązkowych** parametrów `query.start_time_min`/`query.start_time_max`
  w formacie **RFC3339** (string), nie liczby nanosekund (patrz pułapki).

### nats-server

- `-js` — włącza JetStream (strumienie trwałe, magazyn klucz-wartość).
- `-a ADRES -p PORT` — adres/port klienta (domyślnie wszystkie interfejsy,
  port 4222).
- `-m PORT` — port monitoringu HTTP (`/varz`, `/connz`, `/jsz` — ten ostatni
  pokazuje stan JetStream).
- `-sd KATALOG` — katalog przechowywania danych JetStream.
- Protokół kliencki jest **tekstowy** (`CONNECT`/`SUB`/`PUB`/`MSG`) — nie
  wymaga oficjalnego klienta do prostego testu (patrz przepis 9).

### rabbitmq-server / rabbitmqctl / rabbitmq-plugins

- Zmienne środowiskowe do izolacji węzła per projekt: `RABBITMQ_BASE`,
  `RABBITMQ_MNESIA_BASE`, `RABBITMQ_LOG_BASE`, `RABBITMQ_NODENAME` (musi
  wskazywać rozwiązywalny host — `localhost`, NIE prawdziwą nazwę maszyny,
  patrz pułapki), oraz **`RABBITMQ_ENABLED_PLUGINS_FILE`** (potrzebna
  dodatkowo, nieoczywista — patrz pułapki).
- `rabbitmq-plugins --offline enable <wtyczka>` — włącza wtyczkę bez
  kontaktowania działającego węzła (edytuje plik `enabled_plugins` wprost);
  `rabbitmq_management` udostępnia panel/REST API na porcie 15672.
- `rabbitmq-server -detached` — start węzła w tle (bez `nohup`/`&` — sam
  program się demonizuje).
- `rabbitmqctl status` / `rabbitmqctl stop` — stan węzła / zatrzymanie.
- REST API panelu (`/api/queues/...`, `/api/exchanges/.../publish`) —
  pozwala zadeklarować kolejkę, opublikować i odebrać wiadomość testową bez
  pisania klienta AMQP 0-9-1 od zera (uwierzytelnienie `guest`/`guest`
  działa domyślnie tylko z `127.0.0.1`).

### postgrest

- Plik `.conf` (nie flagi wiersza poleceń) z kluczami: `db-uri`,
  `db-schemas`, `db-anon-role`, `server-port` (pełna lista w `--help`/
  dokumentacji — te cztery wystarczają do minimalnego, działającego API).
- Filtry w zapytaniach: `?kolumna=gt.wartosc` (i `lt.`/`eq.`/`like.`/…),
  `?select=kolumna1,kolumna2` — składnia PostgREST, nie SQL wprost.
- Rola `db-anon-role` musi mieć nadane uprawnienia (`GRANT SELECT`) na
  schemat/tabele, które mają być widoczne przez API bez tokenu.

### typesense-server

- `--data-dir` i `--api-key` są **obowiązkowe** (bez nich program odmawia
  startu i wypisuje pełną listę opcji) — klucz API jest **własny, definiowany
  lokalnie**, nie sekretem zewnętrznej usługi (Typesense Cloud to osobna,
  płatna oferta, niepotrzebna do samodzielnie hostowanej instancji).
- `--api-address`/`--api-port` — domyślnie `0.0.0.0:8108`; w tym skillu
  zawsze ograniczane do `127.0.0.1`.
- Pole `locale` na typie `string` — **dla polskiego sklepu zwykle NIE ustawiaj `pl`**
  (pomiar w sekcji „Wzorce i decyzje”: z `locale: "pl"` zapytania bez ogonków `debowe`,
  `polka`, `stol` nie znajdują nic; bez `locale` diakrytyki są normalizowane i znajdują).
- `/collections/NAZWA/documents/import?action=create` — import wsadowy w
  formacie JSONL (jeden dokument JSON na wiersz), nie pojedynczy JSON-tablica.

### php-fpm8.5

- `-y plik.conf` — wskazuje plik konfiguracyjny puli zamiast systemowego
  `/etc/php/8.5/fpm/...` (tak startuje się pulę „per projekt").
- `-t` — test składni konfiguracji bez uruchamiania.
- `-F` — pracuj na pierwszym planie (wygodne do przechwycenia PID przez `$!`
  przy uruchamianiu w tle skryptem).
- `listen = ŚCIEŻKA.sock` — gniazdo unix (zamiast portu TCP) jako punkt
  podłączenia dla Caddy/nginx przez `php_fastcgi unix/ŚCIEŻKA`.
- Dyrektywy `user`/`group` w konfiguracji puli mają efekt TYLKO gdy FPM
  startuje jako root — jako zwykły użytkownik są cicho ignorowane
  (komunikat `NOTICE`, nie błąd, patrz pułapki).

## Przepisy krok po kroku (zweryfikowane 28.09.2026)

**jaeger**

1. Wersja: `jaeger version` → `v2.21.0`.
2. Start all-in-one w tle → log potwierdza porty `4317`/`4318`/`16686` i
   „Everything is ready".
3. Wysłanie ręcznie zbudowanego śladu OTLP/JSON (`proby/wyslij-span-jaeger.py`)
   przez `curl -X POST .../v1/traces` → `{"partialSuccess":{}}`, **kod 200**.
4. Odpytanie `/api/v3/services` → `{"services":["nexus-faktury-test"]}`.
5. Odpytanie `/api/v3/traces` z poprawnymi parametrami RFC3339 → zwraca
   dokładnie wysłany ślad (ten sam `traceId`/`spanId`/`name`) — pełny
   round-trip potwierdzony.

**nats-server**

6. Wersja: `nats-server --version` → `v2.15.0`.
7. Start z JetStream w tle → log potwierdza `Strict: true`, katalog
   przechowywania, „Server is ready".
8. Monitoring: `curl http://127.0.0.1:8222/jsz` → JSON ze stanem JetStream.
9. Reczny PUB/SUB surowym protokołem (`proby/pub-sub-nats.py`, jedno
   połączenie TCP) → wiadomość `FV/NEXUS/1/2026 wystawiona` odebrana
   dokładnie w takiej postaci, w jakiej została opublikowana.

**rabbitmq-server**

10. `rabbitmqctl version` → `4.3.6`.
11. Włączenie wtyczki management BEZ `RABBITMQ_ENABLED_PLUGINS_FILE` →
    **błąd** `EACCES` przy zapisie do wspólnego katalogu instalacyjnego
    (patrz pułapki) — udokumentowana, odtworzona celowo pomyłka.
12. To samo z jawnie ustawioną `RABBITMQ_ENABLED_PLUGINS_FILE` → sukces,
    trzy wtyczki włączone (`rabbitmq_management` + 2 zależności).
13. Start węzła: `rabbitmq-server -detached` z `RABBITMQ_NODENAME=...@localhost`
    → `rabbitmqctl status` potwierdza nasłuch na 5672/15672/25672.
14. `curl .../api/overview` (panel REST) → poprawna odpowiedź JSON z wersją.
15. Deklaracja kolejki przez `PUT .../api/queues/%2f/NAZWA` → **kod 201**.
16. Publikacja wiadomości przez `POST .../api/exchanges/%2f/amq.default/publish`
    → `{"routed":true}`, **kod 200**.
17. Odbiór tej samej wiadomości przez `POST .../api/queues/%2f/NAZWA/get` →
    treść identyczna z opublikowaną, **kod 200**.
18. `rabbitmqctl stop` → czyste zatrzymanie węzła.

**postgrest**

19. Własny, tymczasowy klaster PostgreSQL (`initdb`+`pg_ctl` na porcie 5588),
    schemat `api.faktury` + rola `web_anon` (`proby/schemat-faktury.sql`).
20. `postgrest --version` → `PostgREST 16.4`; start z `proby/projekt.conf` →
    log potwierdza połączenie i „Schema cache loaded 1 Relations".
21. `GET /faktury` → obie wstawione faktury w JSON.
22. `GET /faktury?kwota=gt.100` → tylko faktura spełniająca filtr.
23. `GET /faktury?select=numer` → tylko wybrana kolumna.

**typesense-server**

24. `typesense-server --version` → `Typesense 30.2`.
25. Start z własnym, lokalnie zdefiniowanym kluczem API → serwer gotowy
    (przejściowe ostrzeżenia raft przy starcie pojedynczego węzła, normalne).
26. Utworzenie kolekcji (wtedy z `locale: "pl"` — patrz poprawka w „Wzorce i decyzje”) → **kod 201**.
27. Import 3 dokumentów przez `.../documents/import?action=create`
    (`proby/produkty.jsonl`) → trzy `{"success":true}`.
28. Wyszukanie `q=krzeslo+debowe` (bez polskich znaków) → trafnie znajduje
    „Krzesło dębowe" zapisane też bez diakrytyków w tym teście, z
    podświetleniem dopasowanych tokenów.

**php-fpm8.5 + caddy**

29. `php-fpm8.5 --version` → `PHP 8.5.4 (fpm-fcgi)`.
30. Test konfiguracji puli: `php-fpm8.5 -y fpm.conf -t` → „test is successful".
31. Start puli w tle → gniazdo unix `fpm.sock` utworzone; komunikaty `NOTICE`
    o ignorowanych `user`/`group` (nie błąd, patrz pułapki).
32. Caddy tymczasowy (`caddy run --config Caddyfile`, NIE usługa `danaco-caddy`
    produkcyjna) z `php_fastcgi unix/.../fpm.sock` → „server running".
33. `curl http://127.0.0.1:8791/index.php` → `PHP 8.5.4 przez fpm-fcgi;
    opcache=1` — pełny łańcuch HTTP → FastCGI → PHP potwierdzony.

## Stabilność na współdzielonym serwerze

Sześć różnych usług, każda z własnymi domyślnymi portami, na koncie
współdzielonym przez ok. dziesięciu autorów jednocześnie — kilka zasad
potwierdzonych praktyką w tym skillu:

- **Domyślne porty kolidują między projektami, nie tylko między usługami.**
  Jaeger (16686/4317/4318), NATS (4222/8222), RabbitMQ (5672/15672/25672),
  PostgreSQL (zwykle 5432 — tu celowo 5588), Typesense (8108/8107) — każdy
  test w tym skillu jawnie dobierał port (albo, jak RabbitMQ, izolował całego
  węzła przez `RABBITMQ_BASE`), zamiast polegać na domyślnych wartościach,
  które inny autor mógł akurat zająć chwilę wcześniej. Sprawdzenie `ss -ltn`
  przed startem jest tańsze niż debugowanie „dlaczego usługa nie startuje".
- **RabbitMQ i epmd mają globalny, jeden-na-host rejestr węzłów.** `epmd`
  (Erlang Port Mapper Daemon) jest procesem WSPÓLNYM dla całego hosta — różni
  autorzy uruchamiający własne węzły RabbitMQ/Elixir muszą używać różnych
  `RABBITMQ_NODENAME`/nazw węzłów Erlang, inaczej ryzykują kolizję nazw w tym
  samym rejestrze `epmd`, nawet przy w pełni odizolowanych katalogach danych.
- **`caddy run` w tym skillu to proces ad hoc, nie usługa `danaco-caddy`.**
  Uruchomiony wprost z binarki na niestandardowym porcie (`:8791`), z własnym
  plikiem `Caddyfile` w katalogu testowym — nigdy nie dotyka konfiguracji ani
  procesu produkcyjnego Caddy zarządzanego przez systemd.
- **Każda usługa dostała własny podkatalog** (`jaeger-test/`, `nats-test/`,
  `rabbit-test/`, `postgrest-test/`, `typesense-test/`, `phpfpm-test/`) —
  ważne zwłaszcza dla PostgreSQL/RabbitMQ/Typesense, które piszą własne pliki
  stanu na dysk; mieszanie ich w jednym katalogu ryzykowałoby kolizje nazw
  plików między zupełnie niezwiązanymi testami.

## Jakość i pułapki

- **KRYTYCZNA pułapka RabbitMQ #1 (znana z README, potwierdzona ponownie):**
  bez `RABBITMQ_NODENAME` wskazującego rozwiązywalny host, start kończy się
  `epmd error for host <prawdziwa-nazwa-maszyny>: address` — Erlang/OTP próbuje
  zarejestrować węzeł pod prawdziwą nazwą hosta, która nie jest rozwiązywalna
  w tym środowisku sieciowym. Naprawa: `RABBITMQ_NODENAME=cokolwiek@localhost`.
  Ta sama klasa problemu (rozwiązywanie nazwy hosta w BEAM/Erlang) pojawiła
  się też w skillu `elixir` tej samej partii.
- **KRYTYCZNA pułapka RabbitMQ #2 (NOWA, nieudokumentowana wcześniej w
  wewnętrznym README):** `RABBITMQ_BASE`/`_MNESIA_BASE`/`_LOG_BASE` NIE
  przekierowują lokalizacji pliku `enabled_plugins` — `rabbitmq-plugins
  --offline enable` bez dodatkowej zmiennej próbuje zapisać do WSPÓLNEGO
  katalogu instalacyjnego (`.../rabbitmq/program/etc/rabbitmq/`), gdzie zwykły
  użytkownik nie ma prawa zapisu (`EACCES`). Naprawa potwierdzona:
  `export RABBITMQ_ENABLED_PLUGINS_FILE=$PWD/rabbit/enabled_plugins` PRZED
  wywołaniem `--offline enable`. Bez tej poprawki panel zarządzania (port
  15672) nigdy się nie uruchamia, mimo że sam węzeł RabbitMQ (AMQP na 5672)
  startuje poprawnie — łatwo błędnie zdiagnozować to jako "RabbitMQ nie
  działa", podczas gdy działa, tylko bez wtyczki management.
- **Jaeger v3 API miesza dwa formaty czasu w jednym zapytaniu.** Pole
  `startTimeUnixNano` w ODPOWIEDZI to liczba nanosekund (string), ale
  parametry ZAPYTANIA (`query.start_time_min`/`_max`) oczekują RFC3339
  (`2026-09-28T14:37:12Z`), nie liczby. Podanie nanosekund kończy się
  czytelnym, ale łatwym do przeoczenia błędem parsowania czasu.
- **Brak klienta `nats` CLI na tym koncie nie jest przeszkodą.** Protokół NATS
  jest prostym protokołem tekstowym (`INFO`/`CONNECT`/`SUB`/`PUB`/`MSG`) —
  test PUB/SUB da się w pełni zrealizować jednym, kilkunastowierszowym
  skryptem Python przez gołe gniazdo TCP (`proby/pub-sub-nats.py`), bez
  instalowania niczego dodatkowego.
- **RabbitMQ REST API omija potrzebę pisania klienta AMQP.** Do prostego testu
  „czy wiadomość faktycznie dotarła" wystarczy panel management
  (`/api/exchanges/.../publish` + `/api/queues/.../get`) przez zwykły `curl`
  — nie trzeba biblioteki `pika`/`amqp` ani żadnego SDK.
- **`php-fpm` ignoruje `user`/`group` bez roota — to nie błąd.** Komunikat
  `NOTICE: 'user' directive is ignored when FPM is not running as root` jest
  informacyjny; pula i tak działa poprawnie z prawami procesu, który ją
  uruchomił. Ważne przy automatycznej analizie logów, żeby nie potraktować
  tego jako powód do zgłoszenia awarii.
- **`typesense-server` bez `--data-dir`/`--api-key` wypisuje pełną pomoc i
  kończy działanie** — czytelne, ale warto od razu podawać oba parametry
  zamiast interpretować pełny wydruk opcji jako błąd konfiguracji.
- **PostgREST wymaga osobnej roli „authenticator" NOINHERIT plus roli
  docelowej** (tu `web_anon`) połączonej przez `GRANT rola TO authenticator`
  — samo nadanie uprawnień na tabelę roli `db-anon-role` nie wystarczy, jeśli
  `db-uri` łączy się jako inna rola bez przełączenia kontekstu.
- **`initdb` zajmuje dziesiątki MB nawet dla jednej tabeli testowej.** Warto
  to uwzględnić przy planowaniu miejsca na dysku dla wielu równoległych
  testów tego samego dnia przez różnych autorów na współdzielonym koncie.

## Wzorce i decyzje (sprawdzone 02.10.2026)

### Który broker: NATS czy RabbitMQ
| Potrzeba | Wybór | Dlaczego |
|---|---|---|
| zdarzenia między usługami projektu, małe opóźnienie, prosta obsługa | NATS (core pub/sub) | jedna binarka, brak trwałości = brak zaległości do sprzątania |
| kolejka zadań z potwierdzeniami i ponowieniem | NATS JetStream (`workqueue`) albo RabbitMQ | oba potrafią; JetStream bez Erlanga i `epmd` |
| integracja z gotowym systemem mówiącym AMQP/MQTT/STOMP (ERP, IoT) | RabbitMQ | protokoły, panel zarządzania, routing przez exchange |
| tylko „zadanie w tle” w jednej aplikacji PHP/Python | kolejka w bazie (PostgreSQL `SKIP LOCKED`) | brak nowej usługi do utrzymania |

### NATS JetStream — kolejka zadań z potwierdzeniami (`proby/jetstream-kolejka.py`)
Bez klienta `nats` ani `nats-py` — surowy protokół, API JetStream to żądania JSON na tematy
`$JS.API.*`. Strumień `ZADANIA` (`subjects: ["zadania.>"]`, `retention: "workqueue"`,
`storage: "file"`, `max_age` w ns), konsument trwały `pracownik` (`ack_policy: "explicit"`,
`ack_wait: 2 s`, `max_deliver: 3`), pobieranie `$JS.API.CONSUMER.MSG.NEXT.ZADANIA.pracownik`.
Wynik próby: 3 publikacje (`seq` 1–3); zadanie potwierdzone znika; zadanie **bez ack** wróciło po
`ack_wait` z licznikiem dostarczeń 2 (piąte pole tematu ack); po potwierdzeniu wszystkich stan
strumienia `messages: 0`. Decyzje: `ack_wait` > maksymalny czas obsługi zadania (inaczej
równoległe podwójne wykonanie), `max_deliver` + obsługa zadań „trujących” (po N porażkach — log
i odłożenie), zadania idempotentne (dostarczenie co najmniej raz, nie dokładnie raz).

### PostgREST — dostęp per użytkownik: JWT + Row Level Security
Schemat (sprawdzony): rola `authenticator` (`noinherit login`) przełącza się na `web_anon`
(anonimowi) lub `klient` (z JWT `{"role":"klient","sub":"anna"}`); tabela z
`enable row level security` i polityką `using/with check (wlasciciel =
current_setting('request.jwt.claims', true)::json->>'sub')`; `klient` ma `insert (tresc)` —
kolumna `wlasciciel` ma wartość domyślną z tokenu. Token HS256 bez bibliotek:
`proby/jwt-hs256.py SUB [TTL]`, sekret `jwt-secret` w konfiguracji (≥ 32 znaki, plik 0600).
| Próba | Wynik |
|---|---|
| bez tokenu (anonim bez uprawnień) | 401 `permission denied for table zgloszenia` |
| Anna `GET` | tylko `[{"wlasciciel":"anna",…}]` (Jan analogicznie tylko swoje) |
| Anna `POST {"tresc":…}` | 201 |
| Anna `POST` z `"wlasciciel":"jan"` (podszycie) | 403 — brak prawa do kolumny |
| zły podpis | 401 |
| token wygasły 20 s temu / 40 s temu | 200 / 401 `JWT expired` — PostgREST toleruje ~30 s różnicy zegarów |
Zasady: uprawnienia na kolumny + RLS (samo RLS nie broni przed wpisaniem cudzego właściciela, gdy
kolumna jest zapisywalna — tu blokuje to `with check` i grant kolumnowy); osobna rola anonimowa z
minimum praw; krótki `exp`; schemat `api` tylko z widokami/tabelami przeznaczonymi do publikacji.

### Typesense — polskie wyszukiwanie
Pomiar na 4 produktach („Krzesło dębowe”, „Stół jesionowy”, „Krzesło łazienkowe”, „Półka
ścienna”):
| Zapytanie | `locale: "pl"` | bez `locale` |
|---|---|---|
| `krzeslo`, `krzesło`, `krzesko` (literówka) | oba krzesła | oba krzesła |
| `debowe` | **brak** | Krzesło dębowe |
| `polka` | **brak** | Półka ścienna |
| `stol` | **brak** | Stół jesionowy |
| `łazienk` (prefiks) | Krzesło łazienkowe | Krzesło łazienkowe |
`krzeslo` z `locale: "pl"` trafiło tylko dzięki tolerancji literówek (1 znak), dłuższe różnice
diakrytyczne już nie. Użytkownicy w Polsce często piszą bez ogonków — **domyślna tokenizacja
(bez `locale`) jest lepsza**; `locale: "pl"` testuj tylko, jeśli potrzebujesz odmiany słów i
sprawdzisz zapytania bez ogonków. Facety i filtry działają tak samo: `facet_by=kategoria`,
`filter_by=cena:<500`, `sort_by=cena:asc` → `Krzesła 2, Półki 1`. Jakość wyszukiwarki oceniaj
listą 20–30 typowych zapytań klienta (z literówkami, bez ogonków, w liczbie mnogiej) i
oczekiwanym pierwszym wynikiem.

### Nadal nieprzetestowane
Jaeger z trwałym magazynem Badger; RabbitMQ z prawdziwym klientem AMQP (`pika`, brak w
środowiskach Pythona na serwerze) — test przez REST API panelu (przepisy 15–17) potwierdza broker,
nie zachowanie `ack`/`nack` klienta.

## Łączenie z innymi programami

- **jaeger + dowolna aplikacja z SDK OpenTelemetry** — jaeger w tym skillu
  przyjmuje ślady wysłane ręcznie przez `curl`, ale docelowo odbiera je z
  prawdziwych aplikacji (Python/Node/Go z odpowiednim SDK OTLP) skonfigurowanych
  na `OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318`.
- **postgrest + `psql`/`pgcli`** (skill `postgresql-narzedzia-cli` tej samej
  partii) — przygotowanie schematu/ról pod PostgREST to zwykłe SQL, wygodnie
  pisane i testowane najpierw bezpośrednio w `psql`/`pgcli`, zanim wystawi się
  je jako REST.
- **rabbitmq-server + dowolny język z biblioteką AMQP** — REST API panelu
  (użyte w tym skillu) wystarcza do szybkiej diagnostyki/testu, ale docelowa
  aplikacja produkcyjna łączy się protokołem AMQP 0-9-1 wprost (biblioteki
  `pika`, `amqplib`, `amqp091-go` itd.), nie przez REST.
- **php-fpm8.5 + `caddy`** — para nierozłączna w tym wzorcu: Caddy jako
  frontend HTTP/TLS, php-fpm jako wykonawca kodu PHP przez FastCGI po
  gnieździe unix; ten sam wzorzec `php_fastcgi unix/ŚCIEŻKA` skaluje się od
  jednego pliku testowego do pełnego Laravela/WordPressa.
- **php-fpm8.5 + `pcov`** (wspomniane w README programu) — pomiar pokrycia
  testów PHP (`php -d pcov.enabled=1 vendor/bin/phpunit --coverage-text`)
  używa tego samego interpretera PHP 8.5, ale jest rozszerzeniem
  DOMYŚLNIE wyłączonym, w odróżnieniu od opcache (włączonego domyślnie,
  potwierdzone przepisem 33).
- **typesense-server + aplikacja sklepowa** — wzorzec z README
  („wyszukiwarka produktów w sklepie") pasuje bezpośrednio do kolekcji
  `produkty` użytej w tym skillu; import wsadowy JSONL nadaje się do
  regularnej synchronizacji katalogu produktów z bazy danych źródłowej.

## Licencja

- **jaeger** — Apache-2.0.
- **nats-server** — Apache-2.0.
- **rabbitmq-server** — MPL-2.0.
- **postgrest** — MIT.
- **typesense-server** — GPL-3.0.
- **php-fpm8.5** — PHP License 3.01 (pakiet apt `php8.5-fpm`).

Żadna z sześciu usług nie wymaga konta zewnętrznego ani klucza licencyjnego do
uruchomienia opisanego w tym skillu — klucz API Typesense jest własny,
definiowany lokalnie przy starcie, nie sekretem żadnej usługi chmurowej.
