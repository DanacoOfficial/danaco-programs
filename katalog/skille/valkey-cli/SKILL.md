---
name: valkey-cli
description: "Klient wiersza poleceń Valkey 9.1.2 i Redis: pojedyncze polecenia (GET, SET z EX, TTL, HGETALL, INCR), przegląd kluczy bez blokowania (--scan --pattern), masowy zapis (--pipe), wynik --json i --csv, największe klucze (--bigkeys, --memkeys), skrypty Lua (--eval), hasło przez VALKEYCLI_AUTH, gniazdo Unix (-s), kod błędu z -e. Używaj zawsze, gdy trzeba sprawdzić, czy Valkey lub Redis odpowiada, podejrzeć albo usunąć klucze pamięci podręcznej, sesji czy kolejki, odczytać TTL, policzyć klucze wzorca, załadować wiele kluczy naraz albo ustalić, co zjada pamięć. Serwer stawia valkey-server, pomiar wydajności robi valkey-benchmark."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie valkey-cli; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0235
  program: valkey-cli
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "9.1.2"
---

# valkey-cli

Klient Valkey 9.1.2 zgodny z Redis: wysyła polecenia do działającej instancji i zwraca odpowiedzi.
W skryptach pracuje bez trybu interaktywnego: polecenie w argumentach, wynik na wyjściu.

## Kiedy valkey-cli, a kiedy inny program

| Zadanie | Program |
|---|---|
| polecenie do instancji, przegląd kluczy, TTL, diagnoza pamięci | `valkey-cli` |
| uruchomienie albo konfiguracja instancji | `valkey-server` |
| żądania na sekundę i opóźnienia | `valkey-benchmark` |
| zapytania SQL | `psql`, `sqlite3`, `mariadb` |

## Połączenie

| Opcja | Znaczenie |
|---|---|
| `-h HOST -p PORT` | domyślnie `127.0.0.1:6379` — zawsze podawaj port instancji projektu |
| `-s ŚCIEŻKA` | gniazdo Unix (zastępuje host i port) |
| `-u valkey://default:HASŁO@host:port/0` | adres URI; `valkeys://` dla TLS |
| `VALKEYCLI_AUTH=…` | hasło ze zmiennej; `-a` widać w `ps` i wypisuje ostrzeżenie |
| `-n N` | numer bazy |
| `-e` | kod wyjścia 1, gdy polecenie zwróci błąd |

Na danaco-nexus `127.0.0.1:16379` i usługa `danaco-nexus-valkey` to produkcja. Polecenia
modyfikujące (`DEL`, `FLUSHDB`, `CONFIG SET`) wysyłaj wyłącznie do instancji, którą sam uruchomiłeś
albo której właściciel to zlecił.

## Zasady i pułapki

1. **Bez `-e` błąd polecenia daje kod 0.** `ERR value is not an integer` trafia na wyjście, a skrypt
   z `set -e` idzie dalej. W skryptach zawsze `valkey-cli -e …` (przepis 1).
2. **`--scan --pattern`, nie `KEYS`.** `KEYS` przeszukuje całą przestrzeń w jednym poleceniu i blokuje
   serwer (ok. 180 ms na milionie kluczy); `--scan` idzie małymi krokami.
3. **Polskie litery.** Wyjście surowe (domyślne poza terminalem) i `--json` pokazują `Łódź`; `--csv`
   i `--no-raw` zamieniają bajty UTF-8 na `\xc5\x81…` (przepis 3).
4. **TTL:** `-1` — klucz bez wygaśnięcia, `-2` — klucza nie ma.
5. **`--pipe` przyjmuje protokół** (polecenia zakończone `\r\n`) i raportuje `errors: N, replies: M`;
   błędy w środku nie przerywają przesyłu, więc sprawdzaj `errors: 0`.
6. **`--eval plik klucze , argumenty`** — przecinek otoczony spacjami oddziela `KEYS` od `ARGV`.
7. **Usuwanie wzorcem** rób partiami: `--scan --pattern 'x:*' | xargs -r -n 500 valkey-cli -p PORT unlink`
   (`UNLINK` zwalnia pamięć w tle, `DEL` blokuje przy dużych kluczach).

## Przepisy

Każdy przepis uruchamia instancję próbną skryptem `scripts/valkey-probny.sh` w pustym katalogu
(porty 17410–17414, tylko 127.0.0.1, bez zapisu na dysk) i zatrzymuje ją pułapką `trap … EXIT`.

