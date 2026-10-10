---
name: nats-server
description: "nats-server 2.15: lekka szyna komunikatów NATS z JetStream (trwałe strumienie, kolejka zadań z potwierdzeniami, magazyn klucz-wartość) uruchamiana na żądanie w katalogu projektu, tylko na 127.0.0.1, z monitoringiem HTTP i opcjonalnym uwierzytelnianiem z pliku konfiguracji. Używaj zawsze, gdy usługi projektu mają wymieniać zdarzenia pub/sub, potrzebna jest kolejka zadań z ponowieniem bez Erlanga, prosty magazyn ustawień KV albo trzeba sprawdzić konfigurację NATS przed wdrożeniem. AMQP, MQTT i panel administracyjny daje rabbitmq-server, pamięć podręczną valkey-server."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0311
  program: nats-server
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "2.15.0"
---

# nats-server

NATS to jedna binarka bez zależności: rdzeń pub/sub bez trwałości plus JetStream (strumienie
zapisywane na dysk, konsumenci z potwierdzeniami, KV). Na serwerze nie ma klienta `nats` ani
biblioteki `nats-py`, dlatego paczka daje klienta na surowym protokole tekstowym — wystarcza do
testów i diagnozy; aplikacja projektu używa biblioteki swojego języka.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `nats-server` → `/danaco-nexus/danaco-programs/bin/nats-server` |
| wersja | `nats-server --version` → `nats-server: v2.15.0` |
| domyślnie | klienci `0.0.0.0:4222`, bez monitoringu, JetStream wyłączony |
| kontrola konfiguracji | `nats-server -c plik.conf -t` |
| zatrzymanie | `nats-server --signal quit=PLIK_PID` |

Wybór brokera: zdarzenia między usługami z małym opóźnieniem — NATS rdzeń; kolejka zadań z
potwierdzeniami i ponowieniem — JetStream `workqueue` albo `rabbitmq-server`; integracja z systemem
mówiącym AMQP, MQTT lub STOMP — `rabbitmq-server`; pamięć podręczna i proste liczniki —
`valkey-server`; zadanie w tle jednej aplikacji — kolejka w PostgreSQL (`SKIP LOCKED`).

## Przepisy

### Wersja i kontrola pliku konfiguracji

```bash przepis
nats-server --version
NATS_HASLO=proba123 nats-server -c "$SKILL_DIR/assets/nats-projekt.conf" -t 2>&1 | grep -o 'is valid'
nats-server -c "$SKILL_DIR/assets/nats-projekt.conf" -t 2>&1 | grep -o "variable reference for 'NATS_HASLO'" || true
# oczekiwane: nats-server: v2.15.0
# oczekiwane: is valid
# oczekiwane: variable reference for 'NATS_HASLO'
```

Plik konfiguracji czyta hasło ze zmiennej `$NATS_HASLO`, więc sekret nie leży w pliku. Brak
zmiennej zatrzymuje start z czytelnym błędem.

### Pub/sub i monitoring

```bash przepis
bash "$SKILL_DIR/scripts/instancja.sh" start 28442
python3 "$SKILL_DIR/scripts/nats-klient.py" 28442 pubsub faktury.nowe "FV/1/2026 wystawiona"
curl -s http://127.0.0.1:28443/varz | jq -r '"wersja " + .version'
bash "$SKILL_DIR/scripts/instancja.sh" stop
# oczekiwane: nats gotowy na 127.0.0.1:28442
# oczekiwane: odebrano na faktury.nowe: FV/1/2026 wystawiona
# oczekiwane: wersja 2.15.0
```

Monitoring HTTP: `/healthz` (gotowość), `/varz` (serwer), `/connz` (połączenia), `/jsz`
(JetStream). W rdzeniu NATS wiadomość dostają tylko subskrybenci podłączeni w chwili publikacji.

### Kolejka zadań JetStream z potwierdzeniem i ponowieniem

```bash przepis
bash "$SKILL_DIR/scripts/instancja.sh" start 28452 > /dev/null
python3 "$SKILL_DIR/scripts/nats-klient.py" 28452 kolejka
bash "$SKILL_DIR/scripts/instancja.sh" stop > /dev/null
ls js
# oczekiwane: strumien: workqueue
# oczekiwane: ponowione po ack_wait: {"nr": 1} dostarczenie nr 2
# oczekiwane: w strumieniu zostalo: 0
# oczekiwane: jetstream
```

Strumień `retention: workqueue` usuwa zadanie po potwierdzeniu; zadanie bez potwierdzenia wraca
po `ack_wait` z licznikiem dostarczeń (piąte pole tematu `ack`). Zasady: `ack_wait` dłuższy niż
najdłuższa obsługa zadania (inaczej dwa procesy wykonają je równolegle), `max_deliver` z obsługą
zadań, które zawsze kończą się błędem, i zadania idempotentne — dostarczenie jest „co najmniej raz”.

### Magazyn klucz-wartość i uwierzytelnianie

```bash przepis
export NATS_HASLO=proba123
bash "$SKILL_DIR/scripts/instancja.sh" start 28462 "$SKILL_DIR/assets/nats-projekt.conf" > /dev/null
python3 "$SKILL_DIR/scripts/nats-klient.py" 28462 pubsub test x || echo "kod=$?"
NATS_USER=aplikacja NATS_PASS=proba123 python3 "$SKILL_DIR/scripts/nats-klient.py" 28462 kv ustawienia waluta PLN
bash "$SKILL_DIR/scripts/instancja.sh" stop > /dev/null
# oczekiwane: odmowa serwera: -ERR 'Authorization Violation'
# oczekiwane: kod=1
# oczekiwane: waluta = PLN
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| serwer dostępny z sieci | domyślny adres `0.0.0.0` | zawsze `-a 127.0.0.1` (robi to `instancja.sh`) |
| `address already in use` na 4222 | inny projekt | własny port powyżej 20000, sprawdź `ss -ltn` |
| dane strumieni giną | brak `-sd` albo `store_dir` | katalog w projekcie |
| `Duplicate 'store_dir' configuration` | `-sd` w poleceniu i `store_dir` w pliku | jedno miejsce (skrypt z plikiem pomija `-sd`) |
| `Authorization Violation` | brak użytkownika w `CONNECT` | `NATS_USER`, `NATS_PASS` albo dane w URL klienta |
| `no responders` przy żądaniu `$JS.API` | JetStream wyłączony | `-js` albo blok `jetstream` w pliku |

Instancja działa po zamknięciu sesji — zatrzymaj ją (`instancja.sh stop`).

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/instancja.sh` | start (`start PORT [plik.conf]`, monitoring na PORT+1, `nats.env`) i zatrzymanie instancji |
| `scripts/nats-klient.py` | test pub/sub, kolejki JetStream i KV bez biblioteki NATS; wzór żądań `$JS.API` |
| `assets/nats-projekt.conf` | wzór konfiguracji projektu: nasłuch lokalny, limity JetStream, użytkownik z hasłem ze zmiennej |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nats-server` · danaco-id-0311 · plik `SKILL.md`
