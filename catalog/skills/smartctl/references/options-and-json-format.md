---
skill: smartctl
danaco-id: danaco-id-1204
program: smartctl
plik: references/options-and-json-format.md
temat: "Opcje smartctl 7.5 według grup z pomocy programu, typy urządzeń -d i budowa wyniku JSON do skryptów"
---

# Opcje smartctl i format JSON

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz opcji spoza tabeli w `SKILL.md`, dysku za kontrolerem albo
mostkiem USB (`-d`), albo gdy piszesz skrypt czytający wynik `smartctl -j` i musisz znać klucze JSON.
Opcje sprawdzono w pomocy `smartctl -h` wersji 7.5 na danaco-nexus.

## 1. Opcje informacyjne

| Opcja | Działanie | Uwagi |
|---|---|---|
| `-h`, `--help` | pomoc | bez roota |
| `-V`, `--version` | wersja i prawa autorskie | bez roota |
| `-i`, `--info` | identyfikacja urządzenia | model, numer seryjny, firmware, pojemność |
| `--identify` | słowa i bity IDENTIFY DEVICE | tylko ATA |
| `-g NAME`, `--get=NAME` | odczyt ustawienia: `all`, `apm`, `wcache`, `rcache` i inne | głównie ATA |
| `-a`, `--all` | wszystkie informacje SMART | najczęściej używana |
| `-x`, `--xall` | wszystko, także dzienniki rozszerzone | dłuższy wynik |
| `--scan` | lista urządzeń | bez roota |
| `--scan-open` | lista z otwarciem urządzeń | wymaga roota |

## 2. Zachowanie w czasie działania

| Opcja | Działanie |
|---|---|
| `-j`, `--json[=cgiosuvy]` | wynik JSON albo YAML (`--json=y`); litery zmieniają szczegółowość |
| `-q TYPE`, `--quietmode=TYPE` | `errorsonly`, `silent`, `noserial` (ATA) |
| `-d TYPE`, `--device=TYPE` | typ urządzenia (sekcja 4) |
| `-T TYPE`, `--tolerance=TYPE` | tolerancja błędów ATA |
| `-b TYPE`, `--badsum=TYPE` | postępowanie przy złej sumie kontrolnej |
| `-r TYPE`, `--report=TYPE` | zapis transakcji z urządzeniem (diagnostyka samego programu) |
| `-n MODE`, `--nocheck=MODE` | nie wybudzaj dysku w stanie `sleep`, `standby`, `idle` (ATA, SCSI) |

## 3. Odczyt danych i dzienników

| Opcja | Działanie |
|---|---|
| `-H`, `--health` | werdykt zdrowia |
| `-c`, `--capabilities` | możliwości SMART (ATA, NVMe) |
| `-A`, `--attributes` | atrybuty ATA albo log SMART/Health NVMe |
| `-f FORMAT`, `--format=FORMAT` | format atrybutów: `old`, `brief`, `hex` |
| `-l TYPE`, `--log=TYPE` | dziennik: `error`, `selftest`, `xerror`, `xselftest`, `devstat`, `scttemp`, `ssd`, `nvmelog,N,SIZE` i inne |
| `-v N,OPTION` | sposób wyświetlania atrybutu producenta (ATA) |
| `-F TYPE` | obejście znanych błędów firmware (ATA) |
| `-P TYPE`, `--presets=TYPE` | ustawienia z bazy dysków (ATA) |
| `-B [+]FILE`, `--drivedb=[+]FILE` | inna baza dysków |

## 4. Typy urządzeń `-d`

