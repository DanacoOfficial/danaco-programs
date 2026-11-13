---
skill: sensors
danaco-id: danaco-id-1214
program: sensors
plik: references/configuration-and-sysfs.md
temat: "Plik sensors3.conf instalacji, własne etykiety przez -c, odczyt czujników bezpośrednio z /sys/class/hwmon i brakujące czujniki"
---

# Konfiguracja `sensors` i odczyt z sysfs

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz nadać czujnikom własne nazwy, gdy `sensors` nie pokazuje czujnika,
którego się spodziewasz, albo gdy temperatury trzeba odczytać bez programu — na danaco-kvm-gra2, gdzie
`sensors` nie jest zainstalowany, albo w skrypcie bez zależności.

## Spis treści

1. Skąd program bierze konfigurację
2. Własne etykiety i ukrywanie czujników
3. Struktura `/sys/class/hwmon`
4. Odczyt bez programu
5. Brakujący czujnik — co sprawdzić

## 1. Skąd program bierze konfigurację

`sensors` z `/danaco-nexus/danaco-programs/devops/lm-sensors` jest zbudowany z katalogiem konfiguracji
w instalacji (widać to w `libsensors.so`: ścieżki `.../lm-sensors/etc/sensors3.conf`,
`.../etc/sensors.conf`, `.../etc/sensors.d`):

| Plik | Stan na danaco-nexus |
|---|---|
| `/danaco-nexus/danaco-programs/devops/lm-sensors/etc/sensors3.conf` | domyślny plik lm-sensors: etykiety i `set` dla starszych układów płyt (`lm78`, `w83792d`, `w83795g` …) |
| `/danaco-nexus/danaco-programs/devops/lm-sensors/etc/sensors.d/` | pusty |
| `/etc/sensors3.conf` | z pakietu `libsensors-config`; ten program go nie czyta |

Dla `k10temp` i `nvme` domyślny plik nie ma wpisów — nazwy `Tctl`, `Composite` podaje sterownik.
Katalog programów jest tylko do odczytu, więc nie dopisuj tam plików; własna konfiguracja idzie przez
`-c`.

## 2. Własne etykiety i ukrywanie czujników

Składnia pliku (`man -l /danaco-nexus/danaco-programs/devops/lm-sensors/man/man5/sensors.conf.5`):

```text
chip "k10temp-*"
    label temp1 "Procesor Tctl"
    label temp3 "Rdzenie 0-7"
    label temp4 "Rdzenie 8-15"

chip "nvme-pci-0100"
    label temp1 "nvme0 zbiorcza"
    ignore temp2

chip "nvme-pci-0200"
    label temp1 "nvme1 zbiorcza"
    ignore temp2
```

Użycie: `sensors -c "$TMPDIR/czujniki.conf"`. Plik podany przez `-c` zastępuje domyślny w całości.
`-c -` czyta konfigurację ze standardowego wejścia:

```bash
printf 'chip "k10temp-*"\n  label temp1 "Procesor Tctl"\n' | sensors -c - 'k10temp-*'
```

Zmierzony wynik: wiersz `Procesor Tctl:  +67.5°C`. Instrukcje `set` (progi zapisywane do układu)
wymagają `sensors -s` i roota; `k10temp` i `nvme` ich nie obsługują.

Kopie własnych plików konfiguracji trzymaj w katalogu projektu, a nie w `~`.

## 3. Struktura `/sys/class/hwmon`

Każdy układ to katalog `/sys/class/hwmon/hwmonN`:

| Plik | Zawartość |
|---|---|
| `name` | nazwa sterownika: `k10temp`, `nvme` |
| `device` | dowiązanie do urządzenia (adres PCI) |
| `tempK_input` | temperatura w milistopniach (`39850` = 39,85 °C) |
| `tempK_label` | nazwa czujnika (`Tctl`, `Composite`, `Sensor 1`) |
| `tempK_max`, `tempK_crit`, `tempK_min` | progi w milistopniach (jeśli są) |
| `tempK_alarm` | 1 przy przekroczeniu |

Na danaco-nexus 09.10.2026: `hwmon0` → `nvme0` (`0000:01:00.0`), `hwmon1` → `nvme1` (`0000:02:00.0`),
`hwmon2` → `k10temp` (`0000:00:18.3`). Numer `N` może się zmienić po restarcie — identyfikuj po `name`
i `device`.

`sensors` buduje nazwę układu z nazwy sterownika i adresu: `nvme` + PCI `01:00.0` → `nvme-pci-0100`,
`k10temp` + `00:18.3` → `k10temp-pci-00c3`.

## 4. Odczyt bez programu

Wszystkie pliki są czytelne bez roota. Najkrótszy odczyt:

```bash
grep . /sys/class/hwmon/hwmon*/name /sys/class/hwmon/hwmon*/temp*_input
```

Z nazwami czujników i stopniami:

```bash
for f in /sys/class/hwmon/hwmon*/temp*_input; do
  printf '%s %s %s\n' "$(cat "${f%/*}/name")" "$(cat "${f%_input}_label" 2>/dev/null)" \
    "$(awk '{ printf "%.1f", $1 / 1000 }' "$f")"
done
```

Skrypt paczki robi to samo z ocenami progów: `bash scripts/temperatury.sh sysfs`. Na danaco-kvm-gra2
przesyłasz go przez standardowe wejście SSH, bez kopiowania pliku:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'bash -s sysfs' < "$SKILL_DIR/scripts/temperatury.sh"
```

Odczyt danaco-kvm-gra2 09.10.2026: `nvme-hwmon0 Composite 29.9` (high 80,85, crit 84,85),
`k10temp-hwmon2 Tctl 38.2`.

## 5. Brakujący czujnik — co sprawdzić

| Brakuje | Przyczyna | Sprawdzenie |
|---|---|---|
| wentylatory, napięcia | układ płyty niedostępny dla jądra (czujniki w BMC) | `ls /sys/class/hwmon/*/fan*_input` — brak |
| temperatura pamięci DDR5 | sterownik `spd5118` nie jest załadowany | `lsmod \| grep spd5118` — brak; ładowanie modułów należy do właściciela |
| temperatura karty sieciowej | sterownik `igb` nie rejestruje hwmon na tych kartach | `ls /sys/class/hwmon` |
| `k10temp` | moduł nie załadowany (inny procesor, maszyna wirtualna) | `lsmod \| grep k10temp` |
| dysk NVMe | dysk za kontrolerem RAID sprzętowym | `lsblk`, `nvme list` |

Na danaco-nexus moduły `ipmi_si`, `ipmi_devintf`, `acpi_ipmi` są załadowane, a urządzenie `/dev/ipmi0`
ma prawa `crw-------` (tylko root). Narzędzia IPMI (`ipmitool`) nie są zainstalowane; ich instalacja
wymaga zgody właściciela przez straż pakietów. `sensors-detect` tego nie rozwiąże i nie należy go
uruchamiać.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sensors` · danaco-id-1214 · plik `references/configuration-and-sysfs.md`
