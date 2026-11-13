---
skill: smartctl
danaco-id: danaco-id-1204
program: smartctl
plik: references/nvme-and-ata-interpretation.md
temat: "Jak ocenić wynik smartctl: pola NVMe SMART/Health, bity Critical Warning, progi, atrybuty ATA, przykłady werdyktów"
---

# Interpretacja wyniku smartctl: NVMe i ATA

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy masz już wynik `sudo smartctl -a` albo `sudo smartctl -j -a` i musisz
ocenić, czy dysk jest zdrowy, zużywa się, czy wymaga wymiany. Plik opisuje znaczenie pól, progi
przyjęte w skrypcie `scripts/ocen-smart.py` i typowe układy wartości z werdyktem.

## 1. Zasada ogólna

Werdykt `PASSED` mówi tylko, że dysk nie przekroczył progów krytycznych producenta. Dysk zbliżający
się do końca trwałości, z rosnącą liczbą błędów nośnika, nadal może mieć `PASSED`. Ocena opiera się
więc na polach liczbowych i ich zmianie w czasie. Pojedynczy odczyt porównuj z poprzednim przeglądem
(godziny pracy, zapisane dane, liczniki błędów).

## 2. Pola NVMe SMART/Health (Log 0x02)

| Pole w `-a` | Klucz JSON | Jednostka | Co oznacza |
|---|---|---|---|
| `Critical Warning` | `critical_warning` | maska bitów | stan alarmowy zgłaszany przez kontroler |
| `Temperature` | `temperature` | °C (w `smartctl`) | temperatura złożona kontrolera |
| `Available Spare` | `available_spare` | % | zapas bloków zastępczych |
| `Available Spare Threshold` | `available_spare_threshold` | % | próg, poniżej którego ustawia się bit 0 |
| `Percentage Used` | `percentage_used` | % | szacowane zużycie trwałości, może przekroczyć 100 |
| `Data Units Read/Written` | `data_units_read`, `data_units_written` | 512 000 B | odczytane i zapisane dane |
| `Host Read/Write Commands` | `host_reads`, `host_writes` | liczba | polecenia od systemu |
| `Controller Busy Time` | `controller_busy_time` | minuty | czas zajętości kontrolera |
| `Power Cycles` | `power_cycles` | liczba | włączenia zasilania |
| `Power On Hours` | `power_on_hours` | godziny | czas pracy |
| `Unsafe Shutdowns` | `unsafe_shutdowns` | liczba | wyłączenia bez poprawnego zamknięcia |
| `Media and Data Integrity Errors` | `media_errors` | liczba | nienaprawione błędy danych |
| `Error Information Log Entries` | `num_err_log_entries` | liczba | wpisy w dzienniku błędów kontrolera |
| `Warning Comp. Temperature Time` | `warning_temp_time` | minuty | czas powyżej progu ostrzegawczego |
| `Critical Comp. Temperature Time` | `critical_comp_time` | minuty | czas powyżej progu krytycznego |

Uwaga na `nvme smart-log`: ten sam log w programie `nvme` podaje temperaturę w kelwinach (313 K to
40 °C). `smartctl` przelicza ją na stopnie Celsjusza.

## 3. Bity `Critical Warning`

| Bit | Wartość | Znaczenie | Działanie |
|---|---|---|---|
| 0 | 0x01 | zapas bloków poniżej progu | plan pilnej wymiany |
| 1 | 0x02 | temperatura poza progiem | sprawdź chłodzenie i obciążenie |
| 2 | 0x04 | obniżona niezawodność podsystemu NVM | pilna wymiana, kopia danych |
| 3 | 0x08 | nośnik tylko do odczytu | dysk przestał przyjmować zapisy, wymiana |
| 4 | 0x10 | awaria podtrzymania pamięci ulotnej | ryzyko utraty danych przy zaniku zasilania |
| 5 | 0x20 | pamięć trwała tylko do odczytu | wymiana |

Każdy ustawiony bit skrypt paczki traktuje jako ALARM.

## 4. Progi przyjęte w `ocen-smart.py`

