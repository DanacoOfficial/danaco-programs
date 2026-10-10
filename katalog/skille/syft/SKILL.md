---
name: syft
description: "Tworzy SBOM, czyli wykaz składników oprogramowania z wersjami, PURL i CPE (syft 1.54.0): z katalogu projektu, archiwum, pliku binarnego Go lub Rusta i obrazu kontenera z rejestru, w formatach SPDX, CycloneDX, JSON syft i tabeli, z wyborem katalogerów i wykluczeniami. Używaj zawsze, gdy trzeba sprawdzić, co dokładnie wchodzi w skład aplikacji lub obrazu, przygotować wykaz zależności do audytu, umowy albo wymagań łańcucha dostaw, dostarczyć wejście dla skanera podatności albo dołączyć SBOM do wydania."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0343
  program: syft
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "1.54.0"
---

# syft

Syft (Anchore) przegląda źródło katalogerami (pliki blokad i manifesty npm, PyPI, Go, Cargo, Maven,
Composer, RubyGems, pakiety apk, deb i rpm, informacje o modułach wbudowane w binaria Go i Rusta)
i wypisuje znalezione pakiety. Nie szuka podatności — to zadanie skanera, który czyta SBOM.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `syft` → nakładka do `/danaco-nexus/danaco-programs/devops/syft/program/syft` |
| wersja | syft 1.54.0 |
| źródła | `dir:KATALOG`, `file:ARCHIWUM_LUB_BINARIUM`, `registry:OBRAZ:TAG` (pobiera bez demona), `oci-archive:`, `docker-archive:` |
| formaty | `table`, `json`, `spdx-json`, `spdx-tag-value`, `cyclonedx-json`, `cyclonedx-xml`, `purls`, `syft-table` |
| czas | katalog z trzema manifestami 3,4 s; binarium syft (274 moduły Go) 1,2 s; `registry:alpine:3.20` 4,1 s |

Kiedy co innego: podatności w zależnościach lub obrazie — `trivy` (umie czytać SBOM: `trivy sbom`);
podpis SBOM i wydania — `cosign attest-blob`; drzewo zależności jednego ekosystemu — natywne `npm ls`, `uv tree`,
`cargo tree`.

## Przepisy

### Wykaz z katalogu projektu

```bash przepis
mkdir -p projekt && cd projekt
printf 'requests==2.32.3\nDjango==5.2.1\n' > requirements.txt
printf '{"name":"sklep","lockfileVersion":3,"packages":{"":{"name":"sklep","version":"1.0.0"},"node_modules/lodash":{"version":"4.17.21"}}}' > package-lock.json
cd ..
syft dir:projekt -q -o table
# oczekiwane: django    5.2.1    python
# oczekiwane: lodash    4.17.21  npm
```

Syft czyta to, co deklarują manifesty i pliki blokad — `requirements.txt` bez przypiętych wersji
da pakiety bez wersji. Skanuj projekt po instalacji zależności albo z plikami blokad.

### SPDX i CycloneDX jednym przebiegiem

```bash przepis
mkdir -p projekt && printf 'requests==2.32.3\n' > projekt/requirements.txt
syft dir:projekt -q -o spdx-json=sbom.spdx.json -o cyclonedx-json=sbom.cdx.json
python3 -c "import json; d=json.load(open('sbom.spdx.json')); print(d['spdxVersion'])"
python3 -c "import json; d=json.load(open('sbom.cdx.json')); print(d['bomFormat'], d['specVersion'])"
syft dir:projekt -q -o purls
# oczekiwane: SPDX-2.3
# oczekiwane: CycloneDX 1.7
# oczekiwane: pkg:pypi/requests@2.32.3
```

Kilka `-o format=plik` zapisuje kilka formatów naraz bez ponownego skanowania. SPDX zwykle
wymagają umowy i urzędy, CycloneDX — narzędzia bezpieczeństwa.

### Zawężenie: katalogery i wykluczenia

```bash przepis
mkdir -p projekt/testy
printf 'Django==5.2.1\n' > projekt/requirements.txt
printf 'pytest==8.3.0\n' > projekt/testy/requirements.txt
printf '{"name":"x","lockfileVersion":3,"packages":{"node_modules/lodash":{"version":"4.17.21"}}}' > projekt/package-lock.json
syft dir:projekt -q --select-catalogers python --exclude './testy/**' -o purls
# oczekiwane: pkg:pypi/django@5.2.1
```

`--select-catalogers` ogranicza ekosystemy (tu bez npm), `--exclude` pomija ścieżki (wzorzec
względem skanowanego katalogu, zaczynający się od `./`).

### Moduły wbudowane w plik binarny

```bash przepis
syft file:/danaco-nexus/danaco-programs/devops/syft/program/syft -q -o table | grep -c go-module
# oczekiwane: 274
```

Binaria Go i Rusta (z `cargo auditable`) niosą listę modułów, z których powstały — syft odczyta
ją bez kodu źródłowego. Tu 274 moduły samego syft.

## Obrazy kontenerów

```bash
syft registry:alpine:3.20 -q -o table                    # pobiera warstwy bez demona; 4,1 s
syft registry:rejestr.example.pl/sklep@sha256:4f1c… -o spdx-json=sbom.spdx.json
syft oci-archive:obraz.tar -o cyclonedx-json=sbom.cdx.json   # obraz zapisany przez podman save --format oci-archive
```

Skanuj obraz po skrócie, nie po `latest`, i dołącz SBOM do tego samego skrótu
(`cosign attest --type spdxjson`). Wynik dla `alpine:3.20` zaczyna się od `alpine-baselayout
3.6.5-r0 apk`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| pakiety bez wersji | manifest bez przypiętych wersji | skanuj pliki blokad albo zainstalowane środowisko |
| brak zależności Node | brak `package-lock.json` i `node_modules` | `npm install` albo plik blokady |
| SBOM za duży, z narzędziami testów | skanowanie całego repozytorium | `--exclude`, `--select-catalogers` |
| „syft nie znalazł podatności” | syft nie skanuje podatności | `trivy sbom sbom.cdx.json` |
| `WARN convert is an experimental feature` | `syft convert` | zamiast konwersji wygeneruj od razu kilka `-o` |
| inny wynik przy ponownym skanie obrazu | tag przestawiony na nowy obraz | skrót `@sha256:` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `syft` · danaco-id-0343 · plik `SKILL.md`
