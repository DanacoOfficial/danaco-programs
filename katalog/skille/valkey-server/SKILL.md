---
name: valkey-server
description: "Uruchamia serwer Valkey 9.1.2, magazyn klucz-wartość w pamięci zgodny z Redis (protokół RESP, te same biblioteki klientów): pamięć podręczna z TTL, sesje, kolejki zadań (Celery, BullMQ, RQ), liczniki i limity zapytań, rankingi, pub/sub. Sięgaj po ten skill zawsze, gdy trzeba postawić instancję Redis lub Valkey dla projektu albo testu, ustawić limit pamięci i politykę wyrzucania, hasło, trwałość RDB lub AOF, gniazdo Unix zamiast TCP, albo zdiagnozować błąd OOM, utratę danych po restarcie czy zajęty port. Klientem jest valkey-cli, pomiarem wydajności valkey-benchmark; trwałe dane relacyjne trzymaj w PostgreSQL."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie valkey-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0236
  program: valkey-server
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "9.1.2"
---

# valkey-server

Serwer Valkey 9.1.2: magazyn klucz-wartość w pamięci, otwarta kontynuacja Redis
od 2024 r. Klienci i biblioteki pisane pod Redis (`redis-py`, `ioredis`,
`predis`) łączą się z nim bez zmian. Ten plik mówi, jak postawić własną instancję, jak ją
zabezpieczyć i zatrzymać oraz jakie ustawienia decydują o utracie danych.

## 1. Kiedy `valkey-server`, a kiedy inny program

| Zadanie | Program |
|---|---|
| pamięć podręczna z TTL, sesje, liczniki, kolejka zadań, ranking, pub/sub | `valkey-server` |
| polecenia do działającej instancji, przegląd kluczy, diagnoza pamięci | `valkey-cli` (skill `valkey-cli`) |
| pomiar żądań na sekundę i opóźnień | `valkey-benchmark` (skill `valkey-benchmark`) |
| dane biznesowe, relacje, transakcje z wycofaniem | PostgreSQL (`postgres`, `psql`) |
| wyszukiwanie pełnotekstowe | `meilisearch`, `typesense-server` |
| wyszukiwanie wektorowe | `qdrant` |

Valkey trzyma wszystko w RAM-ie. Nawet z RDB lub AOF restart albo awaria może zgubić ostatnie zapisy,
dlatego nie jest jedynym źródłem prawdy dla danych, których nie da się odtworzyć.

## 2. Na danaco-nexus

- Polecenie: `/danaco-nexus/danaco-programs/bin/valkey-server` (nakładka na
  `/danaco-nexus/danaco-programs/serwery/valkey/bin/valkey-server`), wersja `Valkey server v=9.1.2`.
- Produkcja: usługa `danaco-nexus-valkey.service` (gniazdo w katalogu usługi) i instancja na
  `127.0.0.1:16379` (stan z 2026-10-10). Nie łącz się z nimi testowo i nie używaj tych portów.
- Własna instancja: port przydzielony projektowi albo zadaniu, `--bind 127.0.0.1`, `--dir` w katalogu
  projektu lub `$TMPDIR`. Przed startem `ss -ltn` pokazuje, czy port jest wolny.
- Na zwykłym koncie bez sudo w dzienniku pojawia się ostrzeżenie o `vm.overcommit_memory`; dotyczy
  zapisu w tle przy braku pamięci i nie przeszkadza w próbach.

## 3. Składnia

```bash
valkey-server [plik.conf] [--dyrektywa wartość ...]
echo 'maxmemory 128mb' | valkey-server -        # konfiguracja ze standardowego wejścia
# opcja-spoza-pomocy: --daemonize — dyrektywa daemonize z valkey.conf
# opcja-spoza-pomocy: --pidfile — dyrektywa pidfile z valkey.conf
# opcja-spoza-pomocy: --logfile — dyrektywa logfile z valkey.conf
valkey-server --check-system                    # kontrola ustawień systemu
```

`--help` wymienia tylko tryby uruchomienia. Każda dyrektywa pliku `valkey.conf` działa też jako opcja
`--dyrektywa wartość`, a opcje po pliku konfiguracji nadpisują jego wartości. Najważniejsze:

| Dyrektywa | Znaczenie |
|---|---|
| `--port N` | port TCP; `0` wyłącza TCP (wtedy tylko gniazdo) |
| `--bind 127.0.0.1` | adres nasłuchu; bez niego instancja słucha na wszystkich interfejsach |
| `--unixsocket ŚCIEŻKA`, `--unixsocketperm 700` | gniazdo Unix i jego prawa |
| `--dir KATALOG` | katalog `dump.rdb` i `appendonlydir`; domyślnie bieżący |
| `--save ''` / `--save '3600 1 300 100'` | migawki RDB wyłączone albo progi „sekundy zmiany” |
| `--appendonly yes` | dziennik AOF: każdy zapis trafia na dysk (domyślnie co sekundę) |
| `--maxmemory 256mb` | twardy limit pamięci na dane |
| `--maxmemory-policy allkeys-lru` | co robić po przekroczeniu limitu (domyślnie `noeviction`) |
| `--requirepass HASŁO` | hasło użytkownika `default` |
| `--daemonize yes`, `--pidfile`, `--logfile` | praca w tle z plikiem PID i dziennikiem |

