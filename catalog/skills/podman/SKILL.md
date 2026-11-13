---
name: podman
description: "Uruchamia kontenery i obrazy OCI bez demona i bez roota (rootless, podman 5.7.0), z poleceniami zgodnymi z docker: run, build, ps, logs, exec, porty, woluminy, pody, eksport do YAML Kubernetes (kube generate, kube play), zapis obrazu do archiwum. Używaj zawsze, gdy trzeba szybko uruchomić program w kontenerze, sprawdzić obraz, postawić próbną usługę w kontenerze na wysokim porcie, przetestować manifest Kubernetes bez klastra albo zbudować obraz bez dostępu do demona Docker, także gdy użytkownik mówi po prostu „uruchom to w kontenerze”."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0318
  program: podman
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "5.7.0"
---

# podman

Silnik kontenerów bez demona: każde polecenie `podman` samo uruchamia kontener jako proces
konta, w przestrzeni nazw użytkownika. Nie trzeba roota ani grupy `docker`, a kontenery
jednego konta nie są widoczne dla innego. Składnia jest zgodna z `docker`.

## 1. Kiedy `podman`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| kontener próbny, uruchomienie narzędzia z obrazu, test obrazu | `podman` |
| budowa obrazu warstwa po warstwie, skryptem, bez `Containerfile` | `buildah` |
| usługi produkcyjne serwera, `docker compose` istniejących stosów | `docker` (demon, grupa `docker`) |
| test manifestu Kubernetes bez klastra | `podman kube play` |
| prawdziwy klaster Kubernetes lokalnie | `kind` + `kubectl` |
| SBOM i podpis obrazu | `syft`, `cosign` |

## 2. Instalacja i stan na serwerze

| Element | Wartość |
|---|---|
| wersja | podman 5.7.0, sterownik `overlay`, sieć `netavark` + `pasta` |
| tryb | rootless (`podman info` → `Rootless: true`) |
| magazyn obrazów | `$XDG_DATA_HOME/containers/storage` = `/danaco-nexus/danaco-cache/accounts/<konto>/local/share/containers/storage` |
| dane ulotne | `/run/user/<uid>/containers` |
| rejestry | `/etc/containers/registries.conf`; podawaj pełne nazwy (`docker.io/library/alpine:3.20`) |
| compose | `podman-compose` 1.5.0 (`/usr/bin/podman-compose`) |

Obrazy są osobne dla każdego konta: obraz pobrany przez jedno konto nie istnieje dla innego (np. `danaco-nexus`).

## 3. Najczęstsze polecenia

```bash
podman run --rm docker.io/library/alpine:3.20 echo ok        # jednorazowo
podman run -d --name web -p 127.0.0.1::8080 OBRAZ            # w tle, losowy port hosta
podman port web 8080                                         # adres hosta dla portu
podman logs -f web; podman exec -it web sh                   # logi, powłoka
podman rm -f -t 0 web                                        # stop bez czekania 10 s i usunięcie
podman build -t localhost/app:1.0 .                          # budowa z Containerfile/Dockerfile
podman save -o app.tar localhost/app:1.0                     # obraz do archiwum
podman system df; podman image prune -f                      # zajętość i sprzątanie
```

## 4. Zasady i pułapki

1. **Porty poniżej 1024 są niedostępne** (`ip_unprivileged_port_start = 1024`): `-p 127.0.0.1:80:…`
   kończy się `pasta failed … Permission denied`, kod 126. Publikuj na wysokim porcie albo
   `127.0.0.1::PORT` (losowy) i odczytaj go przez `podman port`.
2. **Wiąż porty z `127.0.0.1`**, chyba że usługa ma być publiczna; produkcyjny ruch z zewnątrz
   przechodzi przez Caddy serwera, którego nie zmieniasz.
3. **`podman rm -f` czeka 10 s** na SIGTERM, jeśli proces w kontenerze go ignoruje; dodaj `-t 0`.
4. **`podman compose` deleguje do wtyczki `docker-compose`** i bez gniazda Podmana zawiesza się.
   Używaj `podman-compose up`/`down`.
5. **Pełne nazwy obrazów i stałe tagi** (`alpine:3.20`, digest), nie `latest`: budowy są
   powtarzalne, a krótka nazwa zależy od kolejności rejestrów.
6. **Montowanie katalogu**: `-v $PWD:/praca` — pliki utworzone w kontenerze jako root należą na
   hoście do konta (mapowanie UID rootless).
7. **Sprzątaj**: kontenery próbne z `--rm`, nazwy z przyrostkiem (`a06-$$`), na końcu
   `podman image prune -f`; magazyn leży w pamięci konta, nie w `$TMPDIR`.

## 5. Przepisy

### Przepis 1: kontener jednorazowy

```bash przepis
podman run --rm docker.io/library/alpine:3.20 sh -c 'cat /etc/alpine-release; echo ok' 2>&1 | tail -2
# oczekiwane: 3.20
# oczekiwane: ok
```

### Przepis 2: budowa obrazu i uruchomienie

```bash przepis
printf 'FROM docker.io/library/alpine:3.20\nRUN echo zbudowano > /znacznik\nCMD ["cat","/znacznik"]\n' > Containerfile
podman build -q -t localhost/proba-podman:1.0 . > /dev/null
podman run --rm localhost/proba-podman:1.0
podman rmi localhost/proba-podman:1.0 > /dev/null
# oczekiwane: zbudowano
```

### Przepis 3: usługa na losowym porcie hosta

```bash przepis
n=proba-podman-$$
podman run -d --name $n -p 127.0.0.1::8080 docker.io/library/busybox:1.37 \
  sh -c 'mkdir -p /w && echo strona > /w/index.html && httpd -f -p 8080 -h /w' > /dev/null
sleep 1
curl -s "http://$(podman port $n 8080)/"
podman rm -f -t 0 $n > /dev/null
# oczekiwane: strona
```

### Przepis 4: katalog roboczy w kontenerze

```bash przepis
echo 'dane wejściowe' > wejscie.txt
podman run --rm -v "$PWD":/praca -w /praca docker.io/library/alpine:3.20 sh -c 'wc -c < wejscie.txt > wynik.txt'
cat wynik.txt; stat -c '%u' wynik.txt | grep -qx "$(id -u)" && echo wlasciciel-konto
# oczekiwane: wlasciciel-konto
```

### Przepis 5: pod jako YAML Kubernetes

```bash przepis
bash "$SKILL_DIR"/scripts/pod-kube-proba.sh
# oczekiwane: kind: Pod
# oczekiwane: z-poda
```

## 6. Pliki paczki

- `scripts/pod-kube-proba.sh` — tworzy pod z usługą, eksportuje go do YAML (`kube generate`),
  usuwa i odtwarza z YAML (`kube play`); wzór testu manifestu bez klastra.
- `references/pody-kube-compose.md` — pody, `kube generate`/`play`/`down`, `podman-compose`,
  woluminy i sprzątanie magazynu; czytaj przy usługach z kilku kontenerów.

## 7. Powiązane programy

`buildah` (budowa), `docker` (demon serwera), `kind`, `kubectl`, `helm` (Kubernetes), `syft`,
`cosign`, `trivy` (SBOM, podpis, skan obrazu).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `podman` · danaco-id-0318 · plik `SKILL.md`
