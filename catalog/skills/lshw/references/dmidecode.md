---
skill: lshw
danaco-id: danaco-id-1213
program: lshw
plik: references/dmidecode.md
temat: "dmidecode 3.6: tablice SMBIOS (BIOS, system, płyta, procesor, pamięć), typy i klucze -s, odczyt bez roota przez /sys/class/dmi/id, zrzut tablic"
---

# `dmidecode` — dane SMBIOS

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy potrzebne są dane, które zna tylko firmware płyty: moduły pamięci z kanałami,
prędkością znamionową i skonfigurowaną, model i rewizja płyty, wersja i data BIOS-u, numery seryjne do
zgłoszenia serwisowego, gniazdo i napięcie procesora. `dmidecode` wymaga `sudo`; część pól jest dostępna
bez roota w `/sys/class/dmi/id`.

## Spis treści

1. Uprawnienia i źródło danych
2. Opcje
3. Typy i klucze
4. Pamięć RAM
5. Płyta, BIOS, procesor
6. Odczyt bez roota
7. Zrzut i dane wrażliwe

## 1. Uprawnienia i źródło danych

`dmidecode` czyta `/sys/firmware/dmi/tables/smbios_entry_point` i `DMI` (prawa tylko dla roota), a gdy
to zawiedzie — `/dev/mem`. Bez roota (sprawdzone 09.10.2026):

```text
# dmidecode 3.6
/sys/firmware/dmi/tables/smbios_entry_point: Permission denied
Scanning /dev/mem for entry point.
Can't read memory from /dev/mem
```

Kod wyjścia 1. Z `sudo`: „Getting SMBIOS data from sysfs. SMBIOS 3.7.0 present.” Konto `danaco-official` ma
`sudo` bez hasła na danaco-nexus i danaco-kvm-gra2.

## 2. Opcje

| Opcja | Działanie |
|---|---|
| `-t TYP` | tylko wpisy danego typu: słowo (`memory`, `bios`, `system`, `baseboard`, `chassis`, `processor`, `cache`, `connector`, `slot`) albo numer (`17`) |
| `-s KLUCZ` | jedna wartość tekstowa (`bios-version`, `baseboard-product-name`) |
| `-q` | bez nagłówków i wpisów nieznanych |
| `-H UCHWYT` | jeden wpis po uchwycie (`0x0001`) |
| `-u` | bez dekodowania (surowe bajty) |
| `--list-types`, `--list-strings` | listy słów kluczowych |
| `--dump-bin PLIK` | zapis tablic do pliku binarnego |
| `--from-dump PLIK` | odczyt z pliku zamiast z systemu (bez roota) |
| `--no-sysfs` | pomiń sysfs, czytaj `/dev/mem` |
| `--oem-string N` | ciąg OEM nr N |

## 3. Typy i klucze

| Słowo `-t` | Numery | Zawartość |
|---|---|---|
| `bios` | 0, 13 | producent, wersja, data, rewizja, cechy (UEFI) |
| `system` | 1, 12, 15, 23, 32 | producent, model, numer seryjny, UUID |
| `baseboard` | 2, 10, 41 | płyta: producent, model, wersja, numer seryjny |
| `chassis` | 3 | obudowa |
| `processor` | 4 | gniazdo, model, rdzenie, wątki, częstotliwości, napięcie |
| `memory` | 5, 6, 16, 17 | macierz pamięci (pojemność maksymalna, gniazda) i moduły |
| `cache` | 7 | pamięci podręczne |
| `connector`, `slot` | 8, 9 | złącza i gniazda rozszerzeń |

Klucze `-s` (`dmidecode --list-strings`): `bios-vendor`, `bios-version`, `bios-release-date`,
`bios-revision`, `firmware-revision`, `system-manufacturer`, `system-product-name`, `system-version`,
`system-serial-number`, `system-uuid`, `system-sku-number`, `system-family`, `baseboard-manufacturer`,
`baseboard-product-name`, `baseboard-version`, `baseboard-serial-number`, `baseboard-asset-tag`,
`chassis-manufacturer`, `chassis-type`, `chassis-version`, `chassis-serial-number`, `chassis-asset-tag`,
`processor-family`, `processor-manufacturer`, `processor-version`, `processor-frequency`.

## 4. Pamięć RAM

