---
name: docker
description: "docker 29.1.3 (demon, Compose 2.40.3): trening budowy obrazów i stosów oraz diagnoza kontenerów. Uczy wykonać pracę, której agent nie zrobi z głowy: Dockerfile wieloetapowy do małego obrazu (zmierzone: 1,44 GB i 8505 podatności przed, 8,7 MB i 13 po), compose z zależnościami na zdrowie i kontrolą zdrowia, sekrety poza obrazem, wolumeny i sieci wewnętrzne, pamięć budowy (buildah z pamięcią kompilatora, bo docker build nie ma tu buildx), pomiar rozmiaru, czasu i podatności przed i po, kontrola hadolint i skan trivy. Diagnozuje też kontenery: restarty, kod wyjścia, OOM, zdrowie, dzienniki, zasoby, system df, projekty compose, danaco-kvm-gra2 przez SSH. Używaj przy „zrób Dockerfile”, „dockeryzuj”, „stos compose”, „zmniejsz obraz”, „dlaczego kontener pada”. Proxy i TLS to caddy, wdrożenie na maszyny ansible-playbook, skan trivy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie docker, konto `danaco-official` w grupie docker (bez sudo); budowa i pomiary wymagają hadolint, trivy, jq, bc; danaco-kvm-gra2: ssh danaco-kvm-gra2 docker (ta sama wersja 29.1.3); pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-1211
  program: docker
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "29.1.3"
---

# docker — budowa obrazów i stosów, diagnoza kontenerów

Model piszący Dockerfile z głowy oddaje jednoetapowy obraz z kompilatorem, działający jako root, bez kontroli zdrowia,
z sekretem w `ENV` i bez żadnego pomiaru. Na usłudze testowej w Go taki obraz miał **1,44 GB i 8505 podatności**; ten sam
program zbudowany według tej paczki ma **8,7 MB i 13 podatności** (165 razy mniej, 650 razy mniej), działa jako
użytkownik 10001 i ma kontrolę zdrowia. Różnicę robi metoda: zbuduj, zmierz, popraw, wybierz — z progami liczbowymi,
a nie z przekonania, że „jest dobrze”.

Paczka ma dwie części. **Część A (poniżej)** uczy budować obrazy i stosy: Dockerfile wieloetapowy, compose z zależnościami,
sekrety, wolumeny, sieci, pamięć budowy, pomiar, skan i kontrola. **Część B (od rozdziału „Do czego służy `docker` w diagnostyce”)** uczy diagnozować kontenery,
które już działają: stan, restarty, OOM, dzienniki, dysk. Ta część jest wyłącznie odczytem.

# Część A: budowa i wdrożenie

## Zasady pracy na tym serwerze

- Demon `docker` obsługuje usługi i produkty. Wszystko próbne nazywaj z prefiksem (`k4-`, `proba-`) i sprzątaj:
  `docker compose -p NAZWA down -v`, `docker rm -f`, `docker rmi` własnych obrazów. Cudzych obiektów nie ruszasz.
- Budowa to ciężka próba: kompilacja, pobieranie, skan. Jedna naraz, nie równolegle z innymi.
- `docker build` ma tu starszy silnik (brak `buildx`): `RUN --mount` i `# syntax=` nie działają. Pamięć kompilatora i
  sekrety budowy daje `buildah build --layers` (`references/budowa-i-pamiec.md`).
- Maszyny innych systemów to `danaco-vm`, nie Docker. Jednorazowy kontener bez demona: `podman run --rm`.
- Sekrety (hasła, klucze) nie trafiają do obrazu, historii warstw ani odpowiedzi; sprawdzasz obecność, nie wartość.

## Pętla pracy

1. Rozpoznaj: język, port, ścieżka zdrowia, miejsca zapisu, zależności, nazwy sekretów (`references/przeplyw-pracy.md`).
2. Zmierz punkt „przed”: `scripts/pomiar-obrazu.sh KONTEKST DOCKERFILE k4-przed --bez-pamieci`.
3. Napisz Dockerfile ze wzorca `assets/przyklad-go/Dockerfile` i `.dockerignore`; `hadolint --no-color`.
4. Zmierz „po”; porównaj z progami `references/kryteria-jakosci.md`; popraw to, co ich nie spełnia.
5. `scripts/kontrola-obrazu.sh Dockerfile OBRAZ`: hadolint, trivy config, użytkownik, zdrowie, HIGH i CRITICAL z poprawką.
6. Stos: `assets/compose-wzorzec.yaml`, `docker compose -p k4-proba up -d --wait`, dowód zdrowia i odpowiedzi usługi, `down -v`.
7. Raport: tabela przed/po, wynik kontroli, co niesprawdzone, lista usuniętych obiektów próby.

