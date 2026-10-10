---
name: hadolint
description: "Sprawdza pliki Dockerfile regułami dobrych praktyk DL (nieprzypięte obrazy i pakiety apt, pip, apk, ADD zamiast COPY, względny WORKDIR, USER root, sudo, CMD bez notacji JSON, niedozwolony rejestr w FROM, brakujące etykiety) i wbudowanym ShellCheckiem dla instrukcji RUN (hadolint 2.15.1); raporty tty, json, sarif, junit, checkstyle, gitlab_codeclimate. Używaj zawsze przy pisaniu, zmianie albo przeglądzie Dockerfile, przed budową obrazu, w haku pre-commit i w CI, także gdy użytkownik mówi tylko o poprawieniu obrazu kontenera."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/hadolint), offline, bez okna, nie wymaga dockera; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0728
  program: hadolint
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.15.1"
---

# hadolint — linter plików Dockerfile

Parsuje Dockerfile do drzewa składni i sprawdza każdą instrukcję regułami **DL** (praktyki Dockera),
a polecenia w `RUN` — wbudowanym ShellCheckiem (reguły **SC**). Nie buduje obrazu, nie potrzebuje
dockera ani sieci; setne części sekundy na plik. Na serwerze nie ma dockera, więc to podstawowa
kontrola Dockerfile przed wysłaniem do CI.

## Kiedy sięgać, a kiedy po inny program

- Każda zmiana Dockerfile (także `*.Dockerfile`, `Dockerfile.*`) przed commitem i budową.
- Przegląd obrazu klienta: przypięte wersje, użytkownik nie-root, sprzątanie cache menedżerów pakietów.
- Podatności pakietów w gotowym obrazie i polityki bezpieczeństwa konfiguracji — `trivy`
  (`trivy config`, `trivy image`) albo `checkov`; hadolint ich nie widzi.
- Skrypty `.sh` kopiowane do obrazu — `shellcheck` (hadolint sprawdza tylko treść `RUN`, i to okrojonym
  zestawem reguł: pętli po `ls` nie zgłasza).
- `docker-compose.yml` i inne YAML obok — `yamllint`.

## Sposób użycia

Zawsze dodawaj `--no-color`: hadolint koloruje wynik także w potoku i w pliku `-o`.

```bash przepis
printf 'FROM node:latest\nWORKDIR app\nRUN apt-get update && apt-get install -y curl\nADD . /app\nUSER root\nCMD npm start\n' > Dockerfile
hadolint --no-color Dockerfile || echo "kod=$?"
# oczekiwane: Dockerfile:1 DL3007 warning: Using latest
# oczekiwane: DL3000 error: Use absolute WORKDIR
# oczekiwane: DL3020 error: Use COPY instead of ADD
# oczekiwane: DL3025 warning
# oczekiwane: kod=1
```

Format wiersza: `plik:wiersz KOD poziom: opis`. Poziomy: error, warning, info, style.

```bash przepis
cp "$SKILL_DIR/assets/Dockerfile.wzorcowy" Dockerfile
hadolint --no-color Dockerfile && echo "wzorcowy: czysto"
# oczekiwane: wzorcowy: czysto
```

Wzorzec pokazuje zasady, które usuwają większość zgłoszeń: przypięty obraz, absolutny `WORKDIR`,
`--no-install-recommends` i `rm -rf /var/lib/apt/lists/*` w tym samym `RUN`, `pip --no-cache-dir`,
`COPY` zamiast `ADD`, nazwany etap w `COPY --from`, numeryczny użytkownik, `CMD` w notacji JSON
(sygnały trafiają wtedy do procesu, nie do powłoki).

### Próg porażki

Domyślny próg to `info`, więc kod 1 daje praktycznie każde zgłoszenie. `-t error` zmienia tylko
kod wyjścia — raport nadal zawiera wszystkie poziomy. `-t none` nie wyłącza porażki przy błędach;
tryb wyłącznie raportujący to `--no-fail`.

