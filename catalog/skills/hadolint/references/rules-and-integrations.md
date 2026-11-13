---
skill: hadolint
danaco-id: danaco-id-0728
program: hadolint
plik: references/rules-and-integrations.md
temat: "Najczęstsze reguły DL z naprawą, polityka rejestrów i etykiet, hak lefthook i pre-commit, CI"
---

# hadolint — reguły, polityka, integracje

Kiedy czytać ten plik: gdy hadolint zgłosił regułę DL i trzeba ją naprawić (tabela niżej),
gdy ustalasz politykę firmy dla obrazów (dozwolone rejestry, wymagane etykiety) albo wpinasz
hadolint w hak przed commitem i krok CI.

## Najczęstsze reguły i naprawa

| Kod | Problem | Naprawa |
|---|---|---|
| DL3006, DL3007 | obraz bez tagu albo `latest` | `FROM python:3.13-slim` albo digest `@sha256:…` |
| DL3008 | `apt-get install` bez wersji | `pakiet=wersja` albo świadome `# hadolint ignore=DL3008` |
| DL3009, DL3015 | listy apt w warstwie, zbędne zależności | `--no-install-recommends … && rm -rf /var/lib/apt/lists/*` w jednym `RUN` |
| DL3013, DL3042 | pip bez wersji, z cache | `pip install --no-cache-dir -r requirements.txt` |
| DL3018, DL3019 | `apk add` bez wersji i bez `--no-cache` | `apk add --no-cache curl=8.9.1-r0` |
| DL3016, DL3060 | `npm install -g` bez wersji, `yarn install` bez czyszczenia | `pnpm@9.12.0`, `yarn cache clean` w tym samym `RUN` |
| DL3020 | `ADD` dla plików | `COPY` (`ADD` tylko do archiwów i adresów URL) |
| DL3000, DL3003 | względny `WORKDIR`, `cd` w `RUN` | `WORKDIR /app` |
| DL3002, DL3004, DL3066 | root, `sudo`, nienumeryczny użytkownik | `USER 10001`; czynności roota przed przełączeniem |
| DL3025 | `CMD`, `ENTRYPOINT`, `HEALTHCHECK CMD` w formie powłoki | `CMD ["npm", "start"]` |
| DL4006 | potok w `RUN` bez pipefail | `SHELL ["/bin/bash", "-o", "pipefail", "-c"]` przed `RUN` |
| DL4001, DL3047 | jednocześnie wget i curl, wget z paskiem postępu | jedno narzędzie; `wget -q` |
| DL3022, DL3024 | `COPY --from` do nieistniejącego etapu, powtórzona nazwa etapu | `FROM … AS budowa`, unikalne nazwy |
| DL3059 | kilka `RUN` pod rząd | łącz powiązane kroki |
| DL4000 | `MAINTAINER` | `LABEL maintainer="…"` |
| DL3029 | `--platform` w `FROM` | platforma przy budowie (`docker buildx --platform`) |

## Polityka rejestrów i etykiet

- `--trusted-registry docker.io` (powtarzalne) albo `trustedRegistries` w `.hadolint.yaml` — obraz
  z innego rejestru daje `DL3026 error`.
- `--require-label wersja:semver` albo `label-schema` — brak etykiety to `DL3049 info` dla każdego
  etapu `FROM`, zły format `DL3056`. Formaty: `text`, `url`, `semver`, `hash`, `rfc3339`, `spdx`, `email`.
- `--strict-labels` zabrania etykiet spoza schematu.
- Etapy budowania też muszą spełniać schemat etykiet — dla nich dodaj wyjątek komentarzem.

Zmienne środowiskowe: `HADOLINT_IGNORE=DL3004` działa jak `--ignore`,
`HADOLINT_FAILURE_THRESHOLD=error` jak `-t error`.

## Hak przed commitem

lefthook:

```yaml
pre-commit:
  jobs:
    - name: hadolint
      glob: "{Dockerfile,Dockerfile.*,*.Dockerfile}"
      run: hadolint --no-color {staged_files}
```

pre-commit (binarium z PATH serwera, bez pobierania):

```yaml
repos:
  - repo: local
    hooks:
      - id: hadolint
        name: hadolint
        entry: hadolint --no-color
        language: system
        files: (^|/)(Dockerfile|.*\.Dockerfile|Dockerfile\..*)$
```

## CI

- GitHub: `hadolint -f sarif Dockerfile > hadolint.sarif` i wysyłka do code scanning.
- GitLab: `hadolint -f gitlab_codeclimate Dockerfile > gl-codequality.json` — pole `fingerprint`
  jest stabilne między przebiegami, więc GitLab rozpoznaje nowe i naprawione problemy.
- Serwery czytające checkstyle lub JUnit: `-f checkstyle --file-path-in-report docker/Dockerfile`.
- Zestaw kontroli obrazów: hadolint (praktyki), `trivy config` albo `checkov` (polityki),
  `trivy image` na obrazie zbudowanym w CI (podatności).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hadolint` · danaco-id-0728 · plik `references/rules-and-integrations.md`