## 4. Zasady i pułapki

1. **Zawsze `--bind 127.0.0.1` i własny port.** Bez `--bind` instancja bez hasła jest dostępna
   z sieci, a każdy, kto się połączy, może czytać i kasować dane.
2. **Zawsze `--dir`.** Bez niego `dump.rdb` powstaje w bieżącym katalogu procesu, a po restarcie
   z innego katalogu serwer startuje pusty — wygląda to jak utrata danych.
3. **Limit pamięci z polityką.** Bez `--maxmemory` pamięć podręczna rośnie do wyczerpania RAM-u
   współdzielonego serwera. Z limitem i domyślnym `noeviction` zapisy po przekroczeniu kończą się
   błędem `OOM command not allowed` (przepis 2). Dla pamięci podręcznej ustaw `allkeys-lru` albo
   `allkeys-lfu`; dla kolejek i sesji, których nie wolno zgubić, zostaw `noeviction` i obsłuż OOM.
4. **Limit sprawdzany na początku polecenia.** Jeden skrypt Lua albo duży `MSET` może przekroczyć
   `maxmemory` kilkukrotnie; dziel duże wsady.
5. **Trwałość wybieraj świadomie.** `--save ''` i `--appendonly no` to czysta pamięć (restart = pusto).
   RDB zapisuje migawki co próg; zmiany po ostatniej migawce giną przy awarii. AOF (`--appendonly yes`)
   gubi najwyżej ok. sekundę zapisów (przepis 5).
6. **Hasło nie w wierszu poleceń klienta.** `--requirepass` w poleceniu serwera widać w `ps`;
   w projekcie trzymaj je w pliku konfiguracji z prawami 600, a klientom podawaj przez
   `VALKEYCLI_AUTH` (skill `valkey-cli`).
7. **Zatrzymuj po pracy.** Osierocony proces trzyma port i pamięć. `valkey-cli -p PORT shutdown nosave`
   albo `kill` po PID z `--pidfile`; nie `pkill -f valkey`, bo trafi w produkcję.
8. **Jedno polecenie naraz.** Polecenia na danych wykonuje jeden wątek; `KEYS *`, wielki `SORT` albo
   długi skrypt Lua blokują wszystkich klientów. Do przeglądu kluczy `SCAN` (skill `valkey-cli`).

## 5. Przepisy

Każdy przepis zakłada instancję w pustym katalogu na własnym porcie (17400–17405) skryptem
`scripts/valkey-probny.sh` i zatrzymuje ją pułapką `trap ... EXIT`, także po błędzie.

### Przepis 1: instancja próbna i odpowiedź

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17400' EXIT
sh $S/valkey-probny.sh start 17400
valkey-cli -p 17400 ping
valkey-cli -p 17400 info server | grep -E '^(valkey_version|tcp_port)'
# oczekiwane: PONG
# oczekiwane: valkey_version:9.1.2
# oczekiwane: tcp_port:17400
```

### Przepis 2: limit pamięci, `noeviction` i `allkeys-lru`

Skrypt Lua wstawia 20 000 kluczy mimo limitu 2 MB (limit sprawdzany na początku polecenia). Następny
zapis przy `noeviction` dostaje OOM; po zmianie polityki serwer wyrzuca stare klucze.

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17401' EXIT
sh $S/valkey-probny.sh start 17401 --maxmemory 2mb --maxmemory-policy noeviction
valkey-cli -p 17401 eval "for i=1,20000 do redis.call('SET','k'..i,string.rep('x',100)) end return 1" 0
valkey-cli -p 17401 set nowy 1
valkey-cli -p 17401 config set maxmemory-policy allkeys-lru
valkey-cli -p 17401 set nowy 1
valkey-cli -p 17401 info stats | grep -E '^evicted_keys:[1-9]' && echo wyrzucono-klucze
# oczekiwane: OOM command not allowed
# oczekiwane: wyrzucono-klucze
```

### Przepis 3: migawka RDB przetrwa restart, pamięć bez migawki nie

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17402' EXIT
sh $S/valkey-probny.sh start 17402
valkey-cli -p 17402 mset a 1 b 2 c 3 > /dev/null
valkey-cli -p 17402 save
sh $S/valkey-probny.sh stop 17402
sh $S/valkey-probny.sh start 17402
echo "po restarcie: $(valkey-cli -p 17402 dbsize)"
# oczekiwane: OK
# oczekiwane: po restarcie: 3
```

Bez `save` (albo progu `--save`) ten sam restart daje `dbsize` równe 0.

### Przepis 4: hasło

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17403' EXIT
printf 'requirepass proba-hasla-17403\n' > valkey.conf
chmod 600 valkey.conf
sh $S/valkey-probny.sh start 17403 --include "$PWD/valkey.conf"
valkey-cli -p 17403 ping
VALKEYCLI_AUTH=proba-hasla-17403 valkey-cli -p 17403 ping
# opcja-spoza-pomocy: --include — dyrektywa include z valkey.conf
# oczekiwane: NOAUTH Authentication required
# oczekiwane: PONG
```

