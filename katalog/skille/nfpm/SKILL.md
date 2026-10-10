---
name: nfpm
description: "Buduje paczki systemowe Linuksa .deb, .rpm, .apk (Alpine), Arch Linux (.pkg.tar.zst), .ipk i .msix z jednego pliku nfpm.yaml, bez dpkg-deb, rpmbuild i makepkg: pliki z prawami, pliki konfiguracyjne zachowywane przy aktualizacji, skrypty instalacji i usuwania, zależności, wersja ze zmiennej środowiska, podpis. Używaj zawsze, gdy pada „zrób paczkę .deb albo .rpm”, „spakuj program dla Debiana, Ubuntu, Fedory, Alpine”, „jedna konfiguracja paczek dla kilku dystrybucji”, „dodaj skrypt postinst”, „konfiguracja nadpisana przy aktualizacji”. Pełne wydanie Go z kompilacją robi goreleaser (ma nfpm w środku), podgląd i podpis gotowej paczki RPM rpm, AppImage linuxdeploy."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/nfpm, binarka Go), offline; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0794
  program: nfpm
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "2.47.0"
---

# nfpm

Jedna binarka Go, która z deklaracji YAML (metadane, lista plików, skrypty, zależności) zapisuje
paczkę w wybranym formacie. Nie kompiluje programu i nie sprawdza swojego wyniku — paczkę
zawsze obejrzyj niezależnym narzędziem (`dpkg-deb`, `rpm -qp`) i najlepiej zainstaluj w czystym
kontenerze.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `nfpm` (GitVersion 2.47.0) |
| formaty | `deb`, `rpm`, `srpm`, `apk`, `archlinux`, `ipk`, `msix` |
| kontrola wyniku | `dpkg-deb -f/-c` (systemowy), `rpm -qip/-qlp/--scripts`, `lintian` |

Kiedy co innego: wydanie projektu Go z kompilacją na wiele platform i paczkami naraz —
`goreleaser`; podgląd, budowa ze `.spec` i podpis RPM — `rpm` (`rpmbuild`, `rpmsign`); przenośny
plik bez instalacji — `linuxdeploy` i `appimagetool`; Flatpak — `flatpak-builder`; podpis
instalatora Windows — `osslsigncode`.

## Konfiguracja

Wzór: `assets/nfpm-wzor.yaml`. Najważniejsze pola:

- `name`, `version`, `release`, `arch` (`amd64`; nfpm sam tłumaczy na `x86_64` dla rpm, apk, arch),
  `maintainer` (bez niego ostrzeżenie o wycofaniu), `description` wielowierszowy (`|-`), `license`.
- `contents`: `src` → `dst`, `file_info.mode`; `type: config|noreplace` oznacza plik konfiguracji,
  którego zmian użytkownika aktualizacja nie nadpisze; `type: dir`, `type: symlink`.
- `scripts`: `preinstall`, `postinstall`, `preremove`, `postremove` — zawsze z `set -e`;
  sprzątanie danych przy `purge` w `postremove` (argument `$1` = `purge` w Debianie).
- `depends`, `recommends`, `conflicts`, `replaces`, `provides`.
- `${ZMIENNA}` w wartościach jest rozwijana ze środowiska — wersję podawaj z CI, nie edytuj pliku.

## Przepisy

### Jedna konfiguracja, cztery formaty

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" >/dev/null
for f in deb rpm apk archlinux; do WERSJA=1.2.3 nfpm pkg -p "$f" -t dist/ 2>&1 | grep -o 'created package: .*'; done
# oczekiwane: created package: dist/demo_1.2.3-1_amd64.deb
# oczekiwane: created package: dist/demo-1.2.3-1.x86_64.rpm
# oczekiwane: created package: dist/demo_1.2.3-r1_x86_64.apk
# oczekiwane: created package: dist/demo-1.2.3-1-x86_64.pkg.tar.zst
```

Nazwy plików różnią się konwencją formatu (`1.2.3-1` kontra Alpine `1.2.3-r1`, `amd64` kontra
`x86_64`) — w skryptach bierz nazwę z wiersza `created package:`, nie zgaduj jej.

### Kontrola zawartości paczek

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" >/dev/null
WERSJA=1.2.3 nfpm pkg -p deb -t dist/ >/dev/null 2>&1 && WERSJA=1.2.3 nfpm pkg -p rpm -t dist/ >/dev/null 2>&1
dpkg-deb -f dist/demo_1.2.3-1_amd64.deb Version Depends
dpkg-deb -c dist/demo_1.2.3-1_amd64.deb | grep -o -- '-rwxr-xr-x .*usr/bin/demo' | tr -s ' ' | cut -d' ' -f1,6
rpm -qp --configfiles dist/demo-1.2.3-1.x86_64.rpm
rpm -qp --scripts dist/demo-1.2.3-1.x86_64.rpm | grep -m1 purge
# oczekiwane: Version: 1.2.3-1
# oczekiwane: Depends: curl
# oczekiwane: -rwxr-xr-x ./usr/bin/demo
# oczekiwane: /etc/demo/demo.conf
# oczekiwane: if [ "$1" = "purge" ]; then rm -rf /var/lib/demo; fi
```

