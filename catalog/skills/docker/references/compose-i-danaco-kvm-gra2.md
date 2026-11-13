---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/compose-i-danaco-kvm-gra2.md
temat: "Projekty Compose na danaco-nexus (ls, ps, config, pliki wersji) i diagnoza dockera na danaco-kvm-gra2 przez SSH"
---

# Projekty Compose i praca na danaco-kvm-gra2

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy diagnozujesz usługę uruchomioną przez `docker compose` (projekt Nexus,
poczta, usługi danaco-kvm-gra2), gdy trzeba ustalić, z którego pliku Compose powstał projekt, albo gdy
te same polecenia odczytu wykonujesz na danaco-kvm-gra2 przez SSH.

## 1. Projekty Compose na danaco-nexus

`docker compose ls -a` z 09.10.2026 pokazuje cztery projekty:

| Projekt | Stan | Charakter |
|---|---|---|
| `nexus-one-produkcja` | `exited(1), running(5)` | produkcja Nexus One; jeden kontener `account-migrate` zakończony z kodem 0 |
| `nexus-one-przedsionek` | `exited(1), running(5)` | przedsionek (środowisko testowe) tej samej wersji |
| `nexus-mail-przedsionek` | `exited(10)` | przedsionek poczty, zatrzymany |
| `nexus` | `exited(15)` | środowisko deweloperskie, zatrzymane |

Kontenery `nexus-mail-ollama`, `nexus-mail-valkey` i `nexus-mail-postgres` działają bez etykiety
projektu Compose — powstały przez `docker run` albo inne narzędzie i nie pojawią się w `compose ls`.

## 2. Polecenia odczytu dla projektu

| Polecenie | Co daje |
|---|---|
| `docker compose ls -a --format json` | nazwa, stan i pole `ConfigFiles` (lista plików, z których projekt powstał) |
| `docker compose -p PROJEKT ps -a` | usługi projektu: stan, zdrowie, porty; działa bez pliku Compose |
| `docker compose -p PROJEKT ps --format 'table {{.Service}}\t{{.State}}\t{{.Health}}'` | zwięzła tabela usług |
| `docker compose -p PROJEKT logs --tail 50 --timestamps USŁUGA` | dziennik jednej usługi |
| `docker compose -f PLIK config --quiet` | sprawdzenie składni pliku; kod 0 bez wyjścia, gdy poprawny |
| `docker compose -f PLIK config --services` | lista usług z pliku |
| `docker compose -f PLIK config` | plik rozwinięty: zmienne podstawione, porty jako `host_ip`, `target`, `published` |
| `docker ps -a --filter label=com.docker.compose.project=PROJEKT` | kontenery projektu zwykłym `ps` |

Uwaga: `docker compose -f PLIK config` podstawia zmienne z pliku `.env` i środowiska, więc w wyniku
mogą pojawić się hasła. Do raportu przenoś tylko potrzebne fragmenty (`grep` po kluczach).

## 3. Pliki wielu wersji w ConfigFiles

Wdrożenia Nexusa trzymają kolejne wersje w katalogach `…/wersje/<data>_nr-<n>/`. Pole `ConfigFiles`
projektu `nexus-one-przedsionek` zawiera pliki dwóch wersji (`2026-10-07_0542_nr-1` i
`2026-10-07_0547_nr-2`), a `nexus-mail-przedsionek` — sześć plików z dwóch wersji. Compose zapisuje
w etykietach kontenera pliki z każdego `up`; aktualną wersję usług ustala się z obrazu kontenera
(`docker ps --format '{{.Names}} {{.Image}}'`), nie z kolejności plików.

## 4. Porty i zapora

- Demon na obu serwerach ma w `daemon.json` `"ip": "127.0.0.1"`: port w `ports:` bez adresu słucha
  tylko na pętli zwrotnej, a ruch z zewnątrz idzie przez Caddy.
- Port z jawnym `0.0.0.0:` albo adresem publicznym docker otwiera regułą DNAT w łańcuchu `DOCKER`
  tablicy `nat`, z pominięciem reguł ufw. Sprawdzenie: `docker port NAZWA` i `docker compose config`
  (pole `host_ip`); reguły — skill programu `nft` (`sudo iptables -t nat -S DOCKER`).
- Łańcuch `DOCKER-USER` jest miejscem na własne reguły filtrujące ruch do kontenerów; na danaco-nexus
  jest pusty.

## 5. danaco-kvm-gra2 przez SSH

| Rzecz | danaco-kvm-gra2 (sprawdzone 09.10.2026) |
|---|---|
| Program | `/usr/bin/docker` 29.1.3 (`docker.io` 29.1.3-0ubuntu4.1), Compose 2.40.3 |
| Dostęp | konto `admin` w grupie `docker` — odczyt bez sudo |
| Kontenery | 11 działających: Qdrant, Collabora, Nextcloud (dwie instancje z PostgreSQL i Redis), zestaw `danaco-aio` (PostgreSQL, Redis, MinIO) |
| Zajętość | 6 obrazów (5,8 GB), 11 kontenerów (795 MB) |
| `daemon.json` | `data-root` `/danaco-kvm-gra2/danaco-cache/containers/docker`, `ip` `127.0.0.1`, `live-restore` `true`, `log-driver` `json-file` (10m × 3) |

Wzorce wywołań:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 "docker ps -a --format '{{.Names}}|{{.Status}}'"
ssh -o BatchMode=yes danaco-kvm-gra2 "docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}} {{.RestartCount}}' NAZWA"
ssh -o BatchMode=yes danaco-kvm-gra2 "docker logs --tail 50 -t NAZWA 2>&1"
ssh -o BatchMode=yes danaco-kvm-gra2 "docker system df"
```

Szablony Go w cudzysłowie podwójnym przechodzą przez powłokę zdalną bez zmian, bo `{{` nie jest
interpretowane; znak `$` w poleceniu trzeba ująć w apostrofy albo poprzedzić `\`.
`-o BatchMode=yes` sprawia, że brak klucza kończy się błędem zamiast pytania o hasło.

Skryptu paczki można użyć zdalnie, przesyłając go na wejście powłoki:
`ssh -o BatchMode=yes danaco-kvm-gra2 bash -s -- --tylko-problemy < $SKILL_DIR/scripts/przeglad-kontenerow.sh`.

## 6. Fail2ban na danaco-kvm-gra2

Na danaco-kvm-gra2 działa fail2ban 1.1.0 z jedną klatką `sshd`, który blokuje adresy we własnej tablicy
nftables `inet f2b-table`. Stan klatki odczytuje się tylko tam:
`ssh danaco-kvm-gra2 sudo -n fail2ban-client status sshd`. Na danaco-nexus fail2ban nie jest używany.
Blokady fail2ban nie dotyczą ruchu do kontenerów przez porty opublikowane dockera, bo ten ruch idzie
łańcuchem `FORWARD`, nie `INPUT`.

## 7. Różnice istotne przy diagnozie

- `live-restore` na danaco-kvm-gra2: restart demona nie zatrzymuje kontenerów, więc `StartedAt` kontenera
  może być starszy niż start usługi `docker`.
- `json-file` na danaco-kvm-gra2 pozwala odczytać plik dziennika bezpośrednio (z sudo), gdy `docker logs`
  jest zbyt wolny; na danaco-nexus sterownik `local` ma format binarny i czyta się go tylko przez
  `docker logs`.
- Konto `admin` na danaco-kvm-gra2 należy do grup `adm` i `systemd-journal`, więc `journalctl -u docker`
  działa tam bez sudo; na danaco-nexus wymaga sudo.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/compose-i-danaco-kvm-gra2.md`
