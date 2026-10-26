---
skill: nvme
danaco-id: danaco-id-1205
program: nvme
plik: references/interpretacja-logow.md
temat: "Interpretacja logów NVMe: smart-log (bity critical_warning, progi, kelwiny), error-log, fw-log, self-test-log i id-ctrl"
---

# Interpretacja logów NVMe

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz wynik `sudo nvme smart-log`, `error-log`, `fw-log`, `self-test-log`
albo `id-ctrl` i musisz ocenić, czy dysk jest zdrowy, a także gdy chcesz zrozumieć progi przyjęte w
skrypcie `scripts/ocen-nvme.py`. Wartości przykładowe pochodzą z danaco-nexus (09.10.2026).

## 1. `smart-log`: pola i ocena

| Pole JSON | Wartość na `nvme0` | Ocena w `ocen-nvme.py` |
|---|---|---|
| `critical_warning` | 0 | dowolny bit: ALARM |
| `temperature` | 313 (K) | ≥ próg: ALARM; ≥ próg − 10 °C: UWAGA |
| `avail_spare` | 100 | ≤ `spare_thresh`: ALARM; < 50: UWAGA |
| `spare_thresh` | 10 | próg producenta |
| `percent_used` | 0 | ≥ 100: ALARM; ≥ 80: UWAGA |
| `endurance_grp_critical_warning_summary` | 0 | informacja (grupy wytrzymałości) |
| `data_units_read` | 43284673 | jednostka 512 000 B |
| `data_units_written` | 27338936 | jednostka 512 000 B (≈ 14,0 TB) |
| `host_read_commands`, `host_write_commands` | 488766638, 363637835 | informacja |
| `controller_busy_time` | 478 | minuty |
| `power_cycles` | 65 | informacja |
| `power_on_hours` | 1271 | do porównań między przeglądami |
| `unsafe_shutdowns` | 59 | informacja (twarde restarty) |
| `media_errors` | 0 | > 0: ALARM |
| `num_err_log_entries` | 0 | > 0: UWAGA |
| `warning_temp_time`, `critical_comp_time` | 0, 0 | > 0: UWAGA |
| `temperature_sensor_1`, `temperature_sensor_2` | 313, 323 (K) | czujniki dodatkowe |
| `thm_temp1_trans_count`, `thm_temp1_total_time` | 0, 0 | dławienie termiczne: liczba i czas |

Próg temperatury podajesz skryptowi opcją `--prog-temp` w °C (`wctemp` − 273). Domyślnie 70 °C.
Na danaco-nexus `wctemp` = 353 K, więc `--prog-temp 80`.

## 2. Bity `critical_warning`

Wynik `sudo nvme smart-log /dev/nvme0 -H` rozpisuje bity:

| Bit | Nazwa w `-H` | Znaczenie | Działanie |
|---|---|---|---|
| 0 | `Available Spare[0]` | zapas bloków poniżej progu | plan pilnej wymiany |
| 1 | `Temp. Threshold[1]` | temperatura poza progiem | chłodzenie, obciążenie |
| 2 | `NVM subsystem Reliability[2]` | obniżona niezawodność | kopia danych i wymiana |
| 3 | `Read-only[3]` | nośnik tylko do odczytu | wymiana, system plików przestanie zapisywać |
| 4 | `Volatile mem. backup failed[4]` | awaria podtrzymania pamięci ulotnej | ryzyko utraty danych przy zaniku zasilania |
| 5 | `Persistent Mem. RO[5]` | pamięć trwała tylko do odczytu | wymiana |

## 3. Temperatura

| Źródło | Jednostka | Przykład |
|---|---|---|
| `smart-log` tekstowo | °C, K, °F | `40 °C (313 K, 104 °F)` |
| `smart-log -o json` | K | `313` |
| `id-ctrl` `wctemp`, `cctemp` | K | `353`, `356` (80 °C, 83 °C) |
| sysfs `hwmon*/temp1_input` | tysięczne °C | `39850` |
| `sensors` | °C | `Composite: +39.9°C (high = +79.8°C, crit = +82.8°C)` |

`Thermal Management T1/T2` oznaczają dławienie wydajności przy przegrzaniu. Niezerowe liczniki
`thm_temp*_trans_count` przy dobrej temperaturze w chwili odczytu mówią o przegrzewaniu w przeszłości.

## 4. `error-log`

`sudo nvme error-log /dev/nvme0 -e N` wypisuje N wpisów. Puste wpisy wyglądają tak:
`error_count: 0`, `status_field: 0 (Successful Completion ...)`. Prawdziwy wpis ma niezerowy
`error_count`, `status_field` z opisem błędu, numer kolejki `sqid`, identyfikator komendy `cmdid` i
czasem `lba`. Liczbę wpisów od początku życia dysku podaje `num_err_log_entries` w `smart-log`.
Wpisy z polecenia nieobsługiwanego przez dysk (np. przez narzędzie monitorujące) bywają nieszkodliwe —
oceniaj przyrost i zestaw z dziennikiem jądra.

## 5. `fw-log`

| Pole | Przykład `nvme0` | Znaczenie |
|---|---|---|
| `afi` | `0x2` | aktywny slot firmware (2) |
| `frs1` | `GDC5A02Q` | firmware w slocie 1 (tylko do odczytu według `id-ctrl`) |
| `frs2` | `GDC5A02Q` | firmware w slocie 2 |

`id-ctrl` `frmw: 0x17` oznacza 3 sloty, slot 1 tylko do odczytu, aktywacja bez resetu. W JSON
`fw-log` zwraca klucze `Active Firmware Slot (afi)` i `Firmware Rev Slot N`.

## 6. `self-test-log`

| Pole JSON | Znaczenie |
|---|---|
| `Current Device Self-Test Operation` | 0 — żaden test nie trwa |
| `List of Valid Reports[].Self test code` | 1 — krótki, 2 — długi |
| `List of Valid Reports[].Self test result` | 0 — zakończony bez błędu |
| `List of Valid Reports[].Power on hours` | godzina pracy dysku przy teście |

Na `nvme0` ostatni test wykonano przy 987 godzinach pracy; wynik 0 (bez błędu).

## 7. `id-ctrl`: pola przydatne w diagnozie

| Pole | Przykład | Znaczenie |
|---|---|---|
| `mn`, `fr` | `SAMSUNG MZQL2960HCJR-00A07`, `GDC5A02Q` | model, firmware |
| `ver` | `0x10400` | wersja specyfikacji NVMe 1.4 |
| `wctemp`, `cctemp` | 353, 356 | progi temperatury w K |
| `tnvmcap` | 960197124096 | pojemność w bajtach |
| `oacs` | `0x5f` | obsługiwane komendy administracyjne (format, firmware, self-test) |
| `nn` | 32 | maksymalna liczba przestrzeni nazw |
| `mdts` | 9 | maksymalny rozmiar transferu |

## 8. Przykłady werdyktów

| Układ | Werdykt | Postępowanie |
|---|---|---|
| wszystko zero, spare 100, temp 40 °C | OK | stan danaco-nexus |
| `percent_used` 85 | UWAGA | plan wymiany |
| `media_errors` > 0 | ALARM | kopia danych, wymiana |
| bit 1 i `critical_comp_time` > 0 | ALARM | chłodzenie, obciążenie, przegląd serwerowni |
| JSON z kluczem `error` | BŁĄD DANYCH | uruchom ponownie przez `sudo` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `nvme` · danaco-id-1205 · plik `references/interpretacja-logow.md`