Jakość paczki `.deb` sprawdzaj dodatkowo `lintian --tag-display-limit 0 dist/*.deb` (brak
`E:`), a cykl instalacja → usunięcie → `purge` w czystym kontenerze docelowej dystrybucji
(`podman run --rm --network=none -v "$PWD/dist:/p:ro,Z" docker.io/library/debian:trixie …`),
nigdy na serwerze.

### Pułapki ścieżek i katalogu docelowego

```bash przepis
bash "$SKILL_DIR/scripts/projekt-probny.sh" >/dev/null
mkdir inny && cp nfpm.yaml inny/
(cd inny && WERSJA=1 nfpm pkg -p deb -t ../dist/ 2>&1) | grep -o 'Matching "./demo": file does not exist' || true
WERSJA=1 nfpm pkg -p deb -t brak/ 2>&1 | grep -o 'is a directory' || true
WERSJA=2.0.1 nfpm pkg -p deb -t dist/ 2>&1 | grep -o 'dist/demo_2.0.1-1_amd64.deb'
# oczekiwane: Matching "./demo": file does not exist
# oczekiwane: is a directory
# oczekiwane: dist/demo_2.0.1-1_amd64.deb
```

`src` jest względne wobec **bieżącego katalogu**, nie pliku konfiguracji: konfiguracja skopiowana
do `inny/` i uruchomiona stamtąd nie znajduje plików, a `-f inny/nfpm.yaml` z katalogu projektu
działa — uruchamiaj nfpm z katalogu projektu. Katalog z `-t …/` musi istnieć (inaczej mylący błąd „is a directory”).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `nfpm init` zniszczył konfigurację | `init` nadpisuje istniejący `nfpm.yaml` bez pytania | `nfpm init -f nowy.yaml` w pustym katalogu |
| `Matching "./plik": file does not exist` | `src` liczone od bieżącego katalogu | `cd` do katalogu projektu |
| `Open dist/: is a directory` | katalog docelowy nie istnieje | `mkdir -p dist` |
| konfiguracja klienta nadpisana przy aktualizacji | brak `type: config` / `config|noreplace` | oznacz plik jako konfigurację |
| po `purge` zostaje katalog z `postinstall` | brak sprzątania w `postremove` | obsłuż `$1 = purge` |
| `dpkg -i` kończy się kodem 1 „depends on …” | zależność zadeklarowana, brak w systemie | `apt-get install -f` u odbiorcy albo popraw `depends` |
| ostrzeżenie o polu `maintainer` | pole puste | dopisz `maintainer: "Imię <adres>"` |

Podpis paczek: `.deb` i `.rpm` podpisuje nfpm sekcją `deb.signature` / `rpm.signature` (klucz GPG
z pliku); gotowe RPM można też podpisać `rpmsign` (skill `rpm`).

## Pliki paczki

- `assets/nfpm-wzor.yaml` — skopiuj jako `nfpm.yaml` nowego projektu: komplet metadanych,
  konfiguracja `config|noreplace`, skrypty i wersja ze zmiennej `WERSJA`.
- `scripts/projekt-probny.sh` — uruchom w pustym katalogu, gdy potrzebujesz kompletu plików do
  próby (program, konfiguracja, skrypty, `nfpm.yaml`, `dist/`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nfpm` · danaco-id-0794 · plik `SKILL.md`