| Warunek | Werdykt |
|---|---|
| `smart_status.passed` = `false` | ALARM |
| dowolny bit `critical_warning` | ALARM |
| `percentage_used` ≥ 100 | ALARM |
| `percentage_used` od 80 do 99 | UWAGA |
| `available_spare` ≤ `available_spare_threshold` | ALARM |
| `available_spare` < 50 | UWAGA |
| `media_errors` > 0 | ALARM |
| `num_err_log_entries` > 0 | UWAGA |
| `warning_temp_time` > 0 albo `critical_comp_time` > 0 | UWAGA |
| temperatura ≥ próg ostrzegawczy | ALARM |
| temperatura ≥ próg ostrzegawczy minus 10 °C | UWAGA |
| urządzenie nie otwarte (bit 0 lub 1 kodu, brak `smart_status`) | BRAK DANYCH |

Próg ostrzegawczy temperatury skrypt bierze z `nvme_composite_temperature_threshold.warning`
(na danaco-nexus 80 °C); gdy go brak, przyjmuje 70 °C. Progi 80% i 50% to konwencja paczki dla
planowania wymiany, nie wartości producenta.

## 5. Atrybuty ATA

Dyski SATA i SAS z adapterem SAT mają tablicę atrybutów (`-A`). Najważniejsze surowe wartości:

| ID | Nazwa | Znaczenie | Ocena w skrypcie |
|---|---|---|---|
| 5 | `Reallocated_Sector_Ct` | sektory przeniesione na zapas | > 0 UWAGA, obserwuj przyrost |
| 197 | `Current_Pending_Sector` | sektory czekające na realokację | > 0 ALARM |
| 198 | `Offline_Uncorrectable` | sektory nieczytelne przy teście offline | > 0 ALARM |
| 194 | `Temperature_Celsius` | temperatura | z pola `temperature.current` |
| 9 | `Power_On_Hours` | godziny pracy | informacja |
| 199 | `UDMA_CRC_Error_Count` | błędy transmisji | zwykle kabel lub złącze, nie nośnik |

Kolumna `WHEN_FAILED` z wartością `FAILING_NOW` oznacza atrybut prefail na progu — `smartctl`
ustawia wtedy bit 4 kodu wyjścia. `In_the_past` ustawia bit 5.

## 6. Przykłady ocen

| Układ wartości | Werdykt | Interpretacja |
|---|---|---|
| `PASSED`, 0x00, spare 100%, used 0%, media 0 | OK | stan danaco-nexus 09.10.2026, oba dyski |
| `PASSED`, used 83%, reszta czysta | UWAGA | dysk zdrowy, zaplanuj wymianę w budżecie |
| `PASSED`, media 3, error log 12 | ALARM | nienaprawione błędy danych, kopia i wymiana |
| `PASSED`, spare 8% przy progu 10%, bit 0 | ALARM | wyczerpany zapas, wymiana pilna |
| `FAILED` | ALARM | werdykt producenta, wymiana natychmiast |
| ATA, `Current_Pending_Sector` 16 | ALARM | nieczytelne sektory, test długi i wymiana |
| ATA, `UDMA_CRC_Error_Count` rośnie | UWAGA | sprawdź kabel i złącze |

## 7. Porównanie między przeglądami

| Wielkość | Wzór | Przykład danaco-nexus `/dev/nvme0` |
|---|---|---|
| zapisane dane | `data_units_written × 512 000` B | 27 338 877 × 512 000 B ≈ 14,0 TB |
| zapis na dobę | różnica zapisów / różnica godzin pracy × 24 | wymaga dwóch odczytów |
| tempo zużycia | różnica `percentage_used` / czas | przy 0% nie do policzenia |

Zapisz w raporcie godziny pracy i zapisane dane — następny przegląd policzy przyrost.

## 8. Zestawienie z innymi źródłami

- `journalctl -k | grep -i nvme` — resety kontrolera, przekroczenia czasu, błędy I/O.
- `cat /proc/mdstat` — czy dysk wypadł z macierzy (`[U_]` zamiast `[UU]`).
- `sensors` — temperatura z czujnika `nvme-pci-*` niezależnie od SMART.
- `iostat -x 1` — czy opóźnienia (`await`) rosną na jednym dysku.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `smartctl` · danaco-id-1204 · plik `references/nvme-and-ata-interpretation.md`