## Pięć decyzji, które zmieniają wynik

| Decyzja | Dobry wybór | Zmierzony efekt |
|---|---|---|
| obraz końcowy | `scratch` lub `distroless` dla statycznego binarium, `alpine` gdy potrzebna powłoka | 1,44 GB → 8,7 MB |
| kolejność warstw | manifest zależności, instalacja, dopiero kod | budowa bez zmian 0,1 s |
| kompilator | najnowsza łatka języka (podatności `stdlib` wchodzą do binarium) | 42 → 13 podatności po zmianie 1.24 na 1.25 |
| pamięć kompilatora | `buildah build --layers` z `--mount=type=cache` | zmiana kodu: 8–14 s → 2 s |
| sekrety | `secrets:` z pliku i zmienna `NAZWA_PLIK` | zero trafień w `docker history` i `trivy --scanners secret` |

## Przepisy części A

Pierwsze trzy przepisy tylko czytają pliki paczki i nie zmieniają demona. Dwa ostatnie budują i uruchamiają obiekty próby, więc
są opisane bez uruchamiania w teście paczki; wykonywane na żądanie zlecenia.

```bash przepis
hadolint --no-color $SKILL_DIR/assets/przyklad-go/Dockerfile && echo "dockerfile: czysto"
hadolint --no-color $SKILL_DIR/assets/przyklad-go/Dockerfile.przed || echo "przed: uwagi kod=$?"
# oczekiwane: dockerfile: czysto
# oczekiwane: DL3025
# oczekiwane: przed: uwagi kod=1
```

```bash przepis
# opcja-spoza-pomocy: --quiet — pomoc podpolecenia: docker compose config --help
OBRAZ_USLUGI=k4-po docker compose -f $SKILL_DIR/assets/compose-wzorzec.yaml config --quiet && echo "compose poprawny"
OBRAZ_USLUGI=k4-po docker compose -f $SKILL_DIR/assets/compose-wzorzec.yaml config | grep -E 'host_ip|internal|condition'
# oczekiwane: compose poprawny
# oczekiwane: host_ip: 127.0.0.1
# oczekiwane: condition: service_healthy
```

```bash przepis
bash $SKILL_DIR/scripts/kontrola-obrazu.sh $SKILL_DIR/assets/przyklad-go/Dockerfile
# oczekiwane: hadolint: czysto
# oczekiwane: trivy config HIGH/CRITICAL: 0
# oczekiwane: kontrola obrazu: uwag 0
```

```bash przepis-bez-uruchomienia
# powód: ciężka próba — buduje dwa obrazy w demonie i skanuje je trivy (około minuty, pobiera obrazy bazowe)
cd $SKILL_DIR/assets/przyklad-go
bash $SKILL_DIR/scripts/pomiar-obrazu.sh . Dockerfile.przed k4-przed --bez-pamieci
bash $SKILL_DIR/scripts/pomiar-obrazu.sh . Dockerfile k4-po --bez-pamieci
docker rmi k4-przed k4-po
```

```bash przepis-bez-uruchomienia
# powód: uruchamia kontenery, sieci i wolumeny projektu próby w demonie
# opcja-spoza-pomocy: --wait — pomoc podpolecenia: docker compose up --help
cd $TMPDIR/k4-stos && mkdir -p sekrety && printf 'haslo-proby' > sekrety/haslo_bazy.txt && chmod 0444 sekrety/haslo_bazy.txt
OBRAZ_USLUGI=k4-po docker compose -p k4-proba -f $SKILL_DIR/assets/compose-wzorzec.yaml up -d --wait
curl -s 127.0.0.1:18081/
OBRAZ_USLUGI=k4-po docker compose -p k4-proba -f $SKILL_DIR/assets/compose-wzorzec.yaml down -v
```

