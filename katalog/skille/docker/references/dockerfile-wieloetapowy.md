---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/dockerfile-wieloetapowy.md
temat: "Dockerfile wieloetapowy z małym obrazem: etapy, obraz końcowy, kolejność warstw, użytkownik, kontrola zdrowia, hadolint"
---

# Dockerfile wieloetapowy z małym obrazem

## Kiedy czytać ten plik

Sięgnij po ten plik: przy pisaniu lub poprawianiu każdego Dockerfile. Wzorzec zmierzony: `assets/przyklad-go/Dockerfile`
(usługa HTTP w Go) kontra `Dockerfile.przed` w tym samym katalogu.

## Zmierzone: przed i po (10.10.2026, danaco-nexus)

| Wersja | Obraz na dysku | Podatności (trivy) | HIGH+CRITICAL z poprawką |
|---|---|---|---|
| `FROM golang:1.24`, jeden etap, root | 1,44 GB (pobranie 348 MB) | 8505 (23 CRITICAL, 1386 HIGH) | 1254 |
| trzy etapy, `golang:1.24-alpine` → `scratch` | 8,6 MB | 42, wszystkie `stdlib` Go | 22 HIGH |
| to samo na `golang:1.25-alpine` | 8,7 MB | 13 | 3 |

Rozmiar spadł około 165 razy, liczba podatności około 650 razy. Dwa wnioski, których nie widać bez pomiaru:
po przejściu na `scratch` znikają podatności systemu, ale zostają te w bibliotece standardowej Go wkompilowanej
w binarium (trivy raportuje je jako `gobinary`), więc **wersję kompilatora podbijasz do najnowszej łatki**. Drugi:
zostało 13 podatności bez poprawki w gałęzi 1.25 — to wynik do raportu ryzyka, nie powód do dalszego szukania.

## Szkielet

```dockerfile
FROM golang:1.25-alpine AS budowa
WORKDIR /src
COPY go.mod ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /usluga .

FROM alpine:3.22 AS uzytkownik
RUN adduser -D -H -u 10001 usluga

FROM scratch
COPY --from=uzytkownik /etc/passwd /etc/passwd
COPY --from=budowa /usluga /usluga
USER 10001
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=2s --retries=3 CMD ["/usluga", "zdrowie"]
ENTRYPOINT ["/usluga"]
```

## Zasady, z uzasadnieniem

1. **Etap budowy nie trafia do obrazu końcowego.** Kompilator, nagłówki i narzędzia to setki megabajtów i tysiące
   podatności, których aplikacja nie używa. Do końcowego etapu kopiujesz tylko artefakt (`COPY --from=budowa`).
2. **Zależności przed kodem.** `COPY go.mod ./` i `RUN go mod download` stoją przed `COPY . .`. Zmiana kodu unieważnia
   warstwy od `COPY . .` w dół; pobrane zależności zostają w pamięci. W Node: `package*.json` i `npm ci`, w Pythonie:
   `requirements.txt` i `pip install`, w Rust: `Cargo.toml` i `Cargo.lock` oraz pusty `main.rs`, potem kod.
3. **Obraz końcowy wybierasz od najmniejszego, który wystarcza.** `scratch` (statyczne binarium), `distroless` (bez
   powłoki, z certyfikatami), `alpine` (powłoka, `apk`), `-slim` (Debian, gdy potrzebna glibc). Każdy krok w górę to
   więcej megabajtów i więcej CVE. Obraz Debiana ma setki podatności bez poprawki (trivy: 230 w `debian:bookworm-slim`).
4. **Kontrola zdrowia bez narzędzi z obrazu.** W `scratch` nie ma `wget` ani `curl`. Aplikacja ma podkomendę
   (`/usluga zdrowie`), która pyta własny port i kończy się kodem 0 lub 1. To też działa w `distroless`.
5. **Użytkownik numeryczny.** `USER 10001`, nie `USER root` ani brak instrukcji. W `scratch` nie ma `adduser`, więc
   użytkownika tworzy etap pośredni, a do końcowego trafia tylko `/etc/passwd`. Wolumeny z danymi muszą należeć do tego
   numeru (`chown` w etapie pośrednim albo `user:` w compose).
6. **Forma JSON dla `ENTRYPOINT` i `CMD`.** Forma powłoki (`CMD /usluga`) uruchamia `/bin/sh -c`, proces nie jest PID 1
   i nie dostaje SIGTERM, więc `docker stop` czeka 10 s i zabija. W `scratch` formy powłoki nie ma jak uruchomić.
7. **Tagi wersji, w produkcji digest.** `golang:1.25-alpine` jest powtarzalny z dokładnością do łatki; pełna powtarzalność
   to `golang:1.25-alpine@sha256:...` (odczyt: `docker image inspect --format '{{index .RepoDigests 0}}'`).
8. **`.dockerignore` obowiązkowo**: `.git`, pliki `*.md`, `Dockerfile*`, `*.env`, katalog sekretów, `node_modules`. Bez
   niego `COPY . .` wciąga repozytorium i sekrety, a każda zmiana pliku spoza kodu unieważnia pamięć warstw.
9. **Jedno `RUN` na jedną logiczną czynność.** Instalacja pakietów, usunięcie pamięci menedżera i jego pliki w tym samym
   `RUN` (apt: `--no-install-recommends` i `rm -rf /var/lib/apt/lists/*`; apk: `--no-cache`; pip: `--no-cache-dir`).
   Usunięcie w następnej warstwie nie zmniejsza obrazu, bo poprzednia warstwa zostaje.

## Warianty językowe (zasada ta sama)

| Język | Etap budowy | Etap końcowy | Uwaga |
|---|---|---|---|
| Go | `golang:X-alpine`, `CGO_ENABLED=0` | `scratch` | `-trimpath -ldflags="-s -w"` usuwa ścieżki i symbole z binarium |
| Rust | `rust:X-alpine` (cel musl) | `scratch` albo `alpine` | zależności w osobnej warstwie |
| Node | `node:X-alpine`, `npm ci` | `node:X-alpine`, `npm ci --omit=dev` | kopiuj `node_modules` produkcyjne, nie wszystkie |
| Python | `python:X-slim`, `pip wheel` albo `venv` | `python:X-slim` z gotowym `venv` | `alpine` bywa wolniejszy i większy przy kołach binarnych |

Obrazy tych wariantów budujesz i mierzysz tym samym skryptem; wzorzec Go jest jedynym sprawdzonym w paczce.

## Kontrola przed budową

```bash
hadolint --no-color Dockerfile
```

Hadolint nie widzi braku `USER` ani `HEALTHCHECK` (tę domyślnie wyłączoną regułę DL3057 włączysz `--warning DL3057`),
a `FROM python:${WERSJA}` z `ARG` bez wartości przepuszcza. Dlatego po budowie uruchamiasz `scripts/kontrola-obrazu.sh`,
który sprawdza także gotowy obraz i `trivy config`. Na `Dockerfile.przed` hadolint zgłosił tylko DL3025 (forma powłoki
`CMD`), a `trivy config` dodatkowo DS-0002 (root) i DS-0026 (brak kontroli zdrowia): dwa narzędzia łapią różne wady.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/dockerfile-wieloetapowy.md`
