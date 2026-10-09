---
name: docker
description: "docker: klient demona Docker 29.1.3 (docker.io) do diagnozy kontenerów na hoście danaco-nexus i przez SSH na danaco-server: lista i stan kontenerów (ps -a --format), inspect (State, RestartCount, Health, OOMKilled, kod wyjścia), dzienniki kontenera (logs --since --tail), zużycie zasobów (stats --no-stream), zajętość dysku (system df), zdarzenia (events --since --until) i projekty Compose (compose ls, compose ps, compose config). Sięgaj po ten skill przy zleceniach: dlaczego kontener się restartuje, kontener niezdrowy albo zabity przez OOM, co zajmuje miejsce w dockerze, pokaż logi kontenera, które projekty compose działają, sprawdź plik compose. Operacje zmieniające (rm, prune, restart, stop, compose down) wolno tylko opisać jako ostrzeżenie, nie wykonywać; kontenery rootless bez demona to osobny program podman."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program docker (docker.io, Moby): Apache-2.0"
compatibility: "danaco-nexus: uruchamianie po nazwie docker, konto admin w grupie docker (bez sudo); danaco-server: ssh danaco-server docker (ta sama wersja 29.1.3); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1211
  program: docker
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "29.1.3"
---

# docker — diagnoza kontenerów na hoście

Polecenie `docker` to klient demona `dockerd`. Na serwerach Danaco służy asystentowi diagnostyki do
odpowiedzi na pytania: które kontenery działają, które padły i dlaczego, czy kontener jest zdrowy, czy
zabił go brak pamięci (OOM), co pisze w dziennikach, ile zasobów zużywa i co zajmuje miejsce na dysku.

Najważniejsza wiedza: na tym hoście kontenery należą do projektów produkcyjnych i przedsionkowych
(Compose), więc diagnoza jest **wyłącznie odczytem**. Polecenia zmieniające stan (`docker rm`, `docker
stop`, `docker restart`, `docker system prune`, `docker compose down`) opisujesz Właścicielowi jako
ostrzeżenie z przewidywanym skutkiem, ale ich nie wykonujesz. Druga rzecz: `docker events` sięga tylko do
bufora demona (około 256 ostatnich zdarzeń), który kontrole zdrowia zapełniają w ciągu minut; historię
awarii czytasz z `docker inspect` (`FinishedAt`, `ExitCode`) i z dziennika usługi `docker` w journalu.

Ten plik jest rdzeniem paczki: mówi, kiedy użyć `docker`, jak czytać stan, jakie są pułapki i gdzie są
szczegóły. Pliki tematyczne i skrypty są wymienione w sekcji „Pliki paczki” na końcu.

## 1. Do czego służy `docker` w diagnostyce

- Lista wszystkich kontenerów ze stanem i projektem Compose (`docker ps -a --format`).
- Przyczyna zatrzymania kontenera: kod wyjścia, OOM, czas zakończenia (`docker inspect`).
- Pętla restartów i licznik `RestartCount`, polityka restartu.
- Stan kontroli zdrowia (`healthy`, `unhealthy`, `starting`) i wynik ostatnich prób.
- Dzienniki kontenera z ograniczeniem czasu i liczby wierszy (`docker logs --since --tail`).
- Chwilowe zużycie CPU, pamięci i procesów (`docker stats --no-stream`).
- Zajętość dysku przez obrazy, kontenery, wolumeny i pamięć budowania (`docker system df`).
- Projekty Compose i ich usługi (`docker compose ls`, `docker compose ps`), sprawdzenie pliku Compose
  bez uruchamiania (`docker compose config`).

## 2. Kiedy inny program zamiast `docker`