### Przepis 5: AOF zachowuje zapisy bez ręcznej migawki

```bash przepis
S=$SKILL_DIR/scripts
trap 'sh $S/valkey-probny.sh stop 17404' EXIT
sh $S/valkey-probny.sh start 17404 --appendonly yes
valkey-cli -p 17404 rpush kolejka z1 z2 z3 > /dev/null
sh $S/valkey-probny.sh stop 17404
sh $S/valkey-probny.sh start 17404 --appendonly yes
valkey-cli -p 17404 llen kolejka
grep -o 'DB loaded from append only file' valkey-17404.log | head -1
# oczekiwane: 3
# oczekiwane: DB loaded from append only file
```

### Przepis 6: tylko gniazdo Unix, bez TCP

`--port 0` wyłącza nasłuch TCP; dostęp mają tylko procesy z prawem do gniazda.

```bash przepis
valkey-server --port 0 --unixsocket "$PWD/v.sock" --unixsocketperm 700 --dir "$PWD" --save '' --daemonize yes --pidfile "$PWD/v.pid" --logfile "$PWD/v.log"
trap 'kill "$(cat v.pid)" 2> /dev/null' EXIT
sleep 0.5
valkey-cli -s "$PWD/v.sock" ping
valkey-cli -s "$PWD/v.sock" config get port
# opcja-spoza-pomocy: --port — dyrektywa port z valkey.conf
# opcja-spoza-pomocy: --unixsocket — dyrektywa unixsocket z valkey.conf
# opcja-spoza-pomocy: --unixsocketperm — dyrektywa unixsocketperm z valkey.conf
# opcja-spoza-pomocy: --dir — dyrektywa dir z valkey.conf
# opcja-spoza-pomocy: --save — dyrektywa save z valkey.conf
# opcja-spoza-pomocy: --daemonize — dyrektywa daemonize z valkey.conf
# opcja-spoza-pomocy: --pidfile — dyrektywa pidfile z valkey.conf
# opcja-spoza-pomocy: --logfile — dyrektywa logfile z valkey.conf
# oczekiwane: PONG
# oczekiwane: port
```

## 6. Instancja dla projektu

Wzór konfiguracji leży w `assets/valkey-projekt.conf` (port, `bind`, `dir`, limit pamięci z polityką,
progi migawek, hasło).

```bash
# opcja-spoza-pomocy: --daemonize — dyrektywa daemonize z valkey.conf
# opcja-spoza-pomocy: --pidfile — dyrektywa pidfile z valkey.conf
# opcja-spoza-pomocy: --logfile — dyrektywa logfile z valkey.conf
cd /danaco-nexus/danaco-projects/sklep/valkey
cp "$SKILL_DIR/assets/valkey-projekt.conf" valkey.conf && chmod 600 valkey.conf   # potem edytuj port, dir, hasło
valkey-server valkey.conf --daemonize yes --pidfile "$PWD/valkey.pid" --logfile "$PWD/valkey.log"
```

Port 17499 zastąp portem przydzielonym projektowi. Przed oddaniem: `ping`, `config get maxmemory*`,
`info persistence` (czas ostatniej migawki), test restartu z odczytem znanego klucza.

## 7. Diagnoza

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `OOM command not allowed` | `maxmemory` z polityką `noeviction` | `allkeys-lru` dla pamięci podręcznej albo większy limit |
| po restarcie pusto | `--save ''`, inny `--dir` albo brak `save` przed zatrzymaniem | stały `--dir`, progi `save` albo `appendonly yes` |
| `Address already in use` | port zajęty (np. produkcja) | inny port; `ss -ltn` |
| `NOAUTH Authentication required` | instancja z hasłem | `VALKEYCLI_AUTH` w kliencie |
| serwer „zamula” | długie polecenie (`KEYS`, Lua) | `SLOWLOG GET 10`, `SCAN` zamiast `KEYS` |
| ostrzeżenie `overcommit_memory` | ustawienie jądra | bez znaczenia dla prób; produkcję ustawia administrator |

## 8. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `assets/valkey-projekt.conf` | gdy stawiasz trwałą instancję projektu: wzór pliku konfiguracji do skopiowania i uzupełnienia |
| `scripts/valkey-probny.sh` | gdy potrzebujesz instancji próbnej w bieżącym katalogu (start z kontrolą portu i gotowości, stop po PID); używany we wszystkich przepisach poza szóstym |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `valkey-server` · danaco-id-0236 · plik `SKILL.md`
