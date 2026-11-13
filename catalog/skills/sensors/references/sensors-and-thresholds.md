---
skill: sensors
danaco-id: danaco-id-1214
program: sensors
plik: references/sensors-and-thresholds.md
temat: "Czujniki k10temp i nvme na serwerach Danaco, progi high i crit, ocena temperatur i powiązanie z obciążeniem oraz SMART"
---

# Czujniki i progi temperatur

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy trzeba ocenić, czy temperatury z `sensors` są bezpieczne: jakie progi ma
procesor i dyski NVMe na danaco-nexus i danaco-kvm-gra2, skąd się biorą, które wartości są zastępcze
i jak połączyć odczyt z obciążeniem i historią SMART.

## Spis treści

1. Sprzęt i układy
2. Procesor: `k10temp`
3. Dyski NVMe: sterownik `nvme`
4. Wartości zastępcze
5. Progi do oceny
6. Uzupełnienie: SMART i obciążenie

## 1. Sprzęt i układy

| Serwer | Procesor | Dyski | Układy w `hwmon` |
|---|---|---|---|
| danaco-nexus | AMD Ryzen 9 9950X (16 rdzeni, 32 wątki, 2 CCD) | 2 × Samsung MZQL2960HCJR-00A07 (960 GB, PCIe 4.0 x4) | `k10temp`, `nvme`, `nvme` |
| danaco-kvm-gra2 | AMD Ryzen 9 9900X (12 rdzeni, 24 wątki, 2 CCD) | 2 × Samsung MZVL2512HCJQ-00B07 (512 GB) | `k10temp`, `nvme`, `nvme` |

Obie maszyny mają płytę ASRock Rack B650D4U (z `dmidecode`). Płyta nie udostępnia jądru czujników
napięć ani wentylatorów — są w BMC.

## 2. Procesor: `k10temp`

| Czujnik | Plik sysfs | Znaczenie |
|---|---|---|
| `Tctl` | `temp1_input` | temperatura sterująca; na niej opiera się ograniczanie taktowania i sterowanie wentylatorami |
| `Tccd1` | `temp3_input` | chiplet rdzeni 0–7 (dla 9950X) |
| `Tccd2` | `temp4_input` | chiplet rdzeni 8–15 |

`k10temp` nie udostępnia `temp*_max` ani `temp*_crit` — `sensors` nie pokazuje progów. Granica
wynika ze specyfikacji AMD: maksymalna temperatura 95 °C dla Ryzen 9 9950X i 9900X. Procesor sam
utrzymuje się poniżej tej granicy, obniżając taktowanie; temperatura stale przy 95 °C oznacza, że
serwer liczy wolniej, niż mógłby.

Odczyty na danaco-nexus 09.10.2026: `Tctl` 51,5–70,8 °C, `Tccd1` 46–68 °C, `Tccd2` 40–60 °C przy
zajętości CPU od 1% do kilkudziesięciu procent. Na danaco-kvm-gra2 w tym samym dniu `Tctl` 38–53 °C.

## 3. Dyski NVMe: sterownik `nvme`

| Czujnik | Plik sysfs | Progi |
|---|---|---|
| `Composite` | `temp1_input`, `temp1_max`, `temp1_crit`, `temp1_min`, `temp1_alarm` | `max` = WCTEMP (ostrzeżenie), `crit` = CCTEMP (krytyczna) |
| `Sensor 1` | `temp2_input`, `temp2_max`, `temp2_min` | brak prawdziwych |
| `Sensor 2` | `temp3_input`, `temp3_max`, `temp3_min` | brak prawdziwych |

Progi `Composite` pochodzą z dysku (pola WCTEMP i CCTEMP w danych identyfikacyjnych NVMe):

| Dysk | `high` (`temp1_max`) | `crit` (`temp1_crit`) |
|---|---|---|
| MZQL2960HCJR (danaco-nexus) | 79,85 °C | 82,85 °C |
| MZVL2512HCJQ (danaco-kvm-gra2) | 80,85 °C | 84,85 °C |

Powyżej `high` dysk zaczyna ograniczać wydajność (throttling), powyżej `crit` może przerwać pracę.
`temp1_alarm` = 1 oznacza aktywny alarm temperatury. Typowe wartości 09.10.2026: `Composite` 40–41 °C
(danaco-nexus) i 30–32 °C (danaco-kvm-gra2).

## 4. Wartości zastępcze

| Wartość | Gdzie | Znaczenie |
|---|---|---|
| `low = -273.1°C` | wszystkie czujniki NVMe | brak dolnego progu (zero bezwzględne jako wartość zastępcza) |
| `high = +65261.8°C` | `Sensor 1`, `Sensor 2` | brak górnego progu (maksymalna wartość pola minus przesunięcie) |
| brak `high`/`crit` | `k10temp` | sterownik ich nie udostępnia |

Skrypt `scripts/temperatury.sh` pomija progi powyżej 200 °C i dla czujników bez progów stosuje próg
podany w argumencie (domyślnie 90 °C), co dla `Sensor 2` NVMe jest zachowawcze.

## 5. Progi do oceny

| Czujnik | Spokojnie | Do obserwacji | Problem |
|---|---|---|---|
| `Tctl` w spoczynku | < 70 °C | 70–85 °C | > 85 °C bez obciążenia |
| `Tctl` pod pełnym obciążeniem | < 90 °C | 90–94 °C | stale 95 °C (ograniczanie taktowania) |
| `Tccd1`/`Tccd2` | jak `Tctl` | różnica między CCD > 20 °C | jeden CCD stale przy granicy |
| NVMe `Composite` | < 60 °C | 60 °C do `high` | ≥ `high` (79,85 / 80,85 °C) |
| NVMe `Sensor 2` | < 75 °C | 75–90 °C | > 90 °C |

Wartości „spokojnie” i „do obserwacji” to praktyka diagnostyczna, nie dane producenta; granice „problem”
wynikają z progów dysku i specyfikacji procesora.

## 6. Uzupełnienie: SMART i obciążenie

- `sensors` mówi, jaka temperatura jest teraz. Czy dysk przekraczał progi w przeszłości, mówi SMART:
  `sudo smartctl -A /dev/nvme0` (pola „Warning Comp. Temperature Time”, „Critical Comp. Temperature
  Time”) albo `sudo nvme smart-log /dev/nvme0` („Warning Temperature Time”, „Critical Composite Temperature Time”).
  Stan 09.10.2026 na danaco-nexus: oba liczniki 0 dla `nvme0`.
- Obciążenie z tego samego czasu: `sar -u` (historia co 10 minut), `mpstat -P ALL 1 5` (teraz).
- Historii temperatur sysstat na serwerach Danaco nie zbiera (`sar -m TEMP` daje „Requested activities
  not available”); do obserwacji w czasie służy seria odczytów zapisana do pliku w `$TMPDIR`.
- Wzrost temperatury dysku przy dużym zapisie jest normalny; wzrost w spoczynku z dnia na dzień wskazuje
  na przepływ powietrza w obudowie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sensors` · danaco-id-1214 · plik `references/sensors-and-thresholds.md`