```bash
sudo dmidecode -t memory | grep -E '^\s(Size|Locator|Bank Locator|Type|Speed|Configured Memory Speed|Manufacturer|Part Number|Rank):'
sudo dmidecode -t 16 | grep -E 'Maximum Capacity|Number Of Devices|Error Correction Type'
```

Wynik danaco-nexus (09.10.2026):

| Pole | Wartość |
|---|---|
| macierz (typ 16) | `Maximum Capacity: 128 GB`, `Number Of Devices: 4`, `Error Correction Type: None` |
| moduły (typ 17) | 4 × `Size: 32 GB`, `Type: DDR5`, `Rank: 2`, `Form Factor: DIMM` |
| gniazda | `DIMM 0` i `DIMM 1` w `P0 CHANNEL A` oraz `P0 CHANNEL B` |
| producent i model | `Micron Technology`, `CT32G56C46U5.C16D` |
| prędkość | `Speed: 5600 MT/s`, `Configured Memory Speed: 3600 MT/s` |
| napięcie | `Configured Voltage: 1.1 V` |

danaco-kvm-gra2: 4 × 16 GB Micron `CT16G56C46U5.C8B2`, `Speed: 5600 MT/s`, `Configured Memory Speed: 3600 MT/s`; wszystkie cztery gniazda zajęte.

Wnioski: pamięć bez ECC (`Error Correction Type: None`), maksymalna liczba gniazd zajęta na
danaco-nexus i danaco-kvm-gra2, cztery moduły pracują wolniej niż znamionowo.

## 5. Płyta, BIOS, procesor

```bash
sudo dmidecode -q -t baseboard     # ASRockRack B650D4U, Version 4.01, numer seryjny
sudo dmidecode -t bios | grep -E 'Vendor|Version|Release Date|BIOS Revision'
sudo dmidecode -q -t processor | grep -E 'Socket Designation|Version|Core Count|Thread Count|Max Speed|Current Speed|Voltage|Upgrade'
sudo dmidecode -s bios-version
```

danaco-nexus: BIOS `American Megatrends International, LLC.`, `21.06.OV07`, `12/10/2025`, `BIOS
Revision: 5.35`, UEFI. Procesor: `CPU1`, `Socket AM5`, `Max Speed: 5750 MHz`, `Core Count: 16`,
`Thread Count: 32`. Pola systemu (`system-version`, `system-serial-number`) mają wartość
`To be filled by O.E.M.` — producent ich nie wypełnił; numer seryjny płyty jest w typie 2.

## 6. Odczyt bez roota

| Plik `/sys/class/dmi/id/` | Odpowiednik | Bez roota |
|---|---|---|
| `sys_vendor` | `system-manufacturer` | tak (`AsrockRack`) |
| `product_name` | `system-product-name` | tak |
| `board_vendor`, `board_name`, `board_version` | `baseboard-*` | tak (`ASRockRack`, `B650D4U`) |
| `bios_vendor`, `bios_version`, `bios_date`, `bios_release` | `bios-*` | tak |
| `chassis_type`, `chassis_vendor` | `chassis-*` | tak |
| `product_serial`, `board_serial`, `chassis_serial`, `product_uuid` | numery i UUID | nie (`Permission denied`) |

Do raportu wersji BIOS-u obu serwerów root nie jest potrzebny:

```bash
for h in localhost danaco-kvm-gra2; do
  ssh -o BatchMode=yes "$h" 'echo "$(hostname): $(cat /sys/class/dmi/id/bios_version) $(cat /sys/class/dmi/id/bios_date)"'
done
```

## 7. Zrzut i dane wrażliwe

- `sudo dmidecode --dump-bin "$TMPDIR/smbios.bin"` zapisuje tablice; `dmidecode --from-dump plik`
  czyta je potem bez roota (np. do porównań).
- Zrzut i pełny wynik zawierają numery seryjne płyty, dysków i UUID systemu. Nie zapisuj ich w
  repozytorium ani nie przekazuj poza właściciela; w raporcie zewnętrznym pomijaj pola `Serial Number`
  i `UUID` albo użyj `lshw -sanitize`.
- `dmidecode` tylko czyta; nie zmienia ustawień firmware.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lshw` · danaco-id-1213 · plik `references/dmidecode.md`
