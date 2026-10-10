---
name: kind
description: "kind 0.33.0 (Kubernetes in Docker) stawia na tym serwerze jednorazowy klaster Kubernetes v1.37 w kontenerach podman w około 25 sekund: create cluster z plikiem konfiguracji (węzły, mapowanie portów, wersja obrazu), get clusters, export kubeconfig, load image-archive, export logs, delete cluster. Używaj zawsze, gdy zadanie brzmi postaw lokalny klaster Kubernetes, przetestuj manifesty albo wykres Helm przed wdrożeniem, klaster do CI bez chmury, sprawdź aplikację na Kubernetes lokalnie. Zasobami klastra zarządza kubectl, aplikacje z wykresów instaluje helm."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka: dostawca podman, KUBECONFIG konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0291
  program: kind
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "0.33.0"
---

# kind

kind uruchamia węzły Kubernetes jako kontenery. Na tym serwerze nie ma demona Docker dla kont, więc
nakładka ustawia dostawcę `podman` (rootless). Klaster jest jednorazowy: służy do prób i znika
po `kind delete cluster`.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kind` → nakładka `/danaco-nexus/danaco-programs/bin/kind` → `devops/kind/program/kind` |
| wersja | kind v0.33.0 go1.26.7 |
| dostawca | `KIND_EXPERIMENTAL_PROVIDER=podman` (nakładka; każde polecenie wypisuje o tym dwa wiersze na stderr) |
| obraz węzła | `kindest/node:v1.37.0` (w magazynie podman konta) |
| kubeconfig | domyślnie `/danaco-nexus/danaco-cache/konta/<konto>/kube/config`; do prób `--kubeconfig ./plik` |
| czas | `create cluster` około 25 s, `delete cluster` kilka sekund |

Kiedy co innego: operacje na zasobach — `kubectl`; instalacja aplikacji — `helm`; budowa obrazu —
`podman build` albo `buildah`; klaster produkcyjny — u klienta, nie tutaj.

## Zasady

- **Własny kubeconfig do prób.** `kind create cluster --kubeconfig ./kc` nie dotyka pliku konta,
  a `kind delete cluster --kubeconfig ./kc` usuwa kontekst tylko z tego pliku.
- **Unikalna nazwa.** Na serwerze pracuje wielu agentów; nazwa klastra (`--name`) jest wspólna dla
  konta. Nazwa kontenera węzła to `NAZWA-control-plane`.
- **Zawsze sprzątaj.** Klaster zajmuje około 1 GB RAM i kontener podman; usuń go na końcu próby
  (`kind get clusters` pokazuje pozostałości).
- **Porty tylko na 127.0.0.1** i powyżej 20000 (`extraPortMappings`, `listenAddress`).
- **Obrazy lokalne:** węzeł nie widzi magazynu podman — `podman save -o obraz.tar obraz:tag`, potem
  `kind load image-archive obraz.tar --name NAZWA`; w manifeście `imagePullPolicy: IfNotPresent`.

## Przepisy

### Wersja

```bash przepis
kind version
# oczekiwane: kind v0.33.0
```

### Zapytanie o nieistniejący klaster

```bash przepis
kind get nodes --name nie-ma-takiego 2>&1
# oczekiwane: No kind nodes found for cluster "nie-ma-takiego"
```

Kod wyjścia jest 0 — w skrypcie sprawdzaj treść wyniku albo `kind get clusters | grep -qx NAZWA`.

### Klaster z mapowaniem portu i własnym kubeconfig

```bash przepis
# limit: 400
nice -n 10 kind create cluster --name kind-prob --config "$SKILL_DIR/assets/klaster-z-portem.yaml" --kubeconfig ./kc --wait 120s > tworzenie.log 2>&1
kind get clusters 2>/dev/null | grep -x kind-prob
KUBECONFIG=./kc kubectl get nodes -o name
kind delete cluster --name kind-prob --kubeconfig ./kc 2>&1 | tail -1
# oczekiwane: kind-prob
# oczekiwane: node/kind-prob-control-plane
# oczekiwane: Deleted nodes: ["kind-prob-control-plane"]
```

### Eksport kubeconfig istniejącego klastra

```bash przepis
# limit: 400
nice -n 10 kind create cluster --name kind-eksport --kubeconfig ./kc > tworzenie.log 2>&1
kind get kubeconfig --name kind-eksport 2>/dev/null > eksport.yaml
grep -c 'server: https://127.0.0.1' eksport.yaml
kind delete cluster --name kind-eksport --kubeconfig ./kc > /dev/null 2>&1
echo usunieto
# oczekiwane: 1
# oczekiwane: usunieto
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `node(s) already exist for a cluster with the name` | pozostałość po przerwanej próbie | `kind delete cluster --name NAZWA` |
| `ImagePullBackOff` dla obrazu zbudowanego lokalnie | węzeł ma własny magazyn obrazów | `kind load image-archive`, `imagePullPolicy: IfNotPresent` |
| kubectl łączy się z innym klastrem | wspólny plik kubeconfig konta | `--kubeconfig ./kc` przy create i każdym kubectl |
| `address already in use` przy starcie | zajęty `hostPort` | inny port powyżej 20000 |
| klaster nie wstaje w limicie | obciążony serwer | `--wait 180s`, `kind export logs ./logi --name NAZWA` |

## Pliki paczki

- `assets/klaster-z-portem.yaml` — konfiguracja klastra z jednym węzłem i portem 30080 węzła wystawionym na 127.0.0.1:28380; kopiuj, gdy usługa NodePort ma być dostępna z serwera.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kind` · danaco-id-0291 · plik `SKILL.md`
