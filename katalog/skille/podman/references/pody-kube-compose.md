---
skill: podman
danaco-id: danaco-id-0318
program: podman
plik: references/pody-kube-compose.md
temat: "Pody, eksport i odtwarzanie YAML Kubernetes, podman-compose, woluminy, sprzątanie magazynu"
---

# Pody, YAML Kubernetes, compose i woluminy

## Kiedy czytać ten plik

Czytaj, gdy usługa składa się z kilku kontenerów (aplikacja + baza, aplikacja + pośrednik), gdy
trzeba sprawdzić manifest Kubernetes bez klastra, uruchomić plik `compose.yaml` albo zadbać o
dane trwałe i miejsce na dysku. Pojedyncze kontenery opisuje `SKILL.md`.

## 1. Pody

Pod to grupa kontenerów ze wspólną siecią (rozmawiają przez `localhost`) i wspólnymi portami
opublikowanymi na poziomie poda.

```bash
podman pod create --name app -p 127.0.0.1:18080:8080
podman run -d --pod app --name app-baza docker.io/library/postgres:17 ...
podman run -d --pod app --name app-web localhost/app:1.0
podman pod ps; podman pod rm -f -t 0 app
```

## 2. YAML Kubernetes bez klastra

| Polecenie | Działanie |
|---|---|
| `podman kube generate POD > pod.yaml` | eksport poda (albo kontenera) do manifestu `Pod` |
| `podman kube play pod.yaml` | uruchomienie manifestu (`Pod`, `Deployment`, `ConfigMap`, `PersistentVolumeClaim`) |
| `podman kube down pod.yaml` | zatrzymanie i usunięcie tego, co utworzył `play` |

Sprawdzone 10.10.2026: pod z losowym portem `127.0.0.1::8080` po eksporcie ma w YAML
`hostPort` z wylosowanym numerem, a kontener po `kube play` nazywa się `<pod>-<kontener>`.
Do prawdziwego klastra (kontrolery, Service, Ingress) użyj `kind` i `kubectl`.

## 3. Compose

`podman compose` przekazuje pracę wtyczce `docker-compose`, która bez gniazda API Podmana
zawiesza się bez komunikatu. Używaj `podman-compose` 1.5.0:

```bash
podman-compose up -d      # sieć <katalog>_default, kontenery <katalog>_<usługa>_1
podman-compose logs
podman-compose down
```

## 4. Woluminy i dane

- Wolumin nazwany: `podman volume create dane` i `-v dane:/var/lib/app`; przetrwa usunięcie
  kontenera (sprawdzone: zapis w jednym kontenerze, odczyt w kolejnym).
- Katalog hosta: `-v "$PWD":/praca`; pliki tworzone przez roota w kontenerze należą na hoście do
  konta. Opcja `:Z` jest przyjmowana, choć serwer nie używa SELinux.
- Woluminy i obrazy leżą w `/danaco-nexus/danaco-cache/konta/<konto>/local/share/containers`.

## 5. Sprzątanie

```bash
podman ps -a --filter status=exited -q | xargs -r podman rm
podman image prune -f          # obrazy bez tagu
podman volume prune -f         # woluminy nieużywane
podman system df               # zajętość
```

`podman system reset` usuwa cały magazyn konta (wszystkie obrazy, kontenery i woluminy);
nie używaj go bez polecenia właściciela.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `podman` · danaco-id-0318 · plik `references/pody-kube-compose.md`