| Zadanie | Program | Dlaczego |
|---|---|---|
| Kontenery rootless konta, bez demona | `podman` | osobny program, osobny magazyn obrazów per konto |
| Historia awarii sprzed wielu godzin | `journalctl -u docker` (sudo) | bufor `docker events` jest krótki |
| Procesy w kontenerze widziane z hosta | `ps`, `top -b -n 1` | `docker top` pokazuje to samo, ale tylko dla jednego kontenera |
| Reguły zapory, które tworzy docker | `nft`, `iptables` (sudo) | docker tylko je zakłada, nie pokazuje |
| Zajętość katalogu danych dockera na dysku | `dust`, `du` (sudo) | `system df` liczy logicznie, nie bloki |
| Podatności obrazu | `trivy` | docker nie skanuje obrazów |
| Uruchomienie własnej próby w kontenerze | `podman` | nie zakładaj kontenerów w demonie produkcyjnym |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość (sprawdzone 09.10.2026) |
|---|---|
| Polecenie | `docker`, plik `/danaco-nexus/danaco-programs/bin/docker` → `/usr/bin/docker` |
| Pakiet | `docker.io` 29.1.3-0ubuntu4.1, API 1.52 (minimum 1.44), Go 1.24.13 |
| Compose | wtyczka `docker compose` 2.40.3 (pakiet `docker-compose-v2`) |
| Środowisko uruchomieniowe | containerd 2.2.2, runc 1.4.0, docker-init 0.19.0 |
| Demon | usługa `docker` aktywna, gniazdo `/var/run/docker.sock` (`root:docker`, 0660) |
| Dostęp | konto `admin` w grupie `docker` — bez sudo; konto bez grupy dostaje `permission denied` na gnieździe |
| Konfiguracja | `/etc/docker/daemon.json`: `data-root` `/danaco-nexus/danaco-cache/docker`, `ip` `127.0.0.1`, `log-driver` `local` (20m × 3) |
| Sterownik magazynu | `overlayfs`, cgroup `systemd`, profile `apparmor` i `seccomp` |
| Dział katalogu | devops |
| danaco-server | `/usr/bin/docker` 29.1.3, Compose 2.40.3, `data-root` `/danaco-server/danaco-cache/containers/docker`, `log-driver` `json-file`, `live-restore` |

Dostęp do gniazda dockera jest równoważny uprawnieniom roota na hoście. Konto z grupą `docker` może
uruchomić kontener z zamontowanym `/`, dlatego asystent diagnostyki trzyma się poleceń odczytu.

Wyniki pracy (raporty, zrzuty `inspect`) zapisuj w katalogu projektu albo w `$TMPDIR`. Katalog domowy
konta jest zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 4. Szybki start

```bash
docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Label "com.docker.compose.project"}}'
bash $SKILL_DIR/scripts/przeglad-kontenerow.sh --tylko-problemy
docker inspect --format '{{.State.Status}} kod={{.State.ExitCode}} oom={{.State.OOMKilled}} restarty={{.RestartCount}}' NAZWA
docker logs --since 30m --tail 100 -t NAZWA
docker system df
```

Pierwsze polecenie pokazuje wszystkie kontenery z projektem Compose, drugie wypisuje tylko te z
problemem, trzecie mówi, jak zakończył się konkretny kontener, czwarte daje ostatnie wiersze dziennika z
czasem, piąte pokazuje zajętość dysku.

## 5. Polecenia odczytu i ich najważniejsze opcje

