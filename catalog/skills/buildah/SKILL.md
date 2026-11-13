---
name: buildah
description: "Buduje obrazy OCI i Docker bez demona i bez roota (buildah 1.42.1): z Containerfile/Dockerfile (build, także wieloetapowo i z pamięcią warstw), albo skryptem krok po kroku (from, run, copy, config, commit), także od zera (scratch) i przez montowanie systemu plików kontenera; eksport do archiwum OCI i wysyłka do rejestru. Używaj zawsze, gdy trzeba zbudować obraz kontenera w CI albo skrypcie, obraz minimalny bez menedżera pakietów, obraz z ustawionymi etykietami i poleceniem startowym, albo spakować aplikację do obrazu bez dostępu do demona Docker."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0253
  program: buildah
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.42.1"
---

# buildah

Narzędzie wyłącznie do budowy obrazów. Dzieli magazyn z `podman` (ten sam katalog konta),
więc obraz zbudowany przez `buildah` od razu uruchomisz przez `podman run`. Nie ma demona,
działa rootless.

## 1. Kiedy `buildah`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| obraz z Containerfile/Dockerfile | `buildah build` (albo `podman build`, ten sam silnik) |
| obraz skryptem krok po kroku, od `scratch`, z kopiowaniem przez montowanie | `buildah` |
| uruchamianie i test kontenera | `podman` |
| budowa przez demona serwera (`docker compose build`) | `docker` |
| SBOM, podpis, skan | `syft`, `cosign`, `trivy` |

## 2. Stan na serwerze

buildah 1.42.1 (image-spec 1.1.1, runtime-spec 1.2.1), magazyn
`/danaco-nexus/danaco-cache/accounts/<konto>/local/share/containers/storage`, wspólny z `podman`
i osobny dla każdego konta. Podawaj pełne nazwy obrazów bazowych (`docker.io/library/alpine:3.20`).

## 3. Polecenia

| Polecenie | Działanie |
|---|---|
| `build -t NAZWA:TAG .` | budowa z `Containerfile` albo `Dockerfile`; `-f` inna ścieżka, `--layers` pamięć warstw |
| `build --format docker` | manifest Docker v2 (domyślnie OCI); potrzebny np. dla `HEALTHCHECK` |
| `from OBRAZ` / `from scratch` | kontener roboczy, zwraca jego nazwę |
| `run KONTENER -- polecenie` | polecenie w kontenerze roboczym (nowa warstwa) |
| `copy KONTENER źródło cel` | kopiowanie plików do kontenera |
| `config --cmd … --env … --label … --port …` | metadane obrazu |
| `commit KONTENER NAZWA:TAG` | zapis obrazu; potem `buildah rm KONTENER` |
| `unshare` + `mount` | system plików kontenera na hoście (obrazy bez powłoki) |
| `push NAZWA oci-archive:plik.tar` / `docker://registry/…` | eksport albo wysyłka |
| `images`, `rmi`, `containers`, `rm` | przegląd i sprzątanie |

## 4. Zasady i pułapki

1. **`buildah mount` wymaga `buildah unshare`** w trybie rootless; poza nim zwraca błąd.
   Cała praca na zamontowanym katalogu musi odbyć się wewnątrz `buildah unshare sh -c '…'`.
2. **Sprzątaj kontenery robocze** (`buildah rm`); widać je tylko w `buildah containers`, nie
   w `podman ps`.
3. **Obraz `scratch` nie ma powłoki**: `buildah run` w nim nie zadziała, pliki kopiuj `copy`.
4. **Stałe tagi i wersje obrazów bazowych**, nie `latest`; obraz do produkcji opisz SBOM
   (`syft`) i podpisz (`cosign`).
5. **Wieloetapowo**: etap budowy z kompilatorem, etap końcowy z samym artefaktem
   (`COPY --from=budowa`) — obraz jest mniejszy i nie zawiera narzędzi budowy.

## 5. Przepisy

### Przepis 1: obraz z Containerfile

```bash przepis
printf 'FROM docker.io/library/alpine:3.20\nRUN echo zbudowano > /znacznik\nCMD ["cat","/znacznik"]\n' > Containerfile
buildah build -q -t localhost/proba-buildah:1 . > /dev/null
podman run --rm localhost/proba-buildah:1
buildah rmi localhost/proba-buildah:1 > /dev/null
# oczekiwane: zbudowano
```

### Przepis 2: obraz skryptem z etykietą i poleceniem startowym

```bash przepis
c=$(buildah from docker.io/library/alpine:3.20)
buildah run "$c" -- sh -c 'echo warstwa > /w'
buildah config --cmd '["cat","/w"]' --label wersja=2 "$c"
buildah commit -q "$c" localhost/proba-buildah:2 > /dev/null
buildah rm "$c" > /dev/null
podman run --rm localhost/proba-buildah:2
buildah inspect --format '{{index .OCIv1.Config.Labels "wersja"}}' localhost/proba-buildah:2
buildah rmi localhost/proba-buildah:2 > /dev/null
# oczekiwane: warstwa
# oczekiwane: 2
```

### Przepis 3: obraz od zera i kontrola przez montowanie

```bash przepis
echo statyczny > plik.txt
c=$(buildah from scratch)
buildah copy "$c" plik.txt /plik.txt > /dev/null
buildah unshare sh -c "m=\$(buildah mount $c); cat \$m/plik.txt; buildah umount $c > /dev/null"
buildah rm "$c" > /dev/null
# oczekiwane: statyczny
```

### Przepis 4: budowa wieloetapowa

```bash przepis
printf 'FROM docker.io/library/alpine:3.20 AS budowa\nRUN echo artefakt > /out.txt\nFROM docker.io/library/busybox:1.37\nCOPY --from=budowa /out.txt /out.txt\nCMD ["cat","/out.txt"]\n' > Containerfile
buildah build --layers -q -t localhost/proba-buildah:3 . > /dev/null
podman run --rm localhost/proba-buildah:3
buildah rmi localhost/proba-buildah:3 > /dev/null
# oczekiwane: artefakt
```

### Przepis 5: eksport do archiwum OCI

```bash przepis
printf 'FROM docker.io/library/busybox:1.37\nCMD ["true"]\n' > Containerfile
buildah build -q -t localhost/proba-buildah:4 . > /dev/null
buildah push localhost/proba-buildah:4 oci-archive:obraz-oci.tar 2>&1 | tail -1
tar -tf obraz-oci.tar | grep -m1 index.json
buildah rmi localhost/proba-buildah:4 > /dev/null
# oczekiwane: Writing manifest to image destination
# oczekiwane: index.json
```

## 6. Powiązane programy

`podman` (uruchamianie, ten sam magazyn), `docker`, `syft` (SBOM), `cosign` (podpis),
`trivy` (skan podatności), `kind` (ładowanie obrazu do klastra).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `buildah` · danaco-id-0253 · plik `SKILL.md`
