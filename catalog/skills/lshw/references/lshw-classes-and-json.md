---
skill: lshw
danaco-id: danaco-id-1213
program: lshw
plik: references/lshw-classes-and-json.md
temat: "lshw: kształt wyniku JSON, pola węzłów, klasy sprzętu, zapytania jq, różnice danych z rootem i bez, wykrywanie i wydajność"
---

# `lshw`: klasy, JSON i różnice uprawnień

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy wynik `lshw` ma trafić do skryptu, raportu lub porównania: jak wygląda JSON
całego drzewa i JSON z filtrem klasy, które pola mają węzły, jak je wyciągać `jq`, co dokładnie znika
bez roota i jak ograniczyć wykrywanie.

## Spis treści

1. Kształt wyniku JSON
2. Pola węzła
3. Zapytania `jq`
4. Dane z rootem i bez
5. Metody wykrywania i czas działania

## 1. Kształt wyniku JSON

| Wywołanie | Wynik |
|---|---|
| `lshw -json` | jeden obiekt: korzeń `system` z polem `children` (drzewo) |
| `lshw -json -class network` | tablica obiektów danej klasy (bez dzieci z innych klas) |
| `lshw -json -class storage -class disk` | tablica obiektów obu klas |

Zapytanie działające w obu przypadkach przechodzi wszystkie obiekty: `.. | objects | select(.class? == "network")`.
Ostrzeżenie o braku roota idzie na stderr, więc `lshw -json 2>/dev/null | jq .` jest poprawnym JSON także
bez `sudo` (sprawdzone: `jq -r type` → `object`). `-quiet` wyłącza wskaźnik postępu.

## 2. Pola węzła

| Pole | Przykład z danaco-nexus |
|---|---|
| `id` | `cpu`, `memory`, `bank:0`, `namespace:2`, `network` |
| `class` | `processor`, `memory`, `storage`, `disk`, `network`, `display`, `bridge`, `volume` |
| `description` | `NVMe disk`, `Ethernet interface`, `System Memory` |
| `product`, `vendor` | `SAMSUNG MZQL2960HCJR-00A07`, `Micron Technology` |
| `physid`, `businfo` | `pci@0000:06:00.0`, `nvme@0:1`, `usb@1:9.3` |
| `logicalname` | `/dev/nvme0n1`, `enp6s0` (tekst albo tablica) |
| `serial` | numer seryjny dysku, adres MAC karty sieciowej |
| `size`, `capacity`, `units` | bajty, bity/s albo Hz (`size` sieci = prędkość łącza w b/s) |
| `width`, `clock` | szerokość magistrali, zegar |
| `configuration` | `driver`, `driverversion`, `link`, `speed`, `duplex`, `firmware`, `cores`, `threads`, `nqn` |
| `capabilities` | obiekt flag (np. `pciexpress`, `msix`, `1000bt-fd`) |
| `children` | węzły podrzędne (tylko w pełnym drzewie) |

`logicalname` bywa tablicą (kilka nazw jednego urządzenia) — w `jq` użyj `(.logicalname | tostring)` albo
`(.logicalname | if type == "array" then join(",") else . end)`.

## 3. Zapytania `jq`

```bash
# karty sieciowe: nazwa, sterownik, łącze, prędkość w Mb/s, MAC
lshw -json -quiet -class network 2>/dev/null | jq -r '.[] | [.logicalname, .configuration.driver, .configuration.link, ((.size // 0) / 1e6), .serial] | @tsv'
# moduły pamięci (sudo): gniazdo, rozmiar w GiB, producent, model
sudo lshw -json -quiet -class memory | jq -r '.[] | select(.id | startswith("bank")) | select(.size) | [.slot, (.size / 1073741824), .vendor, .product] | @tsv'
# kontrolery NVMe z numerem seryjnym i NQN
lshw -json -quiet -class storage 2>/dev/null | jq -r '.[] | select(.configuration.driver == "nvme") | [.logicalname, .product, .serial, .configuration.nqn] | @tsv'
# wszystkie sterowniki użyte w systemie (z pełnego drzewa)
sudo lshw -json -quiet | jq -r '[.. | objects | .configuration?.driver // empty] | unique[]'
```

Wynik pierwszego zapytania na danaco-nexus: `enp6s0 igb yes 1000 9c:6b:00:d7:7c:bc`,
`enp7s0 igb yes 1000 …`, `enx923778c3e698 cdc_ether no 0 …`.

## 4. Dane z rootem i bez

Porównanie na danaco-nexus 09.10.2026:

| Element | Bez roota | Z `sudo` |
|---|---|---|
| ostrzeżenie na stderr | „WARNING: you should run this program as super-user.” (dla pojedynczych klas także „output may be incomplete or inaccurate”) | brak |
| `system` | `Computer` | `B650D4U (To be filled by O.E.M.)`, producent `AsrockRack` |
| `bus` (płyta) | `Motherboard` | `B650D4U` |
| pamięć | jeden węzeł `130GiB System memory` | `128GiB System Memory`, cztery `bank:N` po 32 GiB, `64KiB BIOS`, pamięci podręczne |
| procesor | model, częstotliwość, flagi | dodatkowo `cores`, `threads`, gniazdo |
| dyski | model, numer seryjny, przestrzenie nazw | dodatkowo rozmiar (`960GB NVMe disk`) i partycje (`volume`) |
| sieć | pełne dane | bez zmian |
| liczba wierszy `-short` | 66 | 94 |

Wniosek: do inwentarza pamięci, płyty i partycji `sudo` jest konieczne; do kart sieciowych, modeli
dysków i urządzeń PCI wystarczy konto bez roota.

## 5. Metody wykrywania i czas działania

`lshw` łączy testy: `dmi`, `device-tree`, `spd`, `memory`, `cpuinfo`, `cpuid`, `pci`, `isapnp`,
`pcmcia`, `ide`, `usb`, `scsi`, `network`, `nvme` i inne. Wybrane można wyłączyć `-disable TEST`, np.
`-disable usb` albo `-disable scsi`, gdy dany test zawiesza się na uszkodzonym urządzeniu. Wyłączenie
testu usuwa odpowiadające mu urządzenia z wyniku — zapisz to w raporcie.

Czas: `lshw -json -quiet` bez roota trwał na danaco-nexus 0,15 s. Z `sudo` skan jest dłuższy (odczyt
SMBIOS, SPD), ale mieści się w kilku sekundach. `lshw` nie nadaje się do monitoringu w pętli — sprzęt
zmienia się rzadko; zapisuj inwentarz raz i porównuj pliki JSON (`diff <(jq -S . a.json) <(jq -S . b.json)`
po usunięciu pól zmiennych opcją `-notime`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lshw` · danaco-id-1213 · plik `references/lshw-classes-and-json.md`
