---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/compose-projects.md
temat: "Projekty Compose na danaco-nexus: ls, ps, config, pliki wydań, porty i zapora"
---

# Projekty Compose na danaco-nexus

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy diagnozujesz usługę uruchomioną przez `docker compose` (projekty Nexus One
i Nexus Mail) albo gdy trzeba ustalić, z którego pliku Compose powstał projekt.

## 1. Projekty Compose na danaco-nexus

`docker compose ls -a` pokazuje trzy projekty:

| Projekt | Charakter |
|---|---|
| `nexus-one-production` | produkcja Nexus One; pięć usług działa, jeden kontener jednorazowy jest zakończony |
| `nexus-one-staging` | środowisko staging tej samej wersji |
| `nexus-mail-staging` | staging poczty Nexus Mail; dziesięć usług działa, jeden kontener jednorazowy jest zakończony |

Kontenery `nexus-mail-valkey` i `nexus-mail-postgres` działają bez etykiety projektu Compose — powstały
przez `docker run` albo inne narzędzie i nie pojawią się w `compose ls`.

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

## 3. Pliki wydań w ConfigFiles

Wdrożenia Nexusa leżą w katalogach `/danaco-nexus/danaco-projects/danaco-nexus-1.0/releases/<element>/<data>_nr-<n>/`.
Pole `ConfigFiles` wskazuje pliki Compose konkretnego wydania (dla `nexus-mail-staging` cztery pliki
`compose*.yaml`). Compose zapisuje w etykietach kontenera pliki z każdego `up`; aktualną wersję usług
ustala się z obrazu kontenera (`docker ps --format '{{.Names}} {{.Image}}'`), nie z kolejności plików.

## 4. Porty i zapora

- Demon ma w `/etc/docker/daemon.json` `"ip": "127.0.0.1"`: port w `ports:` bez adresu słucha tylko
  na pętli zwrotnej, a ruch z zewnątrz idzie przez Caddy.
- Port z jawnym `0.0.0.0:` albo adresem publicznym docker otwiera regułą DNAT w łańcuchu `DOCKER`
  tablicy `nat`, z pominięciem reguł ufw. Sprawdzenie: `docker port NAZWA` i `docker compose config`
  (pole `host_ip`); reguły — skill programu `nft` (`sudo iptables -t nat -S DOCKER`).
- Łańcuch `DOCKER-USER` jest miejscem na własne reguły filtrujące ruch do kontenerów; na danaco-nexus
  jest pusty.

## 5. Różnice istotne przy diagnozie

- Sterownik dziennika `local` (20m × 3) ma format binarny i czyta się go tylko przez `docker logs`.
- `journalctl -u docker` wymaga sudo.
- Na danaco-kvm-gra2 nie ma dockera: host uruchamia kontenery Incus (`sudo incus list`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/compose-projects.md`
