---
skill: nvme
danaco-id: danaco-id-1205
program: nvme
plik: references/polecenia-i-opcje.md
temat: "Podpolecenia nvme-cli 2.16 do odczytu, wspólne opcje (-o json, -H, -e, --dry-run) i budowa wyniku JSON"
---

# Polecenia i opcje nvme

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebujesz opcji konkretnego podpolecenia, formatu wyjścia albo kluczy JSON
do skryptu. Opcje sprawdzono w pomocy `nvme <podpolecenie> --help` wersji 2.16 na danaco-nexus.

## 1. Składnia

```bash
nvme <podpolecenie> [<urządzenie>] [<opcje>]
```

Urządzenie to kontroler (`/dev/nvme0`), przestrzeń nazw (`/dev/nvme0n1`) albo adres MCTP. Pomoc:
`nvme help` (lista podpoleceń i wtyczek), `nvme help <podpolecenie>` albo `nvme <podpolecenie> --help`.
Pomoc zawiera sekwencje formatujące terminala (pogrubienie `[1m`).

## 2. Wspólne opcje podpoleceń odczytu

| Opcja | Działanie |
|---|---|
| `--output-format=<FMT>`, `-o <FMT>` | `normal`, `json`, `binary` |
| `--output-format-version=<NUM>` | wersja formatu JSON: 1 albo 2 |
| `--verbose`, `-v` | więcej szczegółów |
| `--human-readable`, `-H` | rozpisanie pól bitowych (`smart-log`, `id-ctrl`) |
| `--raw-binary`, `-b` | surowe bajty struktury |
| `--timeout=<NUM>`, `-t <NUM>` | limit czasu komendy w milisekundach |
| `--dry-run` | pokaż komendę zamiast ją wysłać (nadal wymaga otwarcia urządzenia) |
| `--no-retries` | bez ponawiania przy błędzie |
| `--namespace-id=<NUM>`, `-n <NUM>` | przestrzeń nazw (np. dla `smart-log`, `id-ns`) |

## 3. Podpolecenia odczytu

| Podpolecenie | Opcje szczególne | Wynik |
|---|---|---|
| `list` | `-o json`, `-v` | dyski, przestrzenie nazw, zajętość, firmware |
| `list-subsys` | `-o json` | podsystemy z NQN, ścieżki i ich stan |
| `show-topology` | `-o json` | drzewo podsystem, przestrzeń nazw, kontroler |
| `smart-log` | `-H`, `-n` | log SMART/Health (0x02) |
| `error-log` | `--log-entries=<NUM>`, `-e <NUM>` | dziennik błędów (0x01) |
| `fw-log` | `-b` | sloty firmware (0x03) |
| `self-test-log` | `--dst-entries=<NUM>`, `-e <NUM>` | dziennik testów własnych (0x06) |
| `effects-log` | `-o json` | wpływ komend na dane (0x05) |
| `supported-log-pages` | `-o json` | dostępne strony logów |
| `id-ctrl` | `-H`, `--vendor-specific`, `-V` | identyfikacja kontrolera |
| `id-ns` | `-n 1`, `-H` | identyfikacja przestrzeni nazw, formaty LBA |
| `list-ns` | — | identyfikatory przestrzeni nazw |
| `get-feature` | `-f <FID>`, `-H` | odczyt ustawienia kontrolera (nie zmienia go) |
| `show-regs` | `-H` | rejestry kontrolera (wymaga urządzenia znakowego) |
| `version` | — | wersja nvme-cli i libnvme |

## 4. Budowa JSON

### `nvme list -o json` (bez roota)

```json
{"Devices": [{"NameSpace": 1, "DevicePath": "/dev/nvme0n1", "GenericPath": "/dev/ng0n1",
  "Firmware": "GDC5A02Q", "ModelNumber": "SAMSUNG MZQL2960HCJR-00A07", "SerialNumber": "...",
  "UsedBytes": 871459614720, "MaximumLBA": 1875385008, "PhysicalSize": 960197124096, "SectorSize": 512}]}
```

### `nvme list-subsys -o json` (bez roota)

Lista obiektów z `HostNQN`, `HostID` i `Subsystems[]`; każdy podsystem ma `Name`, `NQN` i `Paths[]`
z polami `Name`, `Transport`, `Address`, `State` (`live`).

### `nvme smart-log -o json` (root)

Płaski obiekt z polami opisanymi w `references/interpretacja-logow.md`; temperatury w kelwinach.
Przy błędzie wynik to `{"error": "/dev/nvme0: Permission denied"}` i kod wyjścia 1.

### `nvme fw-log -o json` (root)

```json
{"nvme0": {"Active Firmware Slot (afi)": 2, "Firmware Rev Slot 1": "5850791922532303943 (GDC5A02Q)"}}
```

### `nvme self-test-log -o json` (root)

Klucze `Current Device Self-Test Operation`, `Current Device Self-Test Completion` i
`List of Valid Reports[]` z polami `Self test result`, `Self test code`, `Power on hours`.

## 5. Wyciąganie pól

```bash
nvme list -o json | jq -r '.Devices[] | "\(.DevicePath) \(.Firmware) \(.UsedBytes / 1e9 | floor) GB"'
sudo nvme smart-log /dev/nvme0 -o json | jq '{temp_c: (.temperature - 273), used: .percent_used, media: .media_errors}'
sudo nvme id-ctrl /dev/nvme0 -o json | jq '{wctemp_c: (.wctemp - 273), cctemp_c: (.cctemp - 273)}'
```

Ocena z werdyktem: `python3 $SKILL_DIR/scripts/ocen-nvme.py --prog-temp 80 plik.json`.

## 6. Kody wyjścia

| Sytuacja | Kod |
|---|---|
| poprawny odczyt | 0 |
| `Permission denied` (brak roota) | 1 |
| nieznane podpolecenie albo zła opcja | różny od 0, wypisuje pomoc |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nvme` · danaco-id-1205 · plik `references/polecenia-i-opcje.md`
