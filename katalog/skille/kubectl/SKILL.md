---
name: kubectl
description: "Klient Kubernetes kubectl 1.37.1: stosuje manifesty YAML (apply, diff, delete), pokazuje stan podów, usług i zdarzeń (get, describe, events, logs), generuje szkielety manifestów bez klastra (create --dry-run=client -o yaml), składa nakładki Kustomize (kubectl kustomize, apply -k) i czeka na stan zasobu (wait). Używaj zawsze, gdy zadanie brzmi wdróż na Kubernetes, kubectl apply, sprawdź pody, logi poda, dlaczego pod się nie uruchamia, wygeneruj manifest Deployment, przetestuj manifesty na lokalnym klastrze kind. Aplikację z wykresu instaluje helm, klaster prób stawia kind."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (nakładka z KUBECONFIG konta); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0292
  program: kubectl
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.37.1"
---

# kubectl

Klient API Kubernetes. Na tym serwerze nie ma stałego klastra: manifesty sprawdzasz bez klastra
(`--dry-run=client`, `kustomize`) albo na jednorazowym klastrze `kind`, a wdrożenie u klienta robisz
z jego pliku kubeconfig.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `kubectl` → nakładka `/danaco-nexus/danaco-programs/bin/kubectl` → `devops/kubectl/program/kubectl` |
| wersja | Client v1.37.1, Kustomize v5.8.1 |
| konfiguracja | `KUBECONFIG` domyślnie `/danaco-nexus/danaco-cache/konta/<konto>/kube/config` (nakładka), pamięć `--cache-dir` w tym samym katalogu |
| klaster prób | `kind` (podman), węzeł `kindest/node:v1.37.0`, start około 25 s |

Kiedy co innego: aplikacja z wieloma zasobami, wartościami i wycofaniem wydania — `helm`; postawienie
i usunięcie klastra — `kind`; budowa obrazu — `podman` albo `buildah`; infrastruktura klastra
w chmurze — `tofu`; podpis i SBOM obrazu — `cosign`, `syft`.

## Zasady pracy

- **Zawsze jawny kontekst.** Przed `apply` sprawdź `kubectl config current-context`. Do klastra klienta
  używaj osobnego pliku: `kubectl --kubeconfig ./klient.yaml …` — nie dopisuj go do pliku konta.
- **Bez kubeconfig kubectl łączy się z `localhost:8080`.** Na tym serwerze nasłuchuje tam inna usługa,
  więc zamiast „connection refused” dostaniesz mylące `the server could not find the requested resource`.
- **Deklaratywnie.** Źródłem prawdy są manifesty w repozytorium: `kubectl diff -f`, potem `apply -f`.
  `kubectl edit` na produkcji tworzy dryf.
- **Szkielety bez klastra.** `kubectl create deployment|service|configmap|secret … --dry-run=client -o yaml`
  generuje poprawny YAML. `apply --dry-run=client` waliduje schemat i **potrzebuje** serwera API (pobiera OpenAPI).

## Najczęstsze polecenia

| Zadanie | Polecenie |
|---|---|
| stan wszystkiego w przestrzeni | `kubectl -n app get all,cm,secret` |
| dlaczego pod nie startuje | `kubectl -n app describe pod NAZWA` (sekcja Events), `kubectl -n app get events --sort-by=.lastTimestamp` |
| logi | `kubectl -n app logs deploy/www --tail=100`, poprzedni restart: `--previous` |
| różnica przed wdrożeniem | `kubectl diff -f katalog/` (kod 1 = są różnice) |
| wdrożenie i oczekiwanie | `kubectl apply -f katalog/ && kubectl -n app rollout status deploy/www --timeout=120s` |
| wycofanie wdrożenia | `kubectl -n app rollout undo deploy/www` |
| pole z zasobu | `kubectl get cm ustawienia -o jsonpath='{.data.waluta}'` |
| wejście do kontenera | `kubectl -n app exec -it deploy/www -- sh` |
| port lokalnie | `kubectl -n app port-forward svc/www 28080:80` |
| Kustomize | `kubectl kustomize nakladki/prod`, `kubectl apply -k nakladki/prod` |

