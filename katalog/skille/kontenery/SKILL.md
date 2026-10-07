---
name: kontenery
description: "Budowa i uruchamianie kontenerów bez demona roota: `podman` (uruchamianie, rootless, zgodny z poleceniami docker) i `buildah` (budowa obrazów OCI z Dockerfile albo skryptem, bez demona); na serwerze jest też `docker`. Sięgaj przy „zbuduj obraz”, „uruchom kontener”, „podman/docker run”, „spakuj aplikację do obrazu OCI”, „rootless kontener”, „obraz do Kubernetes/kind”. Narzędzia Apache-2.0; podman rootless działa na koncie admin bez dodatkowej konfiguracji."
license: Apache-2.0 (podman, buildah); docker — Apache-2.0 (klient)
---

# kontenery — podman, buildah (i docker)

## 1. Do czego i kiedy
- `podman` — uruchamia i zarządza kontenerami oraz obrazami OCI; działa rootless (bez demona
  roota), a jego polecenia są zgodne z `docker` (można aliasować).
- `buildah` — buduje obrazy OCI z `Dockerfile`/`Containerfile` albo skryptem, bez demona; dobry
  do budów w CI i do obrazów warstwa po warstwie.
- `docker` — również dostępny na serwerze (konto admin); używaj, gdy narzędzie wprost wymaga
  demona docker.

## 2. Wywołania
```sh
podman run --rm alpine echo ok           # szybki test rootless
podman run -d --name web -p 8080:80 nginx
podman ps; podman logs web; podman stop web; podman rm web
buildah bud -t moja-app:1.0 .            # budowa z Containerfile
podman build -t moja-app:1.0 .           # alternatywnie przez podman
podman push moja-app:1.0 <rejestr>/moja-app:1.0
```
Dla `kind` (lokalny Kubernetes) ustaw `KIND_EXPERIMENTAL_PROVIDER=podman`.

## 3. Pułapki
- Rootless podman mapuje porty <1024 tylko z dodatkową konfiguracją; używaj portów wysokich
  albo publikuj przez proxy.
- Magazyn obrazów rootless jest per konto (`~/.local/share/containers` przekierowane przez
  konfigurację serwera na pamięć konta) — obrazy admina i agenta są osobne.
- `latest` bywa niejednoznaczny; dla powtarzalnych budów taguj wersją i cyfrowo (digest).
- `buildah` nie uruchamia kontenerów długotrwale — do uruchamiania użyj `podman`.

## 4. Powiązane
`syft`/`cosign` (SBOM i podpis obrazów), `kubernetes` (kind/kubectl/helm), `trivy`/`grype`
(skan obrazów). Wersje: podman 5.7.0, buildah 1.42.1, docker 29.1.3.