## Pliki części A

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/przeplyw-pracy.md](references/przeplyw-pracy.md) | na początku zlecenia: kolejność kroków, gdzie wolno budować, rozwidlenia decyzji |
| [references/dockerfile-wieloetapowy.md](references/dockerfile-wieloetapowy.md) | przy pisaniu Dockerfile: etapy, obraz końcowy, warstwy, użytkownik, zdrowie, tabela przed/po |
| [references/compose-stos.md](references/compose-stos.md) | przy stosie compose: zależności ze zdrowiem, ograniczenia, uruchomienie próbne, pułapki |
| [references/sekrety-i-siec.md](references/sekrety-i-siec.md) | gdy usługa ma hasła, dane na dysku albo łączy się z inną usługą |
| [references/budowa-i-pamiec.md](references/budowa-i-pamiec.md) | gdy budowa jest wolna albo `--mount` zgłasza błąd; buildah z pamięcią kompilatora |
| [references/kryteria-jakosci.md](references/kryteria-jakosci.md) | przed oddaniem: progi liczbowe i lista kontrolna |
| [references/bledy-typowe-agenta.md](references/bledy-typowe-agenta.md) | po napisaniu pliku: 13 wzorców złych zapisów i kolejność diagnozy stosu |
| [references/integracje.md](references/integracje.md) | gdy zlecenie dotyka kontroli, skanu, proxy, wdrożenia na maszyny (hadolint, trivy, danaco-quality-check, caddy, ansible-playbook) |
| [scripts/pomiar-obrazu.sh](scripts/pomiar-obrazu.sh) | gdy potrzebny wiersz przed/po: rozmiar, czas budowy, podatności |
| [scripts/kontrola-obrazu.sh](scripts/kontrola-obrazu.sh) | jako kontrola przed oddaniem obrazu |
| [assets/przyklad-go/Dockerfile](assets/przyklad-go/Dockerfile), [Dockerfile.przed](assets/przyklad-go/Dockerfile.przed) | wzorzec wieloetapowy i punkt odniesienia „przed” do pomiarów |
| [assets/przyklad-go/Dockerfile.cache-buildah](assets/przyklad-go/Dockerfile.cache-buildah) | gdy potrzebna pamięć kompilatora (buildah, nie docker build) |
| [assets/przyklad-go/.dockerignore](assets/przyklad-go/.dockerignore) | przy każdym nowym Dockerfile: co wykluczyć z kontekstu |
| [assets/przyklad-go/main.go](assets/przyklad-go/main.go), [go.mod](assets/przyklad-go/go.mod) | gdy potrzebna próbna usługa do pomiarów (podkomenda zdrowie, sekret z pliku) |
| [assets/compose-wzorzec.yaml](assets/compose-wzorzec.yaml) | wzorzec stosu z zależnością na zdrowie, sekretem i siecią wewnętrzną |

# Część B: diagnoza kontenerów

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
| Jednorazowy kontener rootless, bez demona | `podman` | bez wpisu w demonie usług |
| Budowa obrazu z pamięcią kompilatora | `buildah` | `RUN --mount=type=cache`, brak `buildx` w docker (część A) |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość (sprawdzone 09.10.2026) |
|---|---|
| Polecenie | `docker`, plik `/danaco-nexus/danaco-programs/bin/docker` → `/usr/bin/docker` |
| Pakiet | `docker.io` 29.1.3-0ubuntu4.1, API 1.52 (minimum 1.44), Go 1.24.13 |
| Compose | wtyczka `docker compose` 2.40.3 (pakiet `docker-compose-v2`) |
| Środowisko uruchomieniowe | containerd 2.2.2, runc 1.4.0, docker-init 0.19.0 |
| Demon | usługa `docker` aktywna, gniazdo `/var/run/docker.sock` (`root:docker`, 0660) |
| Dostęp | konto `danaco-official` w grupie `docker` — bez sudo; konto bez grupy dostaje `permission denied` na gnieździe |
| Konfiguracja | `/etc/docker/daemon.json`: `data-root` `/danaco-nexus/danaco-cache/docker`, `ip` `127.0.0.1`, `log-driver` `local` (20m × 3) |
| Sterownik magazynu | `overlayfs`, cgroup `systemd`, profile `apparmor` i `seccomp` |
| Dział katalogu | devops |
| danaco-kvm-gra2 | `/usr/bin/docker` 29.1.3, Compose 2.40.3, `data-root` `/danaco-kvm-gra2/danaco-cache/containers/docker`, `log-driver` `json-file`, `live-restore` |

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
9. **Obiekty próby z prefiksem i sprzątaniem.** Próby budowy z części A nazywaj `k4-` lub `proba-` i usuwaj; jednorazowe kontenery rootless to `podman`.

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
# oczekiwane: próbka stats zakończona
```

### Przepis 12: ostatnie wiersze dziennika z czasem

```bash przepis
nazwa=$(docker ps --format '{{.Names}}' | head -n 1)
[ -n "$nazwa" ] && docker logs --since 30m --tail 3 -t "$nazwa" 2>&1 | cut -c1-160
echo "odczyt dziennika zakończony"
# oczekiwane: odczyt dziennika zakończony
```

### Przepis 13: wynik ostatnich kontroli zdrowia

```bash przepis
nazwa=$(docker ps --filter health=healthy --format '{{.Names}}' | head -n 1)
if [ -n "$nazwa" ]; then
  docker inspect --format '{{range .State.Health.Log}}{{.ExitCode}} {{.Output}}{{end}}' "$nazwa" | head -n 3
