---
skill: lshw
danaco-id: danaco-id-1213
program: lshw
plik: references/lspci-and-lsusb.md
temat: "lspci (pciutils 3.14.0) i lsusb (usbutils 019): urządzenia, sterowniki i moduły jądra, identyfikatory, łącze PCIe, drzewo USB, uprawnienia"
---

# `lspci` i `lsusb`

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba ustalić, który sterownik obsługuje urządzenie PCI, jakie ma
identyfikatory producenta i modelu, z jaką prędkością pracuje łącze PCIe dysku lub karty, albo jakie
urządzenia USB są podłączone. Oba polecenia działają bez roota; szczegóły przestrzeni konfiguracji PCI
wymagają `sudo`.

## Spis treści

1. `lspci` — opcje
2. Sterowniki i moduły
3. Łącze PCIe
4. Urządzenia PCI na serwerach Danaco
5. `lsusb`
6. Uprawnienia i danaco-kvm-gra2

## 1. `lspci` — opcje

| Opcja | Działanie |
|---|---|
| (brak) | lista `adres klasa: producent model (rev)` |
| `-nn` | nazwy i identyfikatory: `[0200]`, `[8086:1533]` |
| `-k` | sterownik w użyciu i moduły jądra |
| `-v`, `-vv`, `-vvv` | szczegóły (BAR, przerwania, możliwości, łącze) |
| `-s [[dom:]bus:]slot[.func]` | wybrane urządzenie: `-s 06:00.0`, `-s 01:` |
| `-d [producent]:[urządzenie][:klasa]` | filtr identyfikatorów: `-d 144d:`, `-d ::0200` (karty Ethernet) |
| `-t` | drzewo magistral i mostów |
| `-D` | zawsze z domeną (`0000:06:00.0`) |
| `-mm` | wynik do parsowania (pola w cudzysłowach) |
| `-P`, `-PP` | ścieżka przez mosty |
| `-x` | zrzut szesnastkowy przestrzeni konfiguracji; potrojone `x` (pełna przestrzeń) tylko root |

Baza nazw: `/usr/share/misc/pci.ids`. Opcji `-q`, `-Q` (zapytania DNS do bazy) nie używaj — wysyłają
zapytania na zewnątrz.

## 2. Sterowniki i moduły

```bash
lspci -nnk -s 06:00.0
```

```text
06:00.0 Ethernet controller [0200]: Intel Corporation I210 Gigabit Network Connection [8086:1533] (rev 03)
	Subsystem: ASRock Incorporation Device [1849:1533]
	Kernel driver in use: igb
	Kernel modules: igb
```

- „Kernel driver in use” — sterownik faktycznie przypięty do urządzenia.
- „Kernel modules” — moduły, które mogłyby je obsłużyć. Brak pierwszego wiersza oznacza urządzenie bez
  sterownika (np. nieobsługiwana karta).
- Liczba urządzeń z przypiętym sterownikiem na danaco-nexus: 28 (`lspci -k | grep -c 'Kernel driver'`).
- Czujnik temperatury procesora to też urządzenie PCI: `00:18.3 … Data Fabric; Function 3`, sterownik
  `k10temp` (por. skill `sensors`).

## 3. Łącze PCIe

Prędkość i szerokość łącza są w przestrzeni konfiguracji, czytelnej tylko dla roota:

```bash
sudo lspci -vv -s 01:00.0 | grep -E 'LnkCap:|LnkSta:'
```

| Urządzenie (danaco-nexus) | `LnkCap` | `LnkSta` |
|---|---|---|
| `01:00.0` NVMe Samsung PM9A3 | 16GT/s, x4 | 16GT/s, x4 |
| `06:00.0` Intel I210 | 2.5GT/s, x1 | 2.5GT/s, x1 |

16GT/s to PCIe 4.0, 8GT/s — 3.0, 2.5GT/s — 1.0. `LnkSta` niższe niż `LnkCap` oznacza pracę poniżej
możliwości (zły slot, uszkodzone złącze, oszczędzanie energii). Bez `sudo` w miejscu możliwości jest
`Capabilities: <access denied>`.

## 4. Urządzenia PCI na serwerach Danaco

| Adres | Urządzenie | Sterownik |
|---|---|---|
| `01:00.0`, `02:00.0` | Samsung NVMe SSD Controller PM9A1/PM9A3/980PRO `[144d:a80a]` | `nvme` |
| `06:00.0`, `07:00.0` | Intel I210 Gigabit `[8086:1533]` | `igb` |
| `00:18.3` | AMD Data Fabric Function 3 | `k10temp` |
| `0d:00.0` | AMD 600 Series Chipset SATA Controller (podsystem ASMedia 1062) | `ahci` |
| `0c:00.0` i inne | AMD 600 Series Chipset USB 3.2 Controller | `xhci_hcd` |
| `09:00.0` (za mostem AST1150 `08:00.0`) | ASPEED Graphics Family (BMC) | brak przypiętego; moduł `ast` dostępny |

danaco-kvm-gra2 ma ten sam układ płyty (B650D4U) i procesor 9900X; jego dyski MZVL2512HCJQ (rodzina PM9A1)
mają ten sam identyfikator kontrolera `[144d:a80a]`, więc model odróżnia dopiero `lshw` albo `nvme list`.

## 5. `lsusb`

| Opcja | Działanie |
|---|---|
| (brak) | `Bus 001 Device 003: ID 046b:ffb0 American Megatrends, Inc. Virtual Ethernet.` |
| `-t` | drzewo portów z klasą i sterownikiem (`Driver=cdc_ether`, `Driver=usbhid`) i prędkością (`480M`, `10000M`) |
| `-v` | deskryptory; bez roota „Couldn't open device, some information will be missing” |
| `-s BUS:DEV` | wybrane urządzenie (`-s 1:3`) |
| `-d VID:[PID]` | filtr producenta (`-d 046b:`) |
| `-D /dev/bus/usb/001/003` | konkretne urządzenie z pliku |

Na danaco-nexus i danaco-kvm-gra2 jedyne urządzenia USB to wirtualne urządzenia BMC (American Megatrends:
koncentrator, karta Ethernet, klawiatura i mysz) oraz koncentratory główne `1d6b:0002` (USB 2.0) i
`1d6b:0003` (USB 3.0). Nowe urządzenie USB na serwerze w szafie oznacza fizyczny dostęp albo podłączony
nośnik z konsoli BMC — warto to odnotować.

## 6. Uprawnienia i danaco-kvm-gra2

| Działanie | Bez roota | Z `sudo` |
|---|---|---|
| `lspci`, `-nn`, `-k`, `-t`, `-d`, `-s` | tak | bez zmian |
| `lspci -vv` (łącze, możliwości) | `<access denied>` | pełne |
| pełny zrzut przestrzeni konfiguracji (potrojone `-x`) | nie | tak (zbędny w diagnostyce) |
| `lsusb`, `lsusb -t` | tak | bez zmian |
| `lsusb -v` | niepełne | pełne |

Na danaco-kvm-gra2 te same wersje (pciutils 3.14.0, usbutils 019):

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'lspci -nnk'
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo lspci -vv -s 01:00.0 | grep -E "LnkCap:|LnkSta:"'
ssh -o BatchMode=yes danaco-kvm-gra2 'lsusb -t'
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lshw` · danaco-id-1213 · plik `references/lspci-and-lsusb.md`