| Polecenie | Opcje | Co daje |
|---|---|---|
| `docker ps` | `-a`, `--format`, `--filter`, `--no-trunc`, `-s` | lista kontenerów; `-a` także zatrzymane |
| `docker inspect` | `--format`, `--type`, `-s` | pełny opis obiektu w JSON albo wybrane pola szablonem Go |
| `docker logs` | `--since`, `--until`, `--tail`, `-t`, `--details` | dziennik kontenera (stdout i stderr) |
| `docker stats` | `--no-stream`, `--format`, `-a` | chwilowe CPU, pamięć, sieć, dysk, PIDs |
| `docker system df` | `-v`, `--format` | zajętość obrazów, kontenerów, wolumenów, pamięci budowania |
| `docker events` | `--since`, `--until`, `--filter`, `--format` | zdarzenia demona; bez `--until` czeka bez końca |
| `docker top` | `NAZWA [opcje ps]` | procesy w kontenerze |
| `docker port` | `NAZWA` | opublikowane porty |
| `docker network ls`, `docker volume ls`, `docker image ls` | `--format`, `--filter` | sieci, wolumeny, obrazy |
| `docker compose ls` | `-a`, `--format json` | projekty Compose; bez `-a` tylko działające |
| `docker compose ps` | `-p PROJEKT`, `-a`, `--format` | usługi jednego projektu ze stanem i zdrowiem |
| `docker compose config` | `-f PLIK`, `--services`, `--quiet` | sprawdzenie i rozwinięcie pliku Compose bez uruchamiania |
| `docker version`, `docker info` | `--format` | wersje klienta i demona, konfiguracja demona |

Szablon `--format` to składnia Go: `{{.Pole}}`, `{{json .State}}`, `{{index .Config.Labels "klucz"}}`,
`{{if .State.Health}}…{{end}}`. Słowo `table` na początku dodaje nagłówek kolumn.

## 6. Stan kontenera: co czytać w `inspect`

| Pole | Znaczenie | Na co patrzeć |
|---|---|---|
| `.State.Status` | `created`, `running`, `restarting`, `exited`, `paused`, `dead` | `restarting` = pętla restartów |
| `.State.ExitCode` | kod ostatniego zakończenia | 137 = SIGKILL, 143 = SIGTERM, 1 = błąd aplikacji |
| `.State.OOMKilled` | czy jądro zabiło proces z braku pamięci | `true` przy kodzie 137 = limit pamięci |
| `.State.StartedAt`, `.State.FinishedAt` | czas startu i zakończenia (UTC) | porównaj z dziennikiem usługi |
| `.State.Error` | błąd demona przy starcie | np. brak obrazu, port zajęty |
| `.RestartCount` | liczba restartów wykonanych przez politykę | rośnie przy pętli |
| `.HostConfig.RestartPolicy.Name` | `no`, `always`, `unless-stopped`, `on-failure` | `unless-stopped` + `exited` = zatrzymany ręcznie |
| `.State.Health.Status` | `starting`, `healthy`, `unhealthy` | po zatrzymaniu zostaje ostatni stan |
| `.State.Health.FailingStreak` | liczba kolejnych nieudanych prób | > 0 przy `healthy` = kłopoty w toku |
| `.State.Health.Log` | ostatnie wyniki kontroli zdrowia (do 5) | pole `Output` mówi, dlaczego próba padła |
| `.HostConfig.Memory` | limit pamięci w bajtach (0 = brak) | porównaj ze `stats` |
| `.HostConfig.LogConfig.Type` | sterownik dziennika | `local` i `json-file` obsługują `docker logs` |

Tabela kodów wyjścia, sygnałów i przyczyn: `references/diagnoza-kontenerow.md`.

## 7. Zmierzone zachowania na danaco-nexus

| Sytuacja | Wynik |
|---|---|
| `docker ps -a` | 40 kontenerów, 13 działających, 4 projekty Compose (`docker compose ls -a`) |
| kontener zatrzymany przez `docker stop` | `Exited (143)`, polityka `unless-stopped` go nie wznawia |
| kontener zabity po upływie czasu zatrzymania | `Exited (137)`, `OOMKilled=false` |
| zatrzymany kontener z kontrolą zdrowia | `Health.Status` zostaje `unhealthy` — to nie jest awaria |
| `docker events --since 720h --until 0s` | 244 zdarzenia, wszystkie z ostatniej minuty (`exec_*` kontroli zdrowia) |
| `docker system df` | obrazy 48 GB, z tego 16,7 GB do odzyskania; wolumeny 984 MB |
| `docker compose ls` bez `-a` | tylko projekty z działającymi usługami |
| `docker stats --no-stream` | jedna próbka po ok. 2 s, potem koniec |
| `docker compose config --quiet` na poprawnym pliku | brak wyjścia, kod 0 |
| konto bez grupy `docker` | `permission denied while trying to connect to the docker API` |