fi
echo "zdrowie sprawdzone"
# oczekiwane: zdrowie sprawdzone
```

### Przepis 14: ten sam przegląd na danaco-kvm-gra2

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-kvm-gra2 i klucza konta `danaco-official`
ssh -o BatchMode=yes danaco-kvm-gra2 "docker ps -a --format '{{.Names}} {{.Status}}'; docker system df"
```

### Przepis 15: historia awarii z dziennika usługi

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) — konto `danaco-official` nie należy do grup adm ani systemd-journal na danaco-nexus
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

## 15. Praca na danaco-kvm-gra2

Na danaco-kvm-gra2 jest ten sam `docker` 29.1.3 i Compose 2.40.3; konto `danaco-official` należy tam do grupy
`docker`, więc polecenia odczytu działają przez SSH bez sudo:
`ssh -o BatchMode=yes danaco-kvm-gra2 "docker ps -a --format '{{.Names}} {{.Status}}'"`. Różnice: sterownik
dziennika `json-file` (10m × 3), `live-restore` włączone (restart demona nie zatrzymuje kontenerów),
katalog danych `/danaco-kvm-gra2/danaco-cache/containers/docker`. Szczegóły i zestaw poleceń:
`references/compose-i-danaco-kvm-gra2.md`.

## 16. Czego nie robić

- Nie wykonuj `docker rm`, `stop`, `restart`, `kill`, `prune`, `compose down`, `compose up`.
- W diagnozie nie uruchamiaj `docker run` ani nie zakładaj obiektów; obiekty próby z części A mają prefiks i są sprzątane.
- Nie uruchamiaj `docker events` ani `docker logs -f` bez warunku końca.
- Nie czytaj `docker inspect` całego kontenera do raportu bez filtra: zawiera zmienne środowiska, w
  tym hasła i tokeny. Wybieraj pola szablonem i nie przepisuj wartości `Config.Env`.
- Nie zmieniaj `/etc/docker/daemon.json` ani grup kont.
- Nie wnioskuj o awarii z samego `unhealthy` zatrzymanego kontenera.

## 17. Pliki diagnozy

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/diagnoza-kontenerow.md](references/diagnoza-kontenerow.md) | gdy ustalasz, dlaczego kontener padł, restartuje się, jest niezdrowy albo zabity przez OOM |
| [references/zajetosc-i-operacje.md](references/zajetosc-i-operacje.md) | gdy brakuje miejsca albo trzeba opisać skutki operacji zmieniających |
| [references/compose-i-danaco-kvm-gra2.md](references/compose-i-danaco-kvm-gra2.md) | gdy diagnozujesz projekt Compose albo pracujesz na danaco-kvm-gra2 przez SSH |
| [scripts/przeglad-kontenerow.sh](scripts/przeglad-kontenerow.sh) | gdy potrzebujesz listy kontenerów z problemami jednym poleceniem |
| [scripts/zdarzenia-okno.sh](scripts/zdarzenia-okno.sh) | gdy liczysz zdarzenia kontenerów w oknie czasu i sprawdzasz zasięg bufora |
| [assets/compose-proba.yaml](assets/compose-proba.yaml) | gdy pokazujesz albo sprawdzasz `docker compose config` na pliku wzorcowym |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `SKILL.md`