### Przepis 1: TTL, kody wyjścia i -e

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17410' EXIT
sh $S/valkey-probny.sh start 17410
valkey-cli -p 17410 set sesja:abc dane EX 60
echo "ttl=$(valkey-cli -p 17410 ttl sesja:abc) brak=$(valkey-cli -p 17410 ttl nie-ma)"
valkey-cli -p 17410 incr sesja:abc > /dev/null; echo "bez -e kod=$?"
valkey-cli -e -p 17410 incr sesja:abc > /dev/null 2>&1 || echo "z -e kod=$?"
# oczekiwane: ttl=60 brak=-2
# oczekiwane: bez -e kod=0
# oczekiwane: z -e kod=1
```

### Przepis 2: masowy zapis --pipe i przegląd --scan

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17411' EXIT
sh $S/valkey-probny.sh start 17411
for i in $(seq 1 300); do printf 'SET sesja:%d x\r\n' "$i"; done | valkey-cli -p 17411 --pipe | grep errors
echo "pasuje=$(valkey-cli -p 17411 --scan --pattern 'sesja:1?' | wc -l)"
valkey-cli -p 17411 --scan --pattern 'sesja:2*' | xargs -r -n 50 valkey-cli -p 17411 unlink > /dev/null
echo "zostalo=$(valkey-cli -p 17411 dbsize)"
# oczekiwane: errors: 0, replies: 300
# oczekiwane: pasuje=10
# oczekiwane: zostalo=189
```

### Przepis 3: hash, JSON i polskie litery

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17412' EXIT
sh $S/valkey-probny.sh start 17412
valkey-cli -p 17412 hset klient:7 nazwa "Łódź Sp. z o.o." miasto Łódź > /dev/null
valkey-cli -p 17412 --json hgetall klient:7
valkey-cli -p 17412 --csv hgetall klient:7
# oczekiwane: {"nazwa":"Łódź Sp. z o.o.","miasto":"Łódź"}
# oczekiwane: \xc5\x81\xc3\xb3d\xc5\xba
```

### Przepis 4: największe klucze

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17413' EXIT
sh $S/valkey-probny.sh start 17413
valkey-cli -p 17413 rpush duza $(seq 1 2000) > /dev/null
valkey-cli -p 17413 hset maly a 1 > /dev/null
valkey-cli -p 17413 --bigkeys 2>&1 | grep '^Biggest'
valkey-cli -p 17413 memory usage duza
# oczekiwane: Biggest   list found '"duza"' has 2000 items
```

`--memkeys` daje to samo zestawienie w bajtach; `MEMORY USAGE klucz` mierzy jeden klucz.

### Przepis 5: hasło ze zmiennej, -x i skrypt Lua

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17414' EXIT
sh $S/valkey-probny.sh start 17414 --requirepass proba-17414
valkey-cli -p 17414 ping
export VALKEYCLI_AUTH=proba-17414
printf 'treść z pliku' | valkey-cli -p 17414 -x set plik > /dev/null
valkey-cli -p 17414 get plik
printf "return redis.call('INCRBY', KEYS[1], ARGV[1])\n" > inc.lua
valkey-cli -p 17414 --eval inc.lua licznik , 5 > /dev/null
valkey-cli -p 17414 --eval inc.lua licznik , 5
# opcja-spoza-pomocy: --requirepass — dyrektywa valkey.conf przekazana do valkey-server przez skrypt
# oczekiwane: NOAUTH Authentication required
# oczekiwane: treść z pliku
# oczekiwane: 10
```

### Przepis 6: instancja projektu przez gniazdo

```bash przepis-bez-uruchomienia
# powód: wymaga działającej instancji projektu i jej hasła
VALKEYCLI_AUTH="$(cat /danaco-nexus/danaco-projects/sklep/valkey/haslo)" valkey-cli -e -s /danaco-nexus/danaco-projects/sklep/valkey/valkey.sock info memory
```

## Diagnoza w skrócie

| Pytanie | Polecenie |
|---|---|
| czy odpowiada | `valkey-cli -p PORT ping` (PONG; NOAUTH = potrzebne hasło) |
| ile kluczy | `dbsize`; wzorcem `--scan --pattern 'x:*' \| wc -l` |
| zużycie pamięci | `info memory` (`used_memory_human`, `maxmemory_human`), `--memkeys` |
| wyrzucone i wygasłe | `info stats` (`evicted_keys`, `expired_keys`) |
| wolne polecenia | `slowlog get 10` |
| opóźnienie | `--latency` poza terminalem mierzy 1 s i kończy |

## Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `scripts/valkey-probny.sh` | gdy potrzebujesz instancji próbnej: `start PORT [opcje valkey-server]`, `stop PORT` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `valkey-cli` · danaco-id-0235 · plik `SKILL.md`