## 8. Pułapki

1. **Bufor zdarzeń jest krótki.** `docker events --since 24h` nie pokazuje awarii sprzed doby, bo demon
   trzyma tylko ostatnie zdarzenia, a kontrole zdrowia (`exec_create`, `exec_start`, `exec_die`) wypełniają
   go w kilka minut. Do historii: `docker inspect` i `sudo journalctl -u docker --since ...`.
2. **`docker events` bez `--until` nie kończy się.** W sesji agenta zawsze podawaj `--until 0s` (albo
   `timeout`), inaczej polecenie zawiesi pracę.
3. **`docker logs` bez `--tail` wypisze cały dziennik.** Przy sterowniku `local` to do 60 MB na kontener.
4. **Stan `unhealthy` zatrzymanego kontenera** jest pozostałością po ostatniej próbie, nie dowodem awarii.
5. **Kod 137 nie zawsze oznacza OOM.** Sprawdź `OOMKilled`; `false` przy 137 to zwykle zabicie po czasie
   zatrzymania albo `docker kill`.
6. **`docker compose ls` bez `-a` ukrywa projekty zatrzymane.**
7. **Porty opublikowane przez docker omijają reguły ufw** (łańcuchy `DOCKER` w tablicy `nat`). Na obu
   serwerach demon ma `"ip": "127.0.0.1"`, więc port bez adresu w `ports:` słucha tylko lokalnie; adres
   `0.0.0.0` w pliku Compose wystawia usługę na świat mimo zapory.
8. **`docker system df` nie mówi, ile zajmuje katalog na dysku** — warstwy współdzielone liczy raz,
   dzienniki kontenerów pomija. Do bloków dyskowych: `sudo dust /danaco-nexus/danaco-cache/docker`.
9. **Nie zakładaj kontenerów prób w demonie produkcyjnym.** Do prób służy `podman` (rootless).

Więcej pułapek z objawami: `references/diagnoza-kontenerow.md` i `references/zajetosc-i-operacje.md`.

## 9. Skrypty paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/przeglad-kontenerow.sh` | `[--tylko-problemy]` | jedno wywołanie `docker inspect` dla wszystkich kontenerów; flaguje pętlę restartów, kod wyjścia różny od 0, OOM, `unhealthy` w działającym kontenerze, restarty; wiersze `kontenery razem:` i `kontrola zakończona:` |
| `scripts/zdarzenia-okno.sh` | `OD [DO]` | zdarzenia kontenerów z zamkniętego okna, z liczbą zdarzeń `exec` i faktycznym początkiem danych w buforze |

Oba skrypty tylko czytają. Kod 2 ze skryptu przeglądu oznacza brak dostępu do demona.

## 10. Przepisy

Wszystkie przepisy uruchamiane tylko czytają stan demona albo plik z `assets/`; nie tworzą, nie
zatrzymują i nie usuwają kontenerów. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja klienta i demona

```bash przepis
docker version --format 'klient {{.Client.Version}} demon {{.Server.Version}} api {{.Server.APIVersion}}'
# oczekiwane: klient 29.1.3 demon 29.1.3
```

### Przepis 2: konfiguracja demona istotna dla diagnozy

```bash przepis
docker info --format 'magazyn={{.Driver}} dziennik={{.LoggingDriver}} cgroup={{.CgroupDriver}} katalog={{.DockerRootDir}}'
# oczekiwane: dziennik=local
```

### Przepis 3: wszystkie kontenery z projektem Compose

```bash przepis
docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Label "com.docker.compose.project"}}' | head -n 15
# oczekiwane: NAMES
```

### Przepis 4: przegląd problemów skryptem paczki