| Typ | Kiedy |
|---|---|
| `nvme` | dysk NVMe (wykrywany sam, `--scan` podaje go jawnie) |
| `sat` | dysk SATA przez warstwę SCSI (mostki USB, większość HBA) |
| `ata` | dysk ATA bezpośrednio |
| `scsi` | dysk SAS lub SCSI |
| `megaraid,N` | dysk N za kontrolerem LSI MegaRAID |
| `cciss,N`, `aacraid,H,L,ID`, `areca,N/E`, `3ware,N`, `hpt,L/M/N` | dyski za innymi kontrolerami sprzętowymi |
| `sntasmedia`, `sntjmicron`, `sntrealtek` | dyski NVMe w obudowach USB |
| `auto` | wykrywanie automatyczne (domyślne) |
| `test` | tylko wypisz wykryty typ i zakończ |

Na danaco-nexus i danaco-kvm-gra2 wszystkie dyski to NVMe bez kontrolera sprzętowego, więc `-d` nie
jest potrzebne.

## 5. Opcje zmieniające stan urządzenia

Tych opcji asystent diagnostyczny nie używa bez wyraźnego polecenia właściciela:

| Opcja | Skutek |
|---|---|
| `-t short`, `-t long`, `-t offline`, `-t conveyance` | uruchamia test własny dysku |
| `-C`, `--captive` | test w trybie blokującym (dysk niedostępny w czasie testu) |
| `-X`, `--abort` | przerywa trwający test |
| `-s on`, `-s off`, `--smart=VALUE` | włącza lub wyłącza SMART |
| `-o VALUE`, `-S VALUE` | automatyczne testy offline i zapis atrybutów (ATA) |
| `-s NAME,VALUE`, `--set=NAME,VALUE` | zmienia ustawienia: pamięć podręczna zapisu, APM, usypianie, `security-freeze` |

## 6. Budowa JSON (`smartctl -j -a` dla NVMe)

Klucze najwyższego poziomu zwrócone na danaco-nexus: `json_format_version`, `smartctl`,
`local_time`, `device`, `model_name`, `serial_number`, `firmware_version`, `nvme_pci_vendor`,
`nvme_total_capacity`, `nvme_number_of_namespaces`, `smart_support`,
`nvme_composite_temperature_threshold`, `temperature`, `nvme_namespaces`, `nvme_power_states`,
`smart_status`, `nvme_smart_health_information_log`, `spare_available`, `endurance_used`,
`power_cycle_count`, `power_on_time`, `nvme_error_information_log`, `nvme_self_test_log`.

| Ścieżka | Przykład | Znaczenie |
|---|---|---|
| `smartctl.exit_status` | `0` | kod wyjścia (maska bitów) |
| `smartctl.messages[].string` | `... failed: Permission denied` | komunikaty błędów |
| `smart_status.passed` | `true` | werdykt |
| `nvme_smart_health_information_log.percentage_used` | `0` | zużycie |
| `nvme_smart_health_information_log.media_errors` | `0` | błędy nośnika |
| `nvme_smart_health_information_log.critical_warning` | `0` | maska ostrzeżeń |
| `temperature.current` | `40` | temperatura °C |
| `nvme_composite_temperature_threshold.warning` | `80` | próg ostrzegawczy °C |
| `spare_available.current_percent` | `100` | zapas bloków |
| `endurance_used.current_percent` | `0` | zużycie (wspólne pole dla ATA i NVMe) |
| `power_on_time.hours` | `1271` | godziny pracy |
| `nvme_self_test_log.table[].self_test_result.string` | `Completed without error` | wyniki testów |

Pola `spare_available`, `endurance_used` i `power_on_time` są wspólne dla wielu typów dysków —
w skrypcie dla mieszanego parku dysków czytaj najpierw je.

## 7. Wyciąganie pól

```bash
sudo smartctl -j -a /dev/nvme0 | jq '{model: .model_name, ok: .smart_status.passed, used: .endurance_used.current_percent, temp: .temperature.current}'
sudo smartctl -j -a /dev/nvme0 | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["nvme_smart_health_information_log"]["media_errors"])'
```

Ocena całości z werdyktem: `python3 $SKILL_DIR/scripts/ocen-smart.py plik.json`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `smartctl` · danaco-id-1204 · plik `references/options-and-json-format.md`
