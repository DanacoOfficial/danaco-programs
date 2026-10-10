---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/budowa-i-pamiec.md
temat: "Budowa z pamięcią podręczną: silnik budowy w docker na tym serwerze, pamięć warstw, buildah z pamięcią kompilatora"
---

# Budowa obrazu z pamięcią podręczną

## Kiedy czytać ten plik

Sięgnij po ten plik: gdy budowa trwa zbyt długo, gdy `docker build` zgłasza błąd składni `--mount`, lub gdy planujesz CI.

## Fakt o tym serwerze

`docker build` na danaco-nexus używa **starszego silnika budowy**: brak wtyczki `buildx` (`docker buildx version` kończy się
`unknown command`), a `DOCKER_BUILDKIT=1` daje błąd `BuildKit is enabled but the buildx component is missing`. Skutki:

| Funkcja | docker build (tu) | buildah build |
|---|---|---|
| etapy wieloetapowe, `COPY --from`, `ARG`, `HEALTHCHECK` | tak | tak (`HEALTHCHECK` wymaga `--format docker`) |
| pamięć warstw | tak, automatyczna | tak, `--layers` |
| `RUN --mount=type=cache` (pamięć kompilatora) | nie | tak |
| `RUN --mount=type=secret` | nie | tak |

Ostrzeżenie `DEPRECATED: The legacy builder` jest oczekiwane; to nie błąd. Instalacja `buildx` to pakiet systemowy
zatwierdzany przez Właściciela; do tego czasu nie dodawaj składni, której silnik nie zna.

## Pamięć warstw (działa w obu)

Warstwa jest użyta ponownie, gdy instrukcja i wszystko pod nią się nie zmieniły. Stąd kolejność: rzadko zmieniane pliki
manifestu zależności najpierw, kod na końcu (`dockerfile-wieloetapowy.md`, zasada 2). Zmierzone na usłudze Go:

| Zdarzenie | docker build |
|---|---|
| zimna budowa bez pamięci | 12–19 s |
| ponowna budowa bez zmian | 0,08 s |
| zmiana jednego pliku kodu | 8–14 s (kompilator startuje od zera) |

Rozrzut zależy od obciążenia serwera; porównuj pomiary wykonane w tym samym czasie (`pomiar-obrazu.sh` zapisuje czas).
Pamięć warstw psują: `COPY . .` przed instalacją zależności, brak `.dockerignore`, `ARG` z datą lub identyfikatorem
budowy zdefiniowany wcześnie, `RUN apt-get update` w osobnej warstwie od `install` (zostaje stara lista pakietów).

## Pamięć kompilatora: buildah

Kompilator ma własną pamięć (`/root/.cache/go-build`, `~/.cache/pip`, `~/.npm`). W warstwie ginie przy każdej zmianie kodu.
`--mount=type=cache` trzyma ją poza obrazem:

```bash
buildah build --layers -t localhost/usluga:proba -f assets/przyklad-go/Dockerfile.cache-buildah assets/przyklad-go
```

Zmierzone (ta sama usługa, 10.10.2026):

| Budowa po zmianie jednego pliku | Czas |
|---|---|
| `docker build`, bez pamięci kompilatora | 8–14 s |
| `buildah build --layers`, z `--mount=type=cache` | 2,0–2,2 s (zimna: 11,3 s) |

Około czterokrotne przyspieszenie przy małym projekcie; w dużych projektach (setki pakietów) różnica rośnie, bo
kompilacja przyrostowa pomija niezmienione pakiety. Obraz zbudowany przez buildah jest w magazynie `podman`, nie w demonie
docker. Wprowadzenie go do demona: `buildah push localhost/usluga:proba docker-daemon:usluga:proba`, a stosy compose,
które mają `image:`, widzą go dopiero po takim przeniesieniu. Szczegóły i pułapki: skill `buildah`.

Sekret potrzebny tylko podczas budowy (prywatny rejestr pakietów): `buildah build --secret id=klucz,src=plik .`
i w Dockerfile `RUN --mount=type=secret,id=klucz ...` (sprawdzone: sekret jest czytelny w tym `RUN` i nie zostaje w warstwach).
Wprowadzenie obrazu do demona docker sprawdzone poleceniem `buildah push OBRAZ docker-daemon:nazwa:tag`.

## Pamięć w CI

Pamięć warstw nie przenosi się między maszynami CI; potrzebny jest rejestr pamięci (`--cache-from`/`--cache-to` w silniku
BuildKit) albo trwały katalog magazynu na runnerze. W obu przypadkach pomiar jest ten sam: czas zimnej budowy i budowy po
zmianie jednego pliku, zapisane w raporcie.

## Pobieranie obrazów bazowych

Pierwsza budowa pobiera obrazy bazowe (kilkadziesiąt do kilkuset MB) — policz to osobno, bo zawyża czas „zimny”. Pomiar
czasu rób po pobraniu (`docker pull` przed `pomiar-obrazu.sh`), a pobranie podaj jako osobną liczbę.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/budowa-i-pamiec.md`