```bash przepis
bash $SKILL_DIR/scripts/przeglad-kontenerow.sh --tylko-problemy | tail -n 15
# oczekiwane: kontenery razem:
# oczekiwane: kontrola zakończona: problemów
```

### Przepis 5: stan pierwszego działającego kontenera

```bash przepis
nazwa=$(docker ps --format '{{.Names}}' | head -n 1)
if [ -n "$nazwa" ]; then
  docker inspect --format 'stan={{.State.Status}} kod={{.State.ExitCode}} oom={{.State.OOMKilled}} restarty={{.RestartCount}} polityka={{.HostConfig.RestartPolicy.Name}}' "$nazwa"
else
  echo "stan=brak działających kontenerów"
fi
# oczekiwane: stan=
```

### Przepis 6: zajętość dysku według typu

```bash przepis
# opcja-spoza-pomocy: --format — pomoc podpolecenia: docker system df --help
docker system df --format '{{.Type}}: {{.Size}} (do odzyskania {{.Reclaimable}})'
# oczekiwane: Images:
# oczekiwane: Local Volumes:
```

### Przepis 7: zdarzenia z ostatnich 10 minut

```bash przepis
bash $SKILL_DIR/scripts/zdarzenia-okno.sh 10m
# oczekiwane: zdarzeń kontenerów w oknie:
```

### Przepis 8: projekty Compose, także zatrzymane

```bash przepis
# opcja-spoza-pomocy: --format — pomoc podpolecenia: docker compose ls --help
docker compose ls -a --format json | python3 -I -c 'import json,sys; d=json.load(sys.stdin); print("projektów compose:", len(d)); [print(" ", p["Name"], p["Status"]) for p in d]'
# oczekiwane: projektów compose:
```

### Przepis 9: sprawdzenie pliku Compose bez uruchamiania

```bash przepis
# opcja-spoza-pomocy: --quiet — pomoc podpolecenia: docker compose config --help
# opcja-spoza-pomocy: --services — pomoc podpolecenia: docker compose config --help
docker compose -f $SKILL_DIR/assets/compose-proba.yaml config --quiet && echo "plik compose poprawny"
docker compose -f $SKILL_DIR/assets/compose-proba.yaml config --services | sort
# oczekiwane: plik compose poprawny
# oczekiwane: aplikacja
```

### Przepis 10: na jakim adresie usługa wystawi port

Rozwinięty plik pokazuje adres powiązania; `127.0.0.1` oznacza port tylko lokalny.

```bash przepis
docker compose -f $SKILL_DIR/assets/compose-proba.yaml config | grep -E 'host_ip|published|mem_limit'
# oczekiwane: host_ip: 127.0.0.1
```

### Przepis 11: chwilowe zużycie zasobów

```bash przepis
docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.PIDs}}' | head -n 8
echo "próbka stats zakończona"
```

### Przepis 12: ostatnie wiersze dziennika z czasem

```bash przepis
nazwa=$(docker ps --format '{{.Names}}' | head -n 1)
[ -n "$nazwa" ] && docker logs --since 30m --tail 3 -t "$nazwa" 2>&1 | cut -c1-160
echo "odczyt dziennika zakończony"
```

### Przepis 13: wynik ostatnich kontroli zdrowia

```bash przepis
nazwa=$(docker ps --filter health=healthy --format '{{.Names}}' | head -n 1)
if [ -n "$nazwa" ]; then
  docker inspect --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' "$nazwa" | head -n 3
fi
echo "zdrowie sprawdzone"
```

### Przepis 14: ten sam przegląd na danaco-server

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server i klucza konta admin
ssh -o BatchMode=yes danaco-server "docker ps -a --format '{{.Names}} {{.Status}}'; docker system df"
```

### Przepis 15: historia awarii z dziennika usługi

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) — konto admin nie należy do grup adm ani systemd-journal na danaco-nexus
sudo journalctl -u docker --since "24 hours ago" --no-pager -o short-iso | grep -iE 'oom|died|restart'
```

## 11. Wzorce użycia