## Przepisy

### Wersja klienta

```bash przepis
kubectl version --client
# oczekiwane: Client Version: v1.37.1
# oczekiwane: Kustomize Version
```

### Szkielet manifestu bez klastra

```bash przepis
kubectl create deployment www --image=nginx:1.27 --replicas=2 --dry-run=client -o yaml > www.yaml
grep -E 'kind:|replicas:|image:' www.yaml
# oczekiwane: kind: Deployment
# oczekiwane: replicas: 2
# oczekiwane: image: nginx:1.27
```

Wygenerowany plik zawiera puste `resources` i `status` — uzupełnij limity zasobów przed wdrożeniem.

### Nakładka Kustomize

```bash przepis
kubectl create deployment www --image=nginx:1.27 --dry-run=client -o yaml > www.yaml
printf 'resources:\n- www.yaml\nnamePrefix: klient-\nlabels:\n- pairs:\n    projekt: sklep\n' > kustomization.yaml
kubectl kustomize . | grep -E 'name: klient-www|projekt: sklep' | sort -u
# oczekiwane: name: klient-www
# oczekiwane: projekt: sklep
```

Pole `commonLabels` jest przestarzałe w Kustomize 5 (ostrzeżenie) — używaj `labels` z `pairs`.

### Wdrożenie na jednorazowym klastrze kind

Skrypt stawia klaster z własnym kubeconfig w bieżącym katalogu i usuwa go na końcu. Zasób bez obrazu
(ConfigMap), więc nie trzeba pobierać obrazów do węzła.

```bash przepis
# limit: 400
bash "$SKILL_DIR/scripts/klaster-prob.sh" start kubectl-prob
export KUBECONFIG="$PWD/kubeconfig-kubectl-prob"
kubectl create namespace sklep
kubectl -n sklep create configmap ustawienia --from-literal=waluta=PLN
echo "waluta: $(kubectl -n sklep get cm ustawienia -o jsonpath='{.data.waluta}')"
kubectl -n sklep create configmap ustawienia --from-literal=waluta=EUR --dry-run=client -o yaml > nowe.yaml
kubectl diff -f nowe.yaml > roznica.txt || echo "diff: są różnice"
bash "$SKILL_DIR/scripts/klaster-prob.sh" stop kubectl-prob
# oczekiwane: klaster kubectl-prob gotowy
# oczekiwane: waluta: PLN
# oczekiwane: diff: są różnice
# oczekiwane: klaster kubectl-prob usunięty
```

`kubectl diff` kończy się kodem 1, gdy są różnice — w skrypcie z `set -e` obsłuż to jawnie.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `the server could not find the requested resource` bez klastra | brak kontekstu, kubectl pyta `localhost:8080` (inna usługa) | `kubectl config current-context`, `--kubeconfig` |
| `failed to download openapi` przy `apply --dry-run=client` | walidacja potrzebuje serwera API | `create … --dry-run=client -o yaml` albo klaster kind |
| zmiana zniknęła po wdrożeniu | ręczny `edit`, potem `apply` z repozytorium | zmieniaj manifest, nie zasób |
| `ImagePullBackOff` na kind | węzeł nie widzi lokalnego obrazu | `kind load image-archive obraz.tar` (skill `kind`) |
| `diff` przerywa skrypt | kod 1 oznacza różnice | `kubectl diff … \|\| true` i analiza wyniku |
| pod w `Pending` | brak zasobów albo PVC | `describe pod`, sekcja Events |

## Pliki paczki

- `scripts/klaster-prob.sh` — `start NAZWA` / `stop NAZWA`: jednorazowy klaster kind z kubeconfig w bieżącym katalogu; użyj do każdej próby manifestów na żywym API.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kubectl` · danaco-id-0292 · plik `SKILL.md`
