---
name: lshw
description: "lshw 02.19 (Hardware Lister): inwentarz sprzętu serwera jako drzewo, lista ścieżek (-short), adresy magistral (-businfo) albo JSON i XML, z filtrem klasy (-class disk, memory, network, storage, processor, system); pełne dane (moduły pamięci, płyta, liczba rdzeni) tylko przez sudo, bez roota ostrzeżenie i dane niepełne. W paczce także lspci (urządzenia PCI i sterowniki, -nnk), lsusb (USB, -t) i dmidecode (SMBIOS: RAM, płyta, BIOS, wymaga sudo, -t memory, -s klucz). Sięgaj po ten skill przy zleceniach: jaki sprzęt ma serwer, ile i jakiej pamięci RAM, jaki model dysku i karty sieciowej, jaki sterownik obsługuje urządzenie, wersja BIOS, numery seryjne do zgłoszenia serwisowego, porównanie sprzętu danaco-nexus i danaco-server."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program lshw: GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie lshw, lspci, lsusb, dmidecode (pełne dane lshw i dmidecode przez sudo); danaco-server: te same wersje w /usr/bin i /usr/sbin przez ssh danaco-server; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1213
  program: lshw
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "02.19"
---

# lshw — inwentarz sprzętu serwera

Polecenie `lshw` zbiera opis sprzętu z wielu źródeł jądra (`/proc`, `/sys`, PCI, USB, NVMe, SMBIOS) i
wypisuje go jako drzewo: płyta, procesor, pamięć, mosty PCI, kontrolery, dyski, partycje, karty sieciowe,
grafika. Ten sam pakiet narzędzi diagnostyki sprzętu obejmuje w tym skillu polecenia pomocnicze:
`lspci` (urządzenia PCI i sterowniki), `lsusb` (urządzenia USB) i `dmidecode` (tablice SMBIOS: moduły
pamięci, płyta, BIOS).

Najważniejsza wiedza: bez roota `lshw` wypisuje na stderr ostrzeżenie „WARNING: you should run this
program as super-user.” i pomija dane z SMBIOS — nie ma modułów pamięci, nazwy płyty ani liczby
rdzeni, a pamięć pokazuje z `/proc` (130 GiB zamiast 128 GiB). Do inwentarza uruchamiaj `sudo lshw`.
`dmidecode` bez roota kończy się błędem (kod 1). Nazwa płyty i wersja BIOS są jednak czytelne bez roota
w `/sys/class/dmi/id`.

Ten plik jest rdzeniem paczki. Szczegóły i skrypt wymienia sekcja „Pliki paczki” na końcu.

## 1. Do czego służy `lshw`

- Jaki sprzęt ma serwer: procesor, pamięć, dyski, karty sieciowe, grafika.
- Ile i jakiej pamięci RAM jest w których gniazdach (z `sudo`).
- Model i numer seryjny dysku lub karty do zgłoszenia serwisowego.
- Który sterownik obsługuje urządzenie i jaki ma stan łącza (sieć).
- Porównanie sprzętu danaco-nexus i danaco-server.
- Raport inwentarza w JSON do dokumentacji.

## 2. Kiedy inny program zamiast `lshw`

| Zadanie | Program | Dlaczego |
|---|---|---|
| sterownik i identyfikatory urządzenia PCI | `lspci -nnk` | szybciej, bez roota, z modułami jądra |
| urządzenia USB i ich drzewo | `lsusb`, `lsusb -t` | czytelniej niż `lshw -class bus` |
| moduły pamięci, BIOS, numery SMBIOS | `sudo dmidecode -t memory` / `-t bios` | pełne pola SMBIOS (kanał, prędkość skonfigurowana) |
| dyski, partycje, punkty montowania | `lsblk` | rozmiary, systemy plików, montowanie |
| zdrowie dysku | `smartctl`, `nvme smart-log` | `lshw` nie czyta SMART |
| temperatury | `sensors` | `lshw` nie pokazuje czujników |
| procesor szczegółowo (flagi, topologia) | `lscpu` | czytelniej |
| stan łącza sieciowego i adresy | `ip -br link`, `ip -br addr` | `lshw` tylko konfiguracja sterownika |