| Chcę | Zapis |
|---|---|
| kontenery z problemem | `bash $SKILL_DIR/scripts/przeglad-kontenerow.sh --tylko-problemy` |
| tylko zatrzymane | `docker ps -a --filter status=exited --format '{{.Names}} {{.Status}}'` |
| tylko niezdrowe | `docker ps --filter health=unhealthy` |
| kontenery jednego projektu | `docker ps -a --filter label=com.docker.compose.project=PROJEKT` |
| dlaczego się zatrzymał | `docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}} {{.State.FinishedAt}} {{.State.Error}}' NAZWA` |
| cały stan w JSON | `docker inspect --format '{{json .State}}' NAZWA` |
| dziennik z okna czasu | `docker logs --since 2026-10-09T08:00:00 --until 2026-10-09T09:00:00 -t NAZWA` |
| ostatnie 200 wierszy | `docker logs --tail 200 NAZWA 2>&1` |
| limit pamięci | `docker inspect --format '{{.HostConfig.Memory}}' NAZWA` |
| zużycie teraz | `docker stats --no-stream` |
| usługi projektu | `docker compose -p PROJEKT ps -a` |
| pliki projektu Compose | `docker compose ls -a --format json` (pole `ConfigFiles`) |
| zajętość szczegółowo | `docker system df -v` |
| procesy w kontenerze | `docker top NAZWA` |

## 12. Najczęstsze objawy

| Objaw | Przyczyna | Co sprawdzić |
|---|---|---|
| `Restarting (1)` w kółko | aplikacja kończy się błędem przy starcie | `docker logs --tail 50`, `.State.ExitCode`, `.RestartCount` |
| `Exited (137)` i `OOMKilled=true` | przekroczony limit pamięci | `.HostConfig.Memory`, `docker stats`, `journalctl -k` (sudo) |
| `Exited (137)`, `OOMKilled=false` | `docker kill` albo przekroczony czas zatrzymania | `journalctl -u docker` (sudo), kto zatrzymał |
| `Exited (143)` | zwykłe zatrzymanie sygnałem SIGTERM | nie awaria; sprawdź, kto i kiedy (`FinishedAt`) |
| `unhealthy` w działającym | kontrola zdrowia zawodzi | `.State.Health.Log[].Output` |
| `Created`, nie wystartował | błąd demona przy starcie | `.State.Error` (port zajęty, brak wolumenu) |
| brak dziennika w `docker logs` | sterownik inny niż `local`, `json-file`, `journald` | `.HostConfig.LogConfig.Type` |
| `permission denied` na gnieździe | konto spoza grupy `docker` | `id`; nie zmieniaj grup bez polecenia |
| `events` nie pokazuje awarii | bufor zdarzeń przepełniony kontrolami zdrowia | `inspect` i `journalctl -u docker` |
| mało miejsca na dysku | stare obrazy, wolumeny bez kontenerów | `docker system df -v`, raport dla Właściciela |

## 13. Operacje zmieniające — tylko ostrzeżenie

Asystent diagnostyki ich nie wykonuje. Opisuje je w raporcie jako zalecenie dla Właściciela wraz ze
skutkiem; szczegóły w `references/zajetosc-i-operacje.md`.

| Polecenie | Skutek | Ryzyko |
|---|---|---|
| `docker restart NAZWA` | zatrzymanie i start kontenera | przerwa w usłudze, utrata stanu w pamięci |
| `docker stop NAZWA` | SIGTERM, po 10 s SIGKILL | usługa niedostępna do ręcznego startu |
| `docker rm NAZWA` | usunięcie kontenera i jego warstwy zapisu | utrata plików spoza wolumenów |
| `docker system prune` | usuwa zatrzymane kontenery, nieużywane sieci, obrazy wiszące | usuwa kontenery `migrate` potrzebne do diagnozy |
| `docker volume prune` | usuwa wolumeny bez kontenera | nieodwracalna utrata danych baz |
| `docker image prune -a` | usuwa obrazy bez kontenera | brak obrazu do szybkiego wycofania wersji |
| `docker compose down` | zatrzymuje i usuwa kontenery projektu | z `-v` usuwa też wolumeny |

