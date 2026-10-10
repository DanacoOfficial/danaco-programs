---
name: kubernetes
description: "Praca z Kubernetes bez chmury: `kubectl` (zarządzanie zasobami klastra), `helm` (instalacja i aktualizacja aplikacji z wykresów) oraz `kind` (lokalny klaster w kontenerach podman/docker do testów). Sięgaj przy „wdroż na Kubernetes”, „postaw lokalny klaster”, „zainstaluj wykres Helm”, „kubectl apply/get/logs”, „przetestuj manifesty k8s lokalnie”, „debuguj poda”. Trzy narzędzia tworzące komplet do lokalnych wdrożeń i testów."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
---

# kubernetes — kubectl, helm, kind

## 1. Do czego i kiedy
Komplet do wdrożeń i testów na Kubernetes:
- `kubectl` — zarządza zasobami klastra (manifesty YAML, pody, usługi, wdrożenia).
- `helm` — instaluje i aktualizuje aplikacje z wykresów (chartów), z wartościami i wersjonowaniem.
- `kind` — stawia jednorazowy klaster Kubernetes w kontenerach (podman/docker) na tym serwerze,
  idealny do testów manifestów i CI bez chmury.

Konfiguracja i pamięć trzymane są w koncie (`KUBECONFIG` w `/danaco-nexus/danaco-cache/konta/<konto>/kube/config`),
bo katalog domowy jest tylko do odczytu.

## 2. Lokalny klaster i wdrożenie
```sh
kind create cluster --name test            # klaster w podman/docker
kubectl cluster-info --context kind-test
kubectl apply -f manifest.yaml             # wdroż zasoby
kubectl get pods -A                        # stan
kubectl logs <pod> -f                      # dzienniki
kubectl describe pod <pod>                 # diagnoza
helm install moja-app ./wykres -n app --create-namespace
helm upgrade moja-app ./wykres -n app
kind delete cluster --name test            # sprzątanie
```

## 3. Pułapki
- `kind` wymaga działającego podman albo docker; na tym serwerze podman rootless działa
  (zobacz skill `kontenery`). Przy podman ustaw `KIND_EXPERIMENTAL_PROVIDER=podman`.
- Domyślny `KUBECONFIG` jest per konto — eksport z chmury (`aws eks`, `gcloud`) dopisuj do tego
  pliku albo wskazuj `--kubeconfig`.
- `helm` renderuje szablony lokalnie: przed instalacją sprawdź `helm template` i `helm lint`.
- `kubectl apply` jest deklaratywne; nie mieszaj z ręcznym `kubectl edit` w produkcji, bo
  powstaje dryf wobec manifestów w repozytorium.

## 4. Powiązane
`podman`/`buildah` (budowa obrazów do klastra), `opentofu` (infrastruktura klastra),
`cosign`/`syft` (podpis i SBOM obrazów). Wersje: kubectl 1.37.1, Helm 4.3.0, kind 0.33.0.
