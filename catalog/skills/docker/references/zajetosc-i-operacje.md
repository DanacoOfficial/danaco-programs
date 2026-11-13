---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/zajetosc-i-operacje.md
temat: "Zajętość dysku przez dockera (system df, obiekty nieużywane) i skutki operacji zmieniających opisywanych jako ostrzeżenie"
---

# Zajętość dysku i operacje zmieniające

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy na serwerze brakuje miejsca i trzeba ustalić, ile zajmuje docker i co dałoby
się odzyskać, albo gdy w raporcie trzeba opisać skutki poleceń `prune`, `rm`, `stop`, `restart` i
`compose down`. Asystent diagnostyki tych poleceń nie wykonuje — przygotowuje opis dla Właściciela.

## 1. Odczyt zajętości

| Polecenie | Co pokazuje |
|---|---|
| `docker system df` | suma dla obrazów, kontenerów, wolumenów lokalnych i pamięci budowania; kolumna `RECLAIMABLE` |
| `docker system df -v` | każdy obraz (`SIZE`, `SHARED SIZE`, `UNIQUE SIZE`, liczba kontenerów), każdy kontener (warstwa zapisu), każdy wolumen (rozmiar, liczba powiązań) |
| `docker system df -v --format json` | to samo jako jeden obiekt JSON z tablicami `Images`, `Containers`, `Volumes`, `BuildCache` |
| `docker image ls --filter dangling=true` | obrazy bez nazwy (`<none>`), zwykle pozostałość po przebudowie |
| `docker volume ls --filter dangling=true` | wolumeny bez żadnego kontenera |
| `docker ps -a --filter status=exited` | zatrzymane kontenery z warstwą zapisu |

Stan danaco-nexus 09.10.2026: 107 obrazów (48,1 GB, 16,7 GB do odzyskania), 40 kontenerów (177 MB
warstw zapisu), 74 wolumeny lokalne (984 MB, 397,8 MB do odzyskania), pamięć budowania 0 B; 67 obrazów
wiszących, 65 wolumenów bez kontenera, 27 kontenerów zatrzymanych.

## 2. Jak czytać kolumnę RECLAIMABLE

- Obrazy: rozmiar obrazów, których nie używa żaden kontener (także zatrzymany). Obraz poprzedniej
  wersji wdrożenia trafia tu, gdy jego kontenery usunięto — a jest potrzebny do szybkiego wycofania.
- Kontenery: warstwy zapisu kontenerów zatrzymanych. Kontener `migrate` z kodem 0 jest zatrzymany
  z założenia i pokazuje, jak przebiegła migracja.
- Wolumeny: wolumeny bez żadnego kontenera. Wolumen bazy projektu, którego kontenery usunięto
  (`compose down` bez `-v`), też tu jest — to wciąż dane.
- Pamięć budowania: warstwy pośrednie `docker build`; najbezpieczniejsza do odzyskania.

`RECLAIMABLE` to górna granica, nie zalecenie.

## 3. Różnica między system df a dyskiem

- `system df` liczy warstwy współdzielone raz i nie liczy dzienników kontenerów.
- Rzeczywiste bloki: `sudo dust -d 2 /danaco-nexus/danaco-cache/docker` albo `sudo du -sh` na
  podkatalogach `overlayfs`, `volumes`, `containers` (wymaga roota, katalog ma prawa 0710).
- Na danaco-kvm-gra2 katalog danych to `/danaco-kvm-gra2/danaco-cache/containers/docker`.
- Dzienniki kontenerów są ograniczone rotacją (`local` 20m × 3 na danaco-nexus, `json-file` 10m × 3 na
  danaco-kvm-gra2), więc nie rosną bez końca.

## 4. Operacje zmieniające — opis dla Właściciela

| Polecenie | Co usuwa lub zmienia | Odwracalne | Ryzyko na tych serwerach |
|---|---|---|---|
| `docker builder prune` | pamięć budowania | tak (przebudowa) | najniższe; dłuższa następna budowa |
| `docker image prune` | obrazy wiszące (`<none>`) | zwykle tak, jeśli rejestr je ma | obrazy budowane lokalnie nie wrócą bez budowy |
| `docker image prune -a` | wszystkie obrazy bez kontenera | nie dla obrazów lokalnych | utrata obrazu do wycofania wersji |
| `docker container prune` | wszystkie zatrzymane kontenery | nie | utrata dzienników i kodów wyjścia potrzebnych do diagnozy |
| `docker volume prune` | wolumeny bez kontenera (od Docker 23 tylko anonimowe; z `-a` także nazwane) | nie | utrata danych baz po `compose down` |
| `docker system prune` | zatrzymane kontenery, nieużywane sieci, obrazy wiszące, pamięć budowania | nie | jak `container prune` |
| `docker system prune -a --volumes` | wszystko powyżej plus obrazy bez kontenera i wolumeny anonimowe | nie | największe; nie zalecać bez inwentaryzacji |
| `docker rm NAZWA` | jeden kontener | nie | jak wyżej, dla jednego |
| `docker stop NAZWA` | zatrzymuje (SIGTERM, po 10 s SIGKILL) | tak (`start`) | przerwa w usłudze |
| `docker restart NAZWA` | stop i start | — | przerwa, utrata stanu w pamięci |
| `docker compose down` | kontenery i sieci projektu | częściowo (`up`) | z `-v` usuwa wolumeny projektu |

Opis w raporcie zawiera: polecenie, listę obiektów, których dotyczy (np. z `docker image ls --filter
dangling=true`), szacowany odzysk, skutki i rekomendację kolejności (najpierw pamięć budowania i obrazy
wiszące, na końcu wolumeny po potwierdzeniu, że nie są potrzebne).

## 5. Lista obiektów do decyzji

Zestawienie do raportu, bez wykonywania zmian:

```bash
# opcja-spoza-pomocy: --filter — pomoc podpoleceń: docker image ls --help, docker volume ls --help
# opcja-spoza-pomocy: --format — pomoc podpoleceń: docker image ls --help, docker volume ls --help
docker image ls --filter dangling=true --format '{{.ID}} {{.CreatedSince}} {{.Size}}'
docker volume ls --filter dangling=true --format '{{.Name}}'
docker ps -a --filter status=exited --format '{{.Names}} {{.Status}} {{.Label "com.docker.compose.project"}}'
```

Przy wolumenach podaj też projekt z etykiety `com.docker.compose.project`
(`docker volume inspect --format '{{index .Labels "com.docker.compose.project"}}' NAZWA`), żeby
Właściciel wiedział, do czego należały.

## 6. Kontenery cudzych projektów

Kontenery na hostach należą do projektów Nexus (produkcja, przedsionek) i usług danaco-kvm-gra2
(Nextcloud, Collabora, bazy). Asystent diagnostyki nie tworzy w demonie kontenerów prób, nie zatrzymuje
i nie usuwa kontenerów — nawet zatrzymanych od dni. Własne próby kontenerowe wykonuje `podman` w
magazynie konta.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/zajetosc-i-operacje.md`