## 14. Weryfikacja wyniku diagnozy

1. Lista kontenerów objęła zatrzymane (`-a`), nie tylko działające.
2. Dla każdego kontenera z problemem odczytano `ExitCode`, `OOMKilled`, `FinishedAt` i `RestartCount`.
3. Dziennik czytano z ograniczeniem (`--tail` albo `--since`), a fragment dołączono do raportu.
4. Przy kodzie 137 rozstrzygnięto, czy to OOM, czy zabicie sygnałem.
5. Przy `unhealthy` odczytano `Health.Log` i stan kontenera (działa czy zatrzymany).
6. Okno czasu zdarzeń porównano z faktycznym początkiem bufora (`zdarzenia-okno.sh`).
7. Żadne polecenie zmieniające nie zostało wykonane; zalecenia są w raporcie.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Dlaczego kontener się restartuje?” | `inspect` (`RestartCount`, `ExitCode`), `logs --tail 100`, polityka restartu |
| „Kontener zabity przez OOM?” | `inspect` (`OOMKilled`, `HostConfig.Memory`), `stats --no-stream`, `sudo journalctl -k` |
| „Co zajmuje miejsce w dockerze?” | `system df`, `system df -v`, lista obrazów bez kontenerów; zalecenie, bez `prune` |
| „Pokaż logi kontenera X z rana” | `logs --since … --until … -t X` |
| „Które projekty compose działają?” | `compose ls -a`, `compose -p P ps -a` |
| „Czy ten plik compose jest poprawny?” | `compose -f plik config --quiet`, `config --services` |
| „Czy usługa jest wystawiona na świat?” | `docker port`, `compose config` (`host_ip`), reguły w skillu `nft` |
| „To samo na danaco-server” | te same polecenia przez `ssh danaco-server` |

## 16. Praca na danaco-server

Na danaco-server jest ten sam `docker` 29.1.3 i Compose 2.40.3; konto `admin` należy tam do grupy
`docker`, więc polecenia odczytu działają przez SSH bez sudo:
`ssh -o BatchMode=yes danaco-server "docker ps -a --format '{{.Names}} {{.Status}}'"`. Różnice: sterownik
dziennika `json-file` (10m × 3), `live-restore` włączone (restart demona nie zatrzymuje kontenerów),
katalog danych `/danaco-server/danaco-cache/containers/docker`. Szczegóły i zestaw poleceń:
`references/compose-i-danaco-server.md`.

## 17. Raport z diagnozy

Raport dla Właściciela zawiera: host, czas odczytu (UTC), liczbę kontenerów (razem, działające, z
problemem), dla każdego problemu nazwę, projekt Compose, stan, kod wyjścia, OOM, liczbę restartów, czas
zakończenia, fragment dziennika i wniosek; zajętość dysku; zalecenia z opisem skutku i ryzyka oraz
wyraźną informację, że żadna operacja zmieniająca nie została wykonana.

## 18. Czego nie robić

- Nie wykonuj `docker rm`, `stop`, `restart`, `kill`, `prune`, `compose down`, `compose up`.
- Nie uruchamiaj kontenerów prób w demonie produkcyjnym (`docker run`); do prób jest `podman`.
- Nie uruchamiaj `docker events` ani `docker logs -f` bez warunku końca.
- Nie czytaj `docker inspect` całego kontenera do raportu bez filtra: zawiera zmienne środowiska, w
  tym hasła i tokeny. Wybieraj pola szablonem i nie przepisuj wartości `Config.Env`.
- Nie zmieniaj `/etc/docker/daemon.json` ani grup kont.
- Nie wnioskuj o awarii z samego `unhealthy` zatrzymanego kontenera.

## 19. Kolejność działań przy każdym zleceniu

