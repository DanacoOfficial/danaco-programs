---
skill: veeamconfig
danaco-id: danaco-id-1220
program: veeamconfig
plik: references/polecenia-i-opcje.md
temat: "Grupy poleceń veeamconfig 13.1.1.4 z pomocy programu: odczyt i zmiana, opcje podpoleceń, kody wyjścia"
---

# Polecenia i opcje veeamconfig

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz polecenia albo opcji spoza tabeli w `SKILL.md`, gdy chcesz
sprawdzić, czy podpolecenie tylko czyta, albo gdy budujesz wywołanie do skryptu. Listę zebrano z
`sudo veeamconfig help` i `sudo veeamconfig <grupa> help` na danaco-nexus (wersja 13.1.1.4). Pomoc
jest dostępna tylko przez `sudo`.

## 1. Składnia

```bash
sudo veeamconfig <grupa> <polecenie> [--opcja wartość]
sudo veeamconfig <grupa> help
sudo veeamconfig <grupa> <polecenie> --help
```

## 2. Grupy poleceń

| Grupa | Przeznaczenie | Polecenia odczytu | Polecenia zmieniające |
|---|---|---|---|
| `job` | zadania kopii | `list`, `info` | `start`, `create`, `edit`, `delete` |
| `session` | sesje (przebiegi zadań) | `list`, `info`, `log` | `stop`; `ui` interaktywne |
| `repository` | repozytoria kopii | `list` | `create`, `edit`, `rescan`, `delete` |
| `backup` | kopie w repozytoriach | `list`, `info`, `show` | `delete`, `import`, `mount`, `restore`, `export`, `rescan` |
| `point` | punkty przywracania | `list` | `mount`, `restore`, `export` |
| `schedule` | harmonogram zadań | `show` | `enable`, `disable`, `set`, `activefull`, `synthfull` |
| `license` | licencja agenta | `show` | `install`, `remove` |
| `mode` | tryb pracy i zarządzanie z portalu | `info` | `reset`, `setVbrSettings`, `syncNow`, `exportDebugLogs` |
| `config` | przeniesienie konfiguracji | — | `import`, `export` |
| `vbrServer` | połączenia z serwerami Veeam Backup and Replication | `list`, `info` | `add`, `edit`, `resync`, `delete` |
| `cloud` | dostawcy chmury (Cloud Connect) | `list` | `add`, `edit`, `resync`, `delete` |
| `objectStorage` | repozytoria w magazynie obiektowym | — | `createRepository`, `editRepository` |
| `healthcheck` | kontrola zdrowia kopii | `show` | `enable`, `disable`, `set` |
| `gfs` | retencja długoterminowa GFS | `show` | `set`, `enable`, `disable` |
| `aap` | przetwarzanie spójne z aplikacjami | `show` | `set`, `disable`, `disableAll` |
| `agreement` | akceptacja umów licencyjnych | `show` | `acceptEula`, `acceptThirdPartyLicenses` |
| `grabLogs` | paczka dzienników dla wsparcia producenta | — | zapisuje paczkę dzienników |
| `patchIso`, `downloadIso` | obraz nośnika odzyskiwania | — | zapisują obrazy ISO |
| `ui` | interfejs tekstowy | — | interfejs pełnoekranowy |
| `version`, `--version`, `-v` | wersja produktu | wersja | — |

## 3. Opcje poleceń odczytu

| Polecenie | Opcje |
|---|---|
| `job list` | `--sortByTime`, `--sortByName`, `--reverseSort` |
| `job info` | `--id <value>`, `--name <value>` |
| `session list` | `--24` (ostatnia doba), `--7` (ostatni tydzień), `--jobId <value>` |
| `session info` | `--id <value>` |
| `session log` | `--id <value>`, `--color` |
| `backup info` | `--id <value>` |
| `point list` | `--backupId <value>` |
| `schedule show` | `--jobId <value>`, `--jobName <value>` |
| `repository list`, `license show`, `mode info` | bez opcji |

Identyfikatory można podawać z nawiasami klamrowymi (`{336de46c-...}`) i bez nich.

## 4. Opcje poleceń zmieniających (tylko do rozpoznania w zleceniu)

| Polecenie | Opcje | Skutek |
|---|---|---|
| `job start` | `--id`, `--name`, `--retriable`, `--activeFull`, `--nosnap` | uruchamia kopię; `--activeFull` pełną od zera; `--nosnap` bez migawki (niespójna kopia) |
| `session stop` | `--id`, `--force` | przerywa sesję |
| `mode reset` | — | odłącza agenta od portalu (tryb samodzielny) |

## 5. Kody wyjścia

| Sytuacja | Kod |
|---|---|
| poprawny odczyt przez `sudo` | 0 |
| brak roota (`Permission denied`, `Failed to connect ... veeamservice.sock`) | 255 |
| nieistniejące ID sesji (`Failed to get job session by id`) | 255 |

## 6. Formaty wyników

Program nie ma wyjścia JSON. Wyniki to tabele z kolumnami oddzielonymi wieloma spacjami
(`job list`, `session list`, `repository list`, `backup list`, `point list`) albo bloki `Pole: wartość`
z wcięciami (`job info`, `session info`, `license show`, `mode info`). Do oceny w skrypcie służy
`scripts/ocen-sesje-veeam.py`, który dzieli wiersze po co najmniej dwóch spacjach.

## 7. Przykłady

```bash
sudo veeamconfig job info --name vspc-tenant-cc1-878952-danaco-nexus-14d_retention
sudo veeamconfig schedule show --jobName vspc-tenant-cc1-878952-danaco-nexus-14d_retention
sudo veeamconfig session list --24
sudo veeamconfig session log --id 94f2a449-b5d7-4b6c-a88a-f50f3e5e66c4 | grep -F '[error]'
sudo veeamconfig backup list
sudo veeamconfig point list --backupId b4fa9aed-5ae7-4157-963d-43d8603ce3c8
sudo veeamconfig license show
sudo veeamconfig mode info
```

Każde wywołanie (także odczyt) jest zapisywane w `/var/log/veeam/config/veeamconfig.log`.

## 8. Dobór polecenia do pytania

| Pytanie właściciela | Polecenie odczytu |
|---|---|
| czy dzisiejsza kopia się udała | `session list --24` |
| dlaczego kopia się nie udała | `session log --id` dla sesji ze stanem `Failed` |
| ile danych przesłano i jak długo trwała kopia | `session info --id` |
| o której startuje kopia i czy działa samoczynnie | `schedule show --jobName` |
| ile dni przechowujemy kopie i czy są chronione przed usunięciem | `job info --name` (retencja, niezmienność) |
| czy repozytorium jest osiągalne | `repository list` (kolumna dostępności) |
| z której chwili można odtworzyć serwer | `backup list`, potem `point list --backupId` |
| kto zarządza agentem i czy wolno zmieniać lokalnie | `mode info` |
| czy umowa licencyjna jest zaakceptowana | `agreement show` |

Zawsze zaczynaj od listy sesji: jeśli ostatnia sesja jest udana i świeża, dalsze polecenia służą
tylko do raportu. Gdy jest nieudana, kolejność to dziennik sesji, szczegóły sesji, dziennik modułu
migawek i dopiero na końcu konfiguracja zadania.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `veeamconfig` · danaco-id-1220 · plik `references/polecenia-i-opcje.md`