## 3. Instalacja i ścieżki na serwerze

| Polecenie | Ścieżka | Pakiet i wersja | Bez roota |
|---|---|---|---|
| `lshw` | `/danaco-nexus/danaco-programs/bin/lshw` → `/usr/bin/lshw` | `lshw` 02.19.git.2021.06.19.996aaad9c7-2.1ubuntu3 | ostrzeżenie, dane niepełne |
| `lspci` | `/danaco-nexus/danaco-programs/bin/lspci` → `/usr/bin/lspci` | `pciutils` 3.14.0 | tak; `-vv` bez przestrzeni konfiguracji (`<access denied>`) |
| `lsusb` | `/danaco-nexus/danaco-programs/bin/lsusb` → `/usr/bin/lsusb` | `usbutils` 019 | tak; `-v` niepełny („Couldn't open device”) |
| `dmidecode` | `/danaco-nexus/danaco-programs/bin/dmidecode` → `/usr/sbin/dmidecode` | `dmidecode` 3.6 | nie (kod 1, „Permission denied”) |

`lshw -version` w tej kompilacji wypisuje pusty wiersz; wersję podaje
`dpkg-query -W -f '${Version}\n' lshw`.

danaco-server ma te same pakiety i wersje (sprawdzone 09.10.2026), wszystkie cztery polecenia w `/usr/bin`
i `/usr/sbin`.

## 4. Szybki start

```bash
sudo lshw -short                       # całe drzewo w tabeli: ścieżka, urządzenie, klasa, opis
sudo lshw -short -class memory         # pamięć: suma i moduły
lshw -short -class network 2>/dev/null # karty sieciowe (działa bez roota)
sudo lshw -json -quiet > "$TMPDIR/sprzet.json"
lspci -nnk                             # PCI ze sterownikami
sudo dmidecode -t memory               # moduły RAM z SMBIOS
bash $SKILL_DIR/scripts/inwentarz.sh   # zwięzły inwentarz
```

## 5. Formaty wyjścia `lshw`

| Opcja | Wynik |
|---|---|
| (brak) | drzewo z wcięciami, pełne atrybuty (`*-cpu`, `product:`, `configuration:`) |
| `-short` | tabela `H/W path  Device  Class  Description` |
| `-businfo` | tabela `Bus info  Device  Class  Description` (`pci@0000:06:00.0`, `usb@1:9.3`, `nvme@0:1`) |
| `-json` | JSON: całe drzewo jako obiekt, z `-class` tablica obiektów |
| `-xml` | XML |
| `-html` | strona HTML |

Opcje dodatkowe: `-class KLASA` (także `-C`, `-c`, powtarzalna), `-quiet` (bez postępu), `-sanitize`
(usuwa numery seryjne: `serial: [REMOVED]`), `-numeric` (identyfikatory PCI i USB), `-notime` (bez
znaczników czasu), `-disable TEST` / `-enable TEST` (np. `-disable usb`).

## 6. Klasy sprzętu

| Klasa | Co obejmuje na danaco-nexus |
|---|---|
| `system` | komputer (z `sudo`: `B650D4U`, producent `AsrockRack`) |
| `bus` | płyta główna, kontrolery USB |
| `memory` | BIOS (64 KiB), pamięci podręczne L1/L2/L3, pamięć systemowa, moduły `bank:N` |
| `processor` | AMD Ryzen 9 9950X (z `sudo`: 16 rdzeni, 32 wątki) |
| `bridge` | mosty PCI (Raphael/Granite Ridge, chipset 600 Series) |
| `storage` | kontrolery NVMe `/dev/nvme0`, `/dev/nvme1`, SATA `ahci` |
| `disk` | przestrzenie nazw NVMe `/dev/nvme0n1`, `/dev/nvme1n1` (oraz `ng0n1`, `hwmon0`) |
| `volume` | partycje (z `sudo`: RAID, swap, EFI) |
| `network` | `enp6s0`, `enp7s0` (Intel I210, `igb`), `enx…` (USB `cdc_ether` z BMC) |
| `display` | ASPEED Graphics Family (karta BMC) |
| `input`, `generic`, `communication` | urządzenia BMC, IOMMU, porty |

## 7. Bez roota a z `sudo`

| Dane | `lshw` bez roota | `sudo lshw` |
|---|---|---|
| produkt systemu i płyty | `Computer`, `Motherboard` | `B650D4U (To be filled by O.E.M.)` |
| pamięć | `130GiB System memory` (z `/proc/meminfo`) | `128GiB System Memory` + 4 × `32GiB DIMM … 5600 MHz` |
| BIOS, pamięci podręczne | brak | `64KiB BIOS`, L1 1280 KiB, L2 16 MiB, L3 64 MiB |
| liczba rdzeni i wątków | brak | `cores=16`, `threads=32` |
| partycje i woluminy | brak | `volume` z typami (RAID, swap, EFI) |
| model i numer seryjny NVMe | tak | tak |
| sieć: sterownik, MAC, łącze, prędkość | tak | tak |

Ostrzeżenie trafia na stderr, więc `lshw -json 2>/dev/null` daje poprawny JSON także bez roota.
Szczegóły i pola JSON: `references/lshw-klasy-i-json.md`.

## 8. Aliasy: `lspci`, `lsusb`, `dmidecode`

| Polecenie | Do czego | Najczęstsze wywołanie |
|---|---|---|
| `lspci` | urządzenia PCI, sterownik w użyciu, moduły, prędkość łącza PCIe | `lspci -nnk`, `sudo lspci -vv -s 01:00.0` |
| `lsusb` | urządzenia USB, drzewo portów i sterowników | `lsusb`, `lsusb -t` |
| `dmidecode` | SMBIOS: moduły pamięci, płyta, BIOS, procesor, numery seryjne | `sudo dmidecode -t memory`, `sudo dmidecode -s bios-version` |

- `lspci -vv` bez roota pokazuje `Capabilities: <access denied>`; prędkość łącza (`LnkSta`) tylko z `sudo`.
- `dmidecode` bez roota: „/sys/firmware/dmi/tables/smbios_entry_point: Permission denied”, kod 1.
  Część pól jest bez roota w `/sys/class/dmi/id` (`board_name`, `bios_version`, `bios_date`,
  `sys_vendor`); numery seryjne (`product_serial`) — tylko root.

Pełne opcje: `references/lspci-i-lsusb.md` i `references/dmidecode.md`.

## 9. danaco-server przez SSH

```bash
ssh -o BatchMode=yes danaco-server 'sudo lshw -short'
ssh -o BatchMode=yes danaco-server 'lspci -nnk'
ssh -o BatchMode=yes danaco-server 'sudo dmidecode -t memory'
ssh -o BatchMode=yes danaco-server 'bash -s' < "$SKILL_DIR/scripts/inwentarz.sh"
```

Wynik inwentarza danaco-server (09.10.2026, bez roota): płyta ASRockRack B650D4U, BIOS 21.06.OV12 z
06/29/2026, AMD Ryzen 9 9900X, pamięć 66 GiB (z `/proc`), 2 × Samsung MZVL2512HCJQ-00B07 (512 GB),
2 × Intel I210 (`igb`, 1000 Mb/s), `zram0` 4,3 GB. danaco-nexus ma starszy BIOS 21.06.OV07 z
12/10/2025.

## 10. Skrypt paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/inwentarz.sh` | `[--bez-numerow]` | zwięzły inwentarz: płyta i BIOS (`/sys/class/dmi/id`), procesor, pamięć z modułami (przy `sudo`), kontrolery, sieć z prędkością, grafika, dyski z `lsblk`; `--bez-numerow` dodaje `-sanitize` |

Bez roota skrypt wypisuje wiersz `uwaga: bez roota dane niepełne` i działa dalej; pełny wynik: `sudo
bash $SKILL_DIR/scripts/inwentarz.sh`.

## 11. Przepisy

Przepisy tylko czytają opis sprzętu i działają bez roota. `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja pakietu

```bash przepis
dpkg-query -W -f '${Version}\n' lshw
# oczekiwane: 02.19
```

### Przepis 2: ostrzeżenie bez roota trafia na stderr

```bash przepis
lshw -short -class network 2> bledy.txt > wynik.txt
head -1 bledy.txt
head -1 wynik.txt
# oczekiwane: WARNING: you should run this program as super-user.
# oczekiwane: H/W path
```

### Przepis 3: karty sieciowe w JSON

```bash przepis
lshw -json -quiet -class network 2>/dev/null | jq -r '.[] | select(.logicalname) | [.logicalname, .configuration.driver] | @tsv'
# oczekiwane: igb
```

### Przepis 4: dyski NVMe

```bash przepis
lshw -json -quiet -class disk 2>/dev/null | jq -r '.[] | .logicalname // empty' | grep '^/dev/nvme.n1$'
# oczekiwane: /dev/nvme0n1
# oczekiwane: /dev/nvme1n1
```

### Przepis 5: adresy magistral

```bash przepis
lshw -businfo -class storage 2>/dev/null
# oczekiwane: Bus info
# oczekiwane: pci@0000:
```

### Przepis 6: usuwanie numerów seryjnych

```bash przepis
lshw -sanitize -quiet -class storage 2>/dev/null | grep 'serial:'
# oczekiwane: serial: [REMOVED]
```

### Przepis 7: całe drzewo jako poprawny JSON

```bash przepis
lshw -json -quiet 2>/dev/null | jq -r 'type'
# oczekiwane: object
```

### Przepis 8: sterowniki PCI z `lspci`

```bash przepis
lspci -nnk | grep -A3 'Ethernet controller' | grep -m1 'Kernel driver in use'
# oczekiwane: Kernel driver in use: igb
```

### Przepis 9: `lspci -vv` bez roota

```bash przepis
lspci -vv -s 06:00.0 | grep -m1 'Capabilities'
# oczekiwane: <access denied>
```

### Przepis 10: drzewo USB

```bash przepis
lsusb -t | head -2
# oczekiwane: root_hub
```

### Przepis 11: `dmidecode` bez roota

```bash przepis
dmidecode -t memory > wynik.txt 2>&1 || echo "kod=$?"
grep -m1 'Permission denied' wynik.txt
# oczekiwane: kod=1
# oczekiwane: Permission denied
```

### Przepis 12: płyta i BIOS bez roota z sysfs

```bash przepis
echo "płyta: $(cat /sys/class/dmi/id/board_name), BIOS: $(cat /sys/class/dmi/id/bios_version)"
# oczekiwane: płyta: B650D4U
```

### Przepis 13: inwentarz skryptem paczki

```bash przepis
bash "$SKILL_DIR/scripts/inwentarz.sh" --bez-numerow
# oczekiwane: procesor: AMD Ryzen
# oczekiwane: uwaga: bez roota
```

### Przepis 14: moduły pamięci (root)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) — dane SMBIOS nie są dostępne bez niego
sudo lshw -short -class memory
sudo dmidecode -t memory | grep -E '^\s(Size|Locator|Bank Locator|Speed|Configured Memory Speed|Part Number):'
```

### Przepis 15: sprzęt danaco-server

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server
ssh -o BatchMode=yes danaco-server 'bash -s' < "$SKILL_DIR/scripts/inwentarz.sh"
```

## 12. Wzorce użycia

| Chcę | Zapis |
|---|---|
| całe drzewo w tabeli | `sudo lshw -short` |
| pamięć z modułami | `sudo lshw -short -class memory` |
| dyski i kontrolery | `lshw -short -class storage -class disk` |
| karty sieciowe z MAC i sterownikiem | `lshw -class network 2>/dev/null` |
| inwentarz do pliku JSON | `sudo lshw -json -quiet -sanitize > "$TMPDIR/sprzet.json"` |
| sterownik urządzenia PCI | `lspci -nnk -s 06:00.0` |
| prędkość łącza PCIe dysku | `sudo lspci -vv -s 01:00.0 \| grep -E 'LnkCap:\|LnkSta:'` |
| urządzenia USB | `lsusb -t` |
| wersja BIOS | `cat /sys/class/dmi/id/bios_version` albo `sudo dmidecode -s bios-version` |
| moduły RAM | `sudo dmidecode -t memory` |
| zwięzły inwentarz | `sudo bash $SKILL_DIR/scripts/inwentarz.sh` |

## 13. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| „WARNING: you should run this program as super-user.” | brak roota | `sudo lshw`; ostrzeżenie jest na stderr |
| pamięć 130 GiB zamiast 128 GiB | bez roota rozmiar z `/proc/meminfo` | `sudo lshw -class memory` |
| brak modułów pamięci | brak SMBIOS bez roota | `sudo` |
| `lshw -version` pusty | kompilacja pakietu | `dpkg-query -W lshw` |
| `(0,2 ns)` z przecinkiem | polskie locale | `LC_ALL=C lshw` |
| moduły z tą samą nazwą `DIMM 0` | dwa kanały A i B mają gniazda `DIMM 0`, `DIMM 1` | `dmidecode` pole `Bank Locator` |
| `dmidecode` kod 1 | brak roota | `sudo dmidecode` albo `/sys/class/dmi/id` |
| `<access denied>` w `lspci -vv` | przestrzeń konfiguracji PCI tylko dla roota | `sudo lspci -vv` |
| numery seryjne w raporcie dla obcych | domyślnie widoczne | `lshw -sanitize`, skrypt z `--bez-numerow` |
| `To be filled by O.E.M.` | producent nie wypełnił pól SMBIOS | to nie błąd; model z `baseboard-product-name` |
| JSON z `-class` jest tablicą, bez `-class` obiektem | różny kształt wyniku | `jq` dopasowany do kształtu, np. `.. \| objects` |

## 14. Weryfikacja wyniku

1. Inwentarz zrobiony z `sudo` albo opisany jako niepełny.
2. Pamięć: suma modułów zgodna z „System Memory” (4 × 32 GiB = 128 GiB).
3. Dyski: model z `lshw` zgodny z `lsblk -d -o NAME,MODEL`.
4. Sieć: sterownik i łącze zgodne z `ip -br link`.
5. Numery seryjne usunięte, jeśli raport wychodzi poza właściciela.
6. Data i serwer zapisane w raporcie.

## 15. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Jaki sprzęt ma serwer?” | `sudo bash $SKILL_DIR/scripts/inwentarz.sh` |
| „Ile i jakiej pamięci RAM?” | `sudo dmidecode -t memory` (rozmiar, typ, prędkość znamionowa i skonfigurowana) |
| „Jaki dysk i numer seryjny do serwisu?” | `lshw -class storage` (model, `serial`), `sudo smartctl -i /dev/nvme0` |
| „Jaki sterownik ma karta sieciowa?” | `lspci -nnk -s 06:00.0`, `lshw -class network` |
| „Jaka wersja BIOS?” | `cat /sys/class/dmi/id/bios_version /sys/class/dmi/id/bios_date` |
| „Porównaj sprzęt z danaco-server” | skrypt inwentarza na obu serwerach, zestawienie w tabeli |
| „Czy dysk pracuje z pełną prędkością PCIe?” | `sudo lspci -vv -s ADRES` — `LnkCap` i `LnkSta` |

## 16. Kolejność działań

1. Ustal, czy potrzebne są dane SMBIOS (pamięć, płyta, rdzenie) — wtedy `sudo`.
2. Szybki obraz: `sudo lshw -short` albo skrypt inwentarza.
3. Szczegóły klasy: `lshw -class …`, dla PCI `lspci -nnk`, dla RAM `dmidecode -t memory`.
4. Sprawdź zgodność z `lsblk`, `ip -br link`, `lscpu`.
5. Do raportu zewnętrznego: `-sanitize`.
6. Zapisz wynik (JSON) w katalogu projektu albo `$TMPDIR`.

## 17. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| SMBIOS / DMI | tablice opisu sprzętu udostępniane przez firmware (płyta, BIOS, pamięć) |
| ścieżka H/W | pozycja w drzewie `lshw`, np. `/0/100/1.1/0` |
| bus info | adres na magistrali: `pci@0000:01:00.0`, `usb@1:9.3` |
| BMC | kontroler zarządzania płytą; na B650D4U widoczny jako grafika ASPEED, wirtualna sieć USB i klawiatura |
| przestrzeń nazw NVMe | logiczny dysk w kontrolerze NVMe (`nvme0n1`) |
| `ng0n1` | znakowe urządzenie przestrzeni nazw NVMe (dostęp przez `io_uring`) |

## 18. Pytania i odpowiedzi

**Czy `lshw` coś zmienia w systemie?** Nie. Tylko czyta; `-disable`/`-enable` dotyczą metod
wykrywania w samym `lshw`.

**Dlaczego pamięć ma 5600 MHz w `lshw`, a 3600 MT/s w `dmidecode`?** `lshw` pokazuje prędkość
znamionową modułu, `dmidecode` także „Configured Memory Speed”. Na danaco-nexus cztery moduły DDR5
pracują z 3600 MT/s (sprawdzone `sudo dmidecode -t memory`), a dwa moduły na danaco-server z pełnymi
5600 MT/s. Przy czterech modułach DDR5 platforma obniża prędkość; to cecha konfiguracji, nie usterka.

**Ile gniazd pamięci jest wolnych?** `sudo dmidecode -t memory` wypisuje dla pustych gniazd
`Size: No Module Installed`; `sudo dmidecode -t 16` podaje `Maximum Capacity` (128 GB na B650D4U) i
`Number Of Devices` (4). Na danaco-nexus wszystkie cztery gniazda są zajęte, na danaco-server dwa.

**Co to jest interfejs `enx…` z `cdc_ether`?** Wirtualna karta sieciowa BMC po USB (American Megatrends
Virtual Ethernet); łącze `no` jest normalne.

**Jak sprawdzić, czy dysk jest podłączony przez PCIe 4.0 x4?** `sudo lspci -vv -s 01:00.0`: `LnkCap`
i `LnkSta` pokazały `Speed 16GT/s, Width x4`.

## 19. Sprzęt serwerów Danaco (stan 09.10.2026)

| Element | danaco-nexus | danaco-server |
|---|---|---|
| płyta | ASRockRack B650D4U | ASRockRack B650D4U |
| BIOS | 21.06.OV07 z 12/10/2025 | 21.06.OV12 z 06/29/2026 |
| procesor | AMD Ryzen 9 9950X (16 rdzeni, 32 wątki) | AMD Ryzen 9 9900X (12 rdzeni, 24 wątki) |
| pamięć | 4 × 32 GiB DDR5 Micron CT32G56C46U5, 3600 MT/s skonfigurowane | 2 × 32 GiB DDR5 Samsung M323R4GA3PB0, 5600 MT/s skonfigurowane, 2 gniazda wolne |
| dyski | 2 × Samsung PM9A3 MZQL2960HCJR-00A07 (960 GB, PCIe 4.0 x4) | 2 × Samsung MZVL2512HCJQ-00B07 (512 GB) |
| sieć | 2 × Intel I210 (`igb`, 1000 Mb/s) + `enx…` BMC | 2 × Intel I210 (`igb`, 1000 Mb/s) + `enx…` BMC |
| grafika | ASPEED (BMC) | ASPEED (BMC) |
| kontroler SATA | 600 Series Chipset (`ahci`), bez dysków | jak obok |

Model PM9A3 potwierdza pole `nqn` w `lshw -json -class storage`
(`nqn.1994-11.com.samsung:nvme:PM9A3:2.5-inch:…`).

Fragment `sudo lshw -short` na danaco-nexus:

```text
H/W path                Device           Class          Description
===================================================================
                                         system         B650D4U (To be filled by O.E.M.)
/0/10                                    processor      AMD Ryzen 9 9950X 16-Core Processor
/0/13                                    memory         128GiB System Memory
/0/13/0                                  memory         32GiB DIMM Synchronous Unbuffered (Unregistered) 5600 MHz (0,2 ns)
/0/100/1.1/0            /dev/nvme0       storage        SAMSUNG MZQL2960HCJR-00A07
/0/100/1.1/0/1          /dev/nvme0n1     disk           960GB NVMe disk
/0/100/1.1/0/1/5        /dev/nvme0n1p5   volume         870GiB RAID partition
/0/100/2.1/0/1/0        enp6s0           network        I210 Gigabit Network Connection
```

## 20. Lista kontrolna przed oddaniem inwentarza

1. Dane zebrane z `sudo` (brak wiersza ostrzeżenia, są moduły pamięci).
2. Suma modułów równa „System Memory”.
3. Prędkość pamięci podana jako znamionowa i skonfigurowana.
4. Każdy dysk z modelem, pojemnością i interfejsem (`lspci` `LnkSta` dla NVMe).
5. Karty sieciowe ze sterownikiem i prędkością łącza.
6. BIOS z wersją i datą.
7. Numery seryjne zgodnie z przeznaczeniem raportu (usunięte albo zachowane do serwisu).
8. Plik JSON zapisany poza `~`.

## 21. Raport z użycia

Raport zawiera: serwer, datę, czy dane zebrano z `sudo`, płytę i BIOS, procesor, pamięć (suma, moduły,
prędkość skonfigurowana), kontrolery i dyski z modelami, karty sieciowe ze sterownikiem i prędkością,
różnice wobec drugiego serwera i uwagi (numery seryjne usunięte lub nie).

## 22. Czego nie robić

- Nie wyciągaj wniosków o pamięci i płycie z `lshw` bez roota.
- Nie publikuj numerów seryjnych i UUID poza właścicielem — `-sanitize`.
- Nie zapisuj zrzutów `dmidecode --dump-bin` w katalogu domowym ani w repozytorium.
- Nie używaj `lshw -disable` jako obejścia zawieszeń bez sprawdzenia, czego zabraknie.
- Nie aktualizuj BIOS-u ani firmware na podstawie samego inwentarza — to decyzja właściciela.
- Nie parsuj tekstowego drzewa `lshw` w skryptach; do obróbki `-json` i `jq`.
- Nie porównuj pamięci z dwóch serwerów, gdy jeden wynik jest z `sudo`, a drugi bez.
- Nie uruchamiaj `lshw` w pętli monitorującej — skan trwa i nie daje stanu zmiennego w czasie.

## 23. Licencja programu

- `lshw`: GPL-2.0-or-later (`/usr/share/doc/lshw/copyright`, autor Lyonel Vincent).
- `lspci` (pciutils), `lsusb` (usbutils), `dmidecode`: GPL-2.0-or-later (`/usr/share/doc/<pakiet>/copyright`).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 24. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/lshw-klasy-i-json.md](references/lshw-klasy-i-json.md) | gdy przetwarzasz wynik JSON, wybierasz klasy albo porównujesz dane z rootem i bez |
| [references/lspci-i-lsusb.md](references/lspci-i-lsusb.md) | gdy sprawdzasz sterownik, identyfikatory i łącze PCIe albo urządzenia USB |
| [references/dmidecode.md](references/dmidecode.md) | gdy potrzebujesz modułów pamięci, płyty, BIOS-u lub numerów seryjnych z SMBIOS |
| [scripts/inwentarz.sh](scripts/inwentarz.sh) | gdy potrzebujesz zwięzłego inwentarza serwera do raportu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lshw` · danaco-id-1213 · plik `SKILL.md`