```bash przepis
printf 'FROM debian:12\nRUN apt-get install -y curl\n' > Dockerfile
hadolint --no-color -t error Dockerfile && echo "próg error: przechodzi"
printf 'FROM debian:12\nWORKDIR app\n' > Dockerfile
hadolint --no-color -t error Dockerfile || echo "błąd kod=$?"
hadolint --no-color --no-fail Dockerfile >/dev/null && echo "--no-fail kod=0"
# oczekiwane: DL3008 warning
# oczekiwane: próg error: przechodzi
# oczekiwane: DL3000 error: Use absolute WORKDIR
# oczekiwane: błąd kod=1
# oczekiwane: --no-fail kod=0
```

### Konfiguracja projektu i wyjątki

`.hadolint.yaml` w katalogu bieżącym (wzór w `assets/hadolint.yaml`) ustala próg, listę `ignored`,
zmianę poziomów (`override`), zaufane rejestry i schemat etykiet. `-V` wypisuje na stderr, który plik
konfiguracji został użyty — sprawdzaj, gdy uruchamiasz z innego katalogu niż korzeń repozytorium.

```bash przepis
cp "$SKILL_DIR/assets/hadolint.yaml" .hadolint.yaml
printf 'FROM ghcr.io/firma/obraz:1.0\nRUN apt-get install -y curl\n' > Dockerfile
hadolint --no-color -V Dockerfile 2>&1 || echo "kod=$?"
# oczekiwane: Configuration file used:
# oczekiwane: DL3026 error: Use only an allowed registry in the FROM image
# oczekiwane: DL3008 error
# oczekiwane: Label `maintainer` is missing
# oczekiwane: kod=1
```

Wyjątek w pliku: komentarz `# hadolint ignore=DL3008,DL3015` bezpośrednio nad instrukcją, a
`# hadolint global ignore=DL3059` na początku pliku. Opcja `--ignore` w wywołaniu powoduje, że lista
`ignored` z pliku konfiguracji jest pomijana — trzymaj wyjątki w jednym miejscu.

### Raporty maszynowe

```bash przepis
printf 'FROM debian\n' > Dockerfile
hadolint -f json Dockerfile > raport.json || true
python3 -c "import json; print([(r['code'], r['level'], r['line']) for r in json.load(open('raport.json'))])"
# oczekiwane: [('DL3006', 'warning', 1)]
```

Pola JSON: `code`, `column`, `file`, `level`, `line`, `message`. `-f sarif` dla GitHub code scanning,
`-f junit` i `-f checkstyle` dla serwerów CI, `-f gitlab_codeclimate` dla GitLab. `-` czyta Dockerfile
ze stdin (plik w raporcie nazywa się `-`).

## Pułapki

- `-o PLIK` bez `-f` zapisuje format tty z kodami kolorów — do pliku zawsze `-f json` albo `--no-color`.
- Hadolint nie zna wartości `ARG`: `FROM python:${W}` bez wartości domyślnej przechodzi bez zgłoszeń,
  choć budowa bez `--build-arg` da pusty tag. Każde `ARG` użyte w `FROM` przypnij wartością domyślną.
- Błąd składni (np. `RUNN`) zatrzymuje kontrolę reguł — popraw składnię i uruchom ponownie.
- Część reguł jest domyślnie wyłączona (np. DL3057, brak `HEALTHCHECK`); włącza je `--warning DL3057`
  albo sekcja `override`.
- Raporty zapisuj w `$TMPDIR` albo katalogu raportów CI; `~` jest zamknięty do zapisu.

## Pliki paczki

- `references/reguly-i-integracje.md` — czytaj, gdy trzeba naprawić konkretną regułę DL (tabela
  najczęstszych z poprawką, reguły apk, npm, yarn, wget), ustalić politykę etykiet i rejestrów albo
  wpiąć hadolint w lefthook, pre-commit lub CI.
- `assets/Dockerfile.wzorcowy` — wieloetapowy Dockerfile bez zgłoszeń, punkt odniesienia przy naprawie.
- `assets/hadolint.yaml` — wzorcowa konfiguracja projektu (skopiuj jako `.hadolint.yaml`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hadolint` · danaco-id-0728 · plik `SKILL.md`