1. Ustal host (danaco-nexus lokalnie, danaco-server przez SSH) i okno czasu problemu.
2. `przeglad-kontenerow.sh --tylko-problemy` — lista kandydatów.
3. Dla każdego kandydata `inspect` wybranych pól i `logs --tail`.
4. Przy podejrzeniu pamięci `stats --no-stream` i limit z `HostConfig.Memory`.
5. Przy pytaniu o historię dziennik usługi `docker` (sudo), nie `events`.
6. Zajętość dysku `system df`, przy potrzebie `-v`.
7. Raport z wnioskami i zaleceniami bez wykonywania zmian.

## 20. Dane i miejsca zapisu

| Rzecz | Gdzie |
|---|---|
| raporty i zrzuty pól `inspect` | katalog projektu albo `$TMPDIR` |
| skrypty robocze | katalog sesji `$DANACO_SESJA/robocze` |
| dane demona | `/danaco-nexus/danaco-cache/docker` — tylko odczyt, przez polecenia `docker` |
| katalog domowy konta `~` | zamknięty do zapisu |
| `/danaco-nexus/danaco-programs` | tylko odczyt |

## 21. Pytania i odpowiedzi

**Czy `docker ps` bez `-a` wystarczy?** Nie. Pokazuje tylko działające kontenery, a diagnoza zwykle
dotyczy tych, które się zatrzymały.

**Skąd wiem, kiedy kontener padł?** Z `.State.FinishedAt` w `docker inspect` (czas UTC). Bufor
`docker events` zwykle już tego nie pamięta.

**Czy `docker logs` czyta dziennik zatrzymanego kontenera?** Tak, dopóki kontener istnieje. Po
`docker rm` dziennik znika razem z nim.

**Czy `docker stats` obciąża serwer?** Jedna próbka `--no-stream` jest lekka. Bez tej opcji polecenie
odświeża wynik bez końca i zawiesza sesję.

**Czy mogę zrobić `docker system prune`, skoro jest 16 GB do odzyskania?** Nie samodzielnie. Opisz w
raporcie, co zostanie usunięte, i zostaw decyzję Właścicielowi.

**Czy `podman ps` pokaże te same kontenery?** Nie. `podman` ma własny magazyn per konto i nie widzi
kontenerów demona `docker`.

**Jak sprawdzić, który plik Compose uruchomił projekt?** `docker compose ls -a --format json`, pole
`ConfigFiles`; po kilku wdrożeniach lista może zawierać pliki kilku wersji.

## 22. Licencja programu

- `docker` (Docker Engine, projekt Moby, pakiet `docker.io`): Apache-2.0; części zależności na
  licencjach Expat (MIT), BSD-2-Clause i BSD-3-Clause (`/usr/share/doc/docker.io/copyright`).
- Wtyczka Compose (`docker-compose-v2`): Apache-2.0.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 23. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/diagnoza-kontenerow.md](references/diagnoza-kontenerow.md) | gdy ustalasz, dlaczego kontener padł, restartuje się, jest niezdrowy albo zabity przez OOM |
| [references/zajetosc-i-operacje.md](references/zajetosc-i-operacje.md) | gdy brakuje miejsca albo trzeba opisać skutki operacji zmieniających |
| [references/compose-i-danaco-server.md](references/compose-i-danaco-server.md) | gdy diagnozujesz projekt Compose albo pracujesz na danaco-server przez SSH |
| [scripts/przeglad-kontenerow.sh](scripts/przeglad-kontenerow.sh) | gdy potrzebujesz listy kontenerów z problemami jednym poleceniem |
| [scripts/zdarzenia-okno.sh](scripts/zdarzenia-okno.sh) | gdy liczysz zdarzenia kontenerów w oknie czasu i sprawdzasz zasięg bufora |
| [assets/compose-proba.yaml](assets/compose-proba.yaml) | gdy pokazujesz albo sprawdzasz `docker compose config` na pliku wzorcowym |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `SKILL.md`
