---
name: smartctl
description: "smartctl (smartmontools 7.5): odczyt zdrowia dysków NVMe, SATA i SAS z danych SMART - werdykt PASSED albo FAILED, zużycie Percentage Used, zapas Available Spare, błędy Media and Data Integrity Errors, Critical Warning, temperatura, dzienniki błędów i testów własnych, wynik JSON (-j) do automatycznej oceny. Wymaga roota: bez sudo otwarcie urządzenia kończy się Permission denied, działa tylko --scan. Sięgaj po ten skill przy zleceniach: sprawdź zdrowie dysków serwera, czy dysk się zużywa albo umiera, ile zostało trwałości SSD, skąd błędy wejścia-wyjścia w dzienniku jądra, temperatura dysków, raport stanu dysków do przeglądu serwera, przed wymianą dysku w macierzy RAID."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program smartctl (smartmontools): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie smartctl, odczyt urządzeń przez sudo; danaco-server: programu brak (pakiet smartmontools nie jest zainstalowany)"
metadata:
  danaco-id: danaco-id-1204
  program: smartctl
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "7.5"
---

# smartctl — zdrowie dysków z danych SMART

`smartctl` z pakietu smartmontools odczytuje z dysku dane samodiagnostyki SMART: ogólny werdykt
zdrowia, liczniki zużycia, błędy nośnika, temperaturę oraz dzienniki błędów i testów własnych. Dla
dysków NVMe czyta stronę logu SMART/Health (Log 0x02), dla dysków ATA tablicę atrybutów.

Najważniejsza wiedza: `smartctl` otwiera urządzenie blokowe albo znakowe, a to wymaga roota. Na
koncie `admin` bez `sudo` każde polecenie z urządzeniem kończy się komunikatem `Permission denied`
i kodem wyjścia 2. Bez roota działa tylko `smartctl --scan` i `smartctl --version`.

Ten plik jest rdzeniem paczki: kiedy użyć `smartctl`, jak czytać wynik, jak ocenić go automatycznie
skryptem z paczki i jakie są pułapki. Pliki tematyczne są wymienione w sekcji „Pliki paczki”.

## 1. Do czego służy `smartctl`

- Werdykt zdrowia dysku: `SMART overall-health self-assessment test result: PASSED` albo `FAILED`.
- Zużycie SSD: `Percentage Used` (NVMe) i zapas bloków `Available Spare`.
- Nienaprawione błędy danych: `Media and Data Integrity Errors` (NVMe), sektory realokowane i
  oczekujące (ATA).
- Temperatura dysku i czas spędzony powyżej progów producenta.
- Dziennik błędów urządzenia (`-l error`) i dziennik testów własnych (`-l selftest`).
- Wynik JSON (`-j`) do automatycznej oceny i raportów.
- Lista dysków w systemie (`--scan`), także bez roota.

## 2. Kiedy inny program zamiast `smartctl`

| Pytanie | Pierwszy wybór | Kiedy `smartctl` |
|---|---|---|
| ile miejsca zostało na dysku | `df -h`, `dust` | nigdy, SMART nie mówi o zajętości plików |
| jakie dyski i partycje są w systemie | `lsblk` | gdy potrzebny typ urządzenia (`--scan`) |
| szczegóły kontrolera NVMe, logi producenta | `nvme id-ctrl`, `nvme smart-log` | gdy chcesz jeden program dla NVMe i SATA |
| czy dysk jest wolny | `iostat -x 1`, `sar -d` | gdy opóźnienia rosną i podejrzewasz zużycie |
| błędy wejścia-wyjścia w jądrze | `dmesg`, `journalctl -k` | potwierdzenie, czy błąd pochodzi z nośnika |
| stan macierzy programowej | `cat /proc/mdstat` | zdrowie każdego dysku składowego macierzy |
| model i firmware bez roota | `/sys/class/nvme/nvme0/model` | gdy masz `sudo` i chcesz pełny raport |

## 3. Kto może uruchomić: stan na danaco-nexus (09.10.2026)

| Polecenie | Bez roota (konto `admin`) | Przez `sudo` |
|---|---|---|
| `smartctl --version` | działa, kod 0 | działa |
| `smartctl --scan`, `smartctl -j --scan` | działa, wypisuje `/dev/nvme0` i `/dev/nvme1` | działa |
| `smartctl -d test /dev/nvme0` | wykrywa typ, potem `Permission denied`, kod 2 | działa |
| `smartctl -H /dev/nvme0` | `Smartctl open device: /dev/nvme0 failed: Permission denied`, kod 2 | `PASSED`, kod 0 |
| `smartctl -a`, `-x`, `-A`, `-i`, `-l ...` | `Permission denied`, kod 2 | działa |
| `smartctl -t short` | `Permission denied` | uruchamia test (zmiana stanu dysku) |

Urządzenie `/dev/nvme0` ma prawa `crw------- root root`, a `/dev/nvme0n1` należy do grupy `disk`,
której konto `admin` nie ma. Nie dopisuj kont do grupy `disk` (to pełny dostęp do surowych danych
dysku) — używaj `sudo`. Szczegóły: `references/uprawnienia-i-serwery.md`.

## 4. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `smartctl`, dowiązanie `/danaco-nexus/danaco-programs/bin/smartctl` do `/usr/sbin/smartctl` |
| Pakiet | `smartmontools` 7.5-2 (pakiet systemowy Ubuntu) |
| Wersja | `smartctl 7.5 2025-04-30 r5714 [x86_64-linux-7.0.0-38-generic] (local build)` |
| Dział | devops |
| Usługa | `smartmontools.service` (demon `smartd`), aktywna i włączona |
| Konfiguracja demona | `/etc/smartd.conf`: `DEVICESCAN -d removable -n standby -m root -M exec /usr/share/smartmontools/smartd-runner` |
| Stan demona | `/var/lib/smartmontools/smartd.<model>-<numer>.nvme.state` |
| Baza dysków ATA | `/etc/smart_drivedb.h` i `/var/lib/smartmontools/drivedb/drivedb.h` |
| Powiązane | `nvme`, `lsblk`, `dmesg`, `journalctl`, `sensors` |

Wyniki (`-j`, raporty) zapisuj w katalogu projektu albo w `$TMPDIR`; katalog domowy konta jest
zamknięty do zapisu, a `/danaco-nexus/danaco-programs` służy tylko do odczytu.

## 5. Dyski na danaco-nexus (09.10.2026)

| Urządzenie | Model | Firmware | Pojemność | Godziny pracy | Percentage Used | Temperatura |
|---|---|---|---|---|---|---|
| `/dev/nvme0` | SAMSUNG MZQL2960HCJR-00A07 (PM9A3, 2,5 cala) | GDC5A02Q | 960 GB | 1 271 | 0% | 40 °C |
| `/dev/nvme1` | SAMSUNG MZQL2960HCJR-00A07 (PM9A3, 2,5 cala) | GDC5A02Q | 960 GB | 9 096 | 0% | 41 °C |

Oba dyski: `PASSED`, `Critical Warning: 0x00`, `Available Spare: 100%` (próg 10%),
`Media and Data Integrity Errors: 0`, `Error Information Log Entries: 0`. Próg ostrzegawczy
temperatury 80 °C, krytyczny 83 °C. Dyski tworzą macierze programowe (`/proc/mdstat`): `md1` to
RAID1, a `md2`, `md3` i `md5` (największa, około 1,8 TB) to RAID0 bez nadmiarowości — awaria
któregokolwiek dysku oznacza utratę danych tych macierzy, dlatego ocena SMART obu dysków jest tu
krytyczna. Numery seryjne odczytasz z `sudo smartctl -i`; nie wpisuj ich do raportów udostępnianych
poza zespół.

## 6. Szybki start

```bash
smartctl --scan
sudo smartctl -H /dev/nvme0
sudo smartctl -a /dev/nvme0
sudo smartctl -j -a /dev/nvme0 > nvme0.json && python3 $SKILL_DIR/scripts/ocen-smart.py nvme0.json
```

Pierwsze polecenie działa bez roota i podaje listę urządzeń. Drugie daje sam werdykt. Trzecie
pokazuje wszystko: identyfikację, logi SMART, błędy i testy własne. Czwarte zapisuje JSON i ocenia
go skryptem paczki (werdykt OK, UWAGA, ALARM albo BRAK DANYCH z powodami).

## 7. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `--scan` | lista urządzeń z typem (`-d nvme`, `-d sat`), bez otwierania |
| `--scan-open` | lista z próbą otwarcia każdego urządzenia (wymaga roota) |
| `-i`, `--info` | identyfikacja: model, numer seryjny, firmware, pojemność |
| `-H`, `--health` | sam werdykt zdrowia |
| `-A`, `--attributes` | atrybuty (ATA) albo log SMART/Health (NVMe) |
| `-a`, `--all` | wszystkie informacje SMART |
| `-x`, `--xall` | wszystko, także dzienniki rozszerzone i statystyki urządzenia |
| `-c`, `--capabilities` | możliwości SMART urządzenia |
| `-l error`, `-l selftest` | dziennik błędów, dziennik testów własnych |
| `-l xerror`, `-l xselftest` | rozszerzone dzienniki (ATA) |
| `-j`, `--json` | wynik JSON; `-j` z `--scan` też działa |
| `-d TYPE` | typ urządzenia: `nvme`, `sat`, `ata`, `scsi`, `megaraid,N`, `auto`, `test` |
| `-n standby` | nie wybudzaj uśpionego dysku HDD (ATA, SCSI) |
| `-q errorsonly` | wypisuj tylko błędy (ATA) |
| `-t short`, `-t long` | uruchom test własny (zmiana stanu, tylko świadomie) |
| `-X`, `--abort` | przerwij trwający test własny |

Pełne opcje i budowa JSON: `references/opcje-i-format-json.md`.

## 8. Jak czytać wynik NVMe

| Pole (`-a`) | Klucz JSON (`nvme_smart_health_information_log`) | Norma | Problem |
|---|---|---|---|
| `SMART overall-health ...` | `smart_status.passed` | `PASSED` / `true` | `FAILED` — wymiana dysku |
| `Critical Warning` | `critical_warning` | `0x00` | każdy ustawiony bit |
| `Temperature` | `temperature` (°C) | poniżej progu ostrzegawczego | od progu `Warning Comp. Temp. Threshold` |
| `Available Spare` | `available_spare` | 100% albo blisko | spadek do `Available Spare Threshold` |
| `Percentage Used` | `percentage_used` | 0–79% | od 80% planuj wymianę, 100% to koniec deklarowanej trwałości |
| `Media and Data Integrity Errors` | `media_errors` | 0 | każda wartość większa od 0 |
| `Error Information Log Entries` | `num_err_log_entries` | 0 albo stała | szybki wzrost, przejrzyj `-l error` |
| `Unsafe Shutdowns` | `unsafe_shutdowns` | dowolna | tylko informacja o odcięciu zasilania bez zamknięcia |
| `Warning Comp. Temperature Time` | `warning_temp_time` | 0 | minuty powyżej progu ostrzegawczego |
| `Critical Comp. Temperature Time` | `critical_comp_time` | 0 | minuty powyżej progu krytycznego |
| `Data Units Written` | `data_units_written` | — | jednostka = 1000 sektorów po 512 B (512 000 bajtów) |

Bity `Critical Warning`: 0 — zapas poniżej progu, 1 — temperatura, 2 — obniżona niezawodność,
3 — tryb tylko do odczytu, 4 — awaria podtrzymania pamięci ulotnej, 5 — pamięć trwała tylko do
odczytu. Interpretacja z przykładami i atrybuty ATA: `references/interpretacja-nvme-i-ata.md`.

## 9. Kod wyjścia to maska bitów

| Bit | Wartość | Znaczenie |
|---|---|---|
| 0 | 1 | błąd składni wiersza poleceń |
| 1 | 2 | nie udało się otworzyć urządzenia (uprawnienia, brak urządzenia, uśpienie) |
| 2 | 4 | polecenie SMART albo suma kontrolna nie powiodły się |
| 3 | 8 | SMART zgłasza `DISK FAILING` |
| 4 | 16 | atrybuty prefail na progu lub poniżej |
| 5 | 32 | atrybuty były w przeszłości na progu lub poniżej |
| 6 | 64 | dziennik błędów urządzenia zawiera wpisy |
| 7 | 128 | dziennik testów własnych zawiera błędy |

Kod 2 przy koncie bez roota to bit 1, nie awaria dysku. W skrypcie sprawdzaj bity:
`[ $((kod & 8)) -ne 0 ]` oznacza werdykt FAILED. Skrypt paczki rozkodowuje kod opcją `--kod N`.

## 10. Przepisy

Przepisy uruchamiane nie używają roota: sprawdzają wersję, listę urządzeń, zachowanie bez uprawnień
i skrypt oceny na danych przykładowych w budowie JSON z `smartctl -j`. Przepisy z odczytem dysków są
oznaczone jako bez uruchomienia. Zmienna `SKILL_DIR` wskazuje katalog tej paczki.

### Przepis 1: wersja programu

```bash przepis
smartctl --version | head -1
# oczekiwane: smartctl 7.5
```

### Przepis 2: lista dysków bez roota

```bash przepis
smartctl --scan
# oczekiwane: /dev/nvme0 -d nvme
# oczekiwane: NVMe device
```

### Przepis 3: liczba urządzeń z wyniku JSON

```bash przepis
smartctl -j --scan > skan.json
python3 -c 'import json; d = json.load(open("skan.json")); print("urządzenia:", len(d["devices"]), "kod:", d["smartctl"]["exit_status"])'
# oczekiwane: kod: 0
```

### Przepis 4: bez roota urządzenie się nie otwiera

Kod 2 to bit 1 maski (nie udało się otworzyć urządzenia), a nie awaria dysku.

```bash przepis
smartctl -H /dev/nvme0 || echo "kod-$?"
# oczekiwane: Permission denied
# oczekiwane: kod-2
```

### Przepis 5: ocena wyniku bez uprawnień daje BRAK DANYCH

```bash przepis
smartctl -j -H /dev/nvme0 > wynik.json || true
python3 $SKILL_DIR/scripts/ocen-smart.py wynik.json || echo "kod-$?"
# oczekiwane: werdykt: BRAK DANYCH
# oczekiwane: Permission denied - uruchom smartctl
# oczekiwane: kod-3
```

### Przepis 6: zdrowy dysk NVMe (budowa jak w `smartctl -j -a`)

```bash przepis
cat > zdrowy.json <<'JSON'
{"smartctl": {"exit_status": 0}, "device": {"name": "/dev/nvme0", "type": "nvme"},
 "model_name": "SAMSUNG MZQL2960HCJR-00A07", "smart_status": {"passed": true},
 "nvme_smart_health_information_log": {"critical_warning": 0, "temperature": 40, "available_spare": 100,
  "available_spare_threshold": 10, "percentage_used": 0, "media_errors": 0, "num_err_log_entries": 0,
  "warning_temp_time": 0, "critical_comp_time": 0, "power_on_hours": 1271, "unsafe_shutdowns": 59},
 "temperature": {"current": 40}, "nvme_composite_temperature_threshold": {"warning": 80, "critical": 83}}
JSON
python3 $SKILL_DIR/scripts/ocen-smart.py zdrowy.json
# oczekiwane: werdykt: OK
# oczekiwane: zużycie (Percentage Used): 0%
```

### Przepis 7: dysk zużyty z błędami nośnika

```bash przepis
cat > zuzyty.json <<'JSON'
{"smartctl": {"exit_status": 64}, "device": {"name": "/dev/nvme1", "type": "nvme"}, "smart_status": {"passed": true},
 "nvme_smart_health_information_log": {"critical_warning": 1, "available_spare": 8, "available_spare_threshold": 10,
  "percentage_used": 85, "media_errors": 3, "num_err_log_entries": 12, "warning_temp_time": 0, "critical_comp_time": 0},
 "temperature": {"current": 45}, "nvme_composite_temperature_threshold": {"warning": 80}}
JSON
python3 $SKILL_DIR/scripts/ocen-smart.py zuzyty.json || echo "kod-$?"
# oczekiwane: werdykt: ALARM
# oczekiwane: Critical Warning bit 0
# oczekiwane: Media and Data Integrity Errors: 3
# oczekiwane: kod-2
```

### Przepis 8: dysk ATA z sektorami oczekującymi

```bash przepis
cat > ata.json <<'JSON'
{"smartctl": {"exit_status": 0}, "device": {"name": "/dev/sda", "type": "sat"}, "smart_status": {"passed": true},
 "ata_smart_attributes": {"table": [{"id": 5, "raw": {"value": 0}}, {"id": 197, "raw": {"value": 16}},
  {"id": 198, "raw": {"value": 0}}]}, "temperature": {"current": 34}}
JSON
python3 $SKILL_DIR/scripts/ocen-smart.py ata.json || echo "kod-$?"
# oczekiwane: Current_Pending_Sector = 16
# oczekiwane: kod-2
```

### Przepis 9: rozkodowanie kodu wyjścia

```bash przepis
python3 $SKILL_DIR/scripts/ocen-smart.py --kod 2
python3 $SKILL_DIR/scripts/ocen-smart.py --kod 72
# oczekiwane: bit 1: nie udało się otworzyć urządzenia
# oczekiwane: bit 3: SMART zgłasza DISK FAILING
```

### Przepis 10: typ urządzenia wykrywany przed otwarciem

```bash przepis
smartctl -d test /dev/nvme0 || true
# oczekiwane: Device of type 'nvme' [NVMe] detected
```

### Przepis 11: werdykt i pełny raport (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo smartctl -H /dev/nvme0
sudo smartctl -a /dev/nvme1
```

### Przepis 12: ocena obu dysków serwera (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
for d in /dev/nvme0 /dev/nvme1; do sudo smartctl -j -a "$d" > "$TMPDIR/$(basename "$d").json"; done
python3 $SKILL_DIR/scripts/ocen-smart.py "$TMPDIR"/nvme0.json "$TMPDIR"/nvme1.json
```

### Przepis 13: dzienniki błędów i testów własnych (wymaga roota)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo smartctl -l error /dev/nvme0
sudo smartctl -l selftest /dev/nvme0
```

## 11. Testy własne: zmiana stanu dysku

`smartctl -t short` i `smartctl -t long` zlecają dyskowi test własny. To nie jest odczyt: dysk wykonuje
procedurę w tle (krótki test trwa zwykle kilka minut), a wynik trafia do dziennika testów. W pracy
asystenta diagnostycznego testu nie uruchamiasz z własnej inicjatywy — tylko na wyraźne polecenie
właściciela. Ilustracja:

```bash
sudo smartctl -t short /dev/nvme0
sudo smartctl -l selftest /dev/nvme0
```

Na danaco-nexus dziennik testów `/dev/nvme0` zawiera 17 krótkich testów `Completed without error`
(ostatni przy 987 godzinach pracy); `smartd` nie ma w `/etc/smartd.conf` harmonogramu testów (`-s`).
Długi test (`-t long`) obciąża dysk odczytami całej powierzchni — na serwerze produkcyjnym tylko w
oknie serwisowym. Trwający test przerywa `smartctl -X`.

## 12. Serwer danaco-server

| Rzecz | Stan (09.10.2026) |
|---|---|
| `smartctl` | brak (`command -v smartctl` nic nie zwraca) |
| Potrzebny pakiet | `smartmontools` (wraz z usługą `smartd`) |
| Dyski | 2 × SAMSUNG MZVL2512HCJQ-00B07 (512 GB, NVMe), firmware GXA7802Q |
| Odczyt bez `smartctl` | model, firmware i temperatura z `/sys/class/nvme/nvme0/` (bez roota) |

Instalacja pakietu to zmiana systemu: na danaco-nexus nowe pakiety blokuje straż pakietów, a decyzję
o instalacji na danaco-server podejmuje właściciel. Do tego czasu temperaturę odczytasz tak:

```bash
ssh -o BatchMode=yes danaco-server 'cat /sys/class/nvme/nvme0/model /sys/class/nvme/nvme0/hwmon*/temp1_input'
```

Wartość `temp1_input` jest w tysięcznych częściach stopnia Celsjusza (`29850` to 29,85 °C).

## 13. Demon `smartd`

Usługa `smartmontools.service` (demon `smartd`) monitoruje oba dyski NVMe i zapisuje stan do
`/var/lib/smartmontools/`. Przy problemie wysyła powiadomienie do `root` przez `smartd-runner`.
Komunikaty demona czytasz w dzienniku:

```bash
sudo journalctl -u smartmontools --since -7d
```

Na danaco-nexus po starcie systemu demon zgłosił: `Monitoring 0 ATA/SATA, 0 SCSI/SAS and 2 NVMe
devices`. Zmiana `/etc/smartd.conf` i restart usługi to zmiana konfiguracji systemu — tylko na
polecenie właściciela.

## 14. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `Permission denied`, kod 2 | brak roota | `sudo smartctl ...` |
| kod 2 uznany za awarię dysku | kod to maska bitów, bit 1 to błąd otwarcia | czytaj bity, nie samą wartość |
| liczby `43 284 388 [22,1 TB]` | lokalizacja `pl_PL.UTF-8` dodaje separatory | do analizy używaj `-j` albo `LC_ALL=C` |
| skrypt parsuje tekst i myli `22,1` z `22.1` | format liczb zależy od lokalizacji | `sudo env LC_ALL=C smartctl ...` albo `-j` |
| `-A` dla NVMe nie pokazuje atrybutów ATA | NVMe ma log SMART/Health, nie tablicę atrybutów | czytaj sekcję `SMART/Health Information` |
| `Unsafe Shutdowns` duże | twarde restarty serwera | informacja, nie awaria nośnika |
| pusty wynik dla dysku za kontrolerem RAID | kontroler ukrywa dyski | `-d megaraid,N` albo `-d sat` |
| `-n standby` ignorowane dla NVMe | opcja dotyczy ATA i SCSI | brak potrzeby, NVMe nie usypia jak HDD |
| `smartctl -t` rozpoczął test | to zmiana stanu dysku | tylko na polecenie właściciela |
| JSON bez `smart_status` | urządzenie nie otwarte | sprawdź `smartctl.messages` i `exit_status` |

Pełna lista komunikatów i rozwiązań: `references/uprawnienia-i-serwery.md`.

## 15. Weryfikacja wyniku

1. Werdykt pochodzi z uruchomienia przez `sudo` (kod bez bitu 1); wynik `Permission denied` nie jest
   oceną dysku.
2. Sprawdzono każdy dysk z `smartctl --scan`, nie tylko pierwszy.
3. Ocena opiera się na polach liczbowych (`percentage_used`, `available_spare`, `media_errors`,
   `critical_warning`, temperatura), nie tylko na `PASSED`.
4. Wynik zestawiono z dziennikiem jądra (`journalctl -k`, błędy `nvme` lub `I/O error`) i stanem
   macierzy (`/proc/mdstat`).
5. Raport podaje datę odczytu i godziny pracy dysku, żeby kolejny przegląd mógł porównać przyrost.

## 16. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Sprawdź zdrowie dysków serwera” | `smartctl --scan`, potem `sudo smartctl -j -a` dla każdego i `ocen-smart.py` |
| „Czy dysk się zużywa?” | `percentage_used`, `available_spare`, przyrost `data_units_written` między przeglądami |
| „W dzienniku są błędy I/O” | `journalctl -k`, potem `sudo smartctl -a` i `-l error` dla wskazanego dysku |
| „Dyski się grzeją” | temperatura, `warning_temp_time`, porównanie z `sensors` |
| „Raport do przeglądu serwera” | tabela z sekcji 5 z aktualnymi wartościami i werdyktem skryptu |
| „Czy wymienić dysk w macierzy?” | `media_errors`, `critical_warning`, `/proc/mdstat`; decyzja właściciela |
| „Sprawdź dyski na danaco-server” | brak `smartctl`; sysfs przez `ssh`, rekomendacja pakietu `smartmontools` |

## 17. Raport z diagnozy

Raport dla właściciela zawiera: listę dysków (model, firmware, pojemność), datę odczytu, werdykt
SMART, `Percentage Used`, `Available Spare`, `Media and Data Integrity Errors`, `Critical Warning`,
temperaturę, godziny pracy, wynik skryptu `ocen-smart.py`, zestawienie z dziennikiem jądra i macierzą
oraz rekomendację (bez zmian, obserwacja, plan wymiany, pilna wymiana).

## 18. Pytania i odpowiedzi

**Czy `smartctl` działa bez `sudo`?** Tylko `--version` i `--scan`. Każde otwarcie urządzenia kończy
się `Permission denied` i kodem 2.

**Czy `PASSED` wystarczy?** Nie. Werdykt zmienia się na `FAILED` dopiero przy przekroczeniu progów
krytycznych. Wcześniejsze sygnały to rosnące `Percentage Used`, spadek `Available Spare` i błędy
nośnika.

**Co oznacza `Percentage Used: 0%` po 13,9 TB zapisów?** Pole jest liczbą całkowitą: 0% to zużycie
poniżej 1% trwałości deklarowanej przez producenta. Dla dysku serwerowego to normalny stan.

**Czy `Unsafe Shutdowns: 59` to problem?** Nie dla nośnika. To liczba wyłączeń bez poprawnego
zamknięcia (twarde restarty). Warto ją zestawić z historią restartów serwera.

**Dlaczego liczby w wyniku mają spacje?** Lokalizacja `pl_PL.UTF-8`. JSON (`-j`) zawsze ma surowe liczby.

**Czy mogę uruchomić test własny?** Tylko na wyraźne polecenie właściciela (sekcja 11).

**Czy `smartctl` widzi dyski za kontrolerem sprzętowym?** Tak, z odpowiednim `-d` (`megaraid,N`,
`cciss,N`, `areca,N`). Na danaco-nexus i danaco-server kontrolera sprzętowego nie ma, dyski są NVMe.

**Gdzie jest monitoring ciągły?** Demon `smartd` (sekcja 13); `smartctl` to odczyt na żądanie.

## 19. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| SMART | samodiagnostyka dysku: liczniki, progi i werdykt zdrowia zapisywane przez firmware |
| NVMe SMART/Health Log | strona logu 0x02 dysku NVMe z polami zużycia, zapasu, błędów i temperatury |
| Percentage Used | szacunek producenta, jaką część deklarowanej trwałości zużyto (może przekroczyć 100%) |
| Available Spare | procent zapasowych bloków jeszcze dostępnych do zastąpienia uszkodzonych |
| Media and Data Integrity Errors | błędy danych, których kontroler nie naprawił (ECC, CRC, LBA tag) |
| test własny | procedura diagnostyczna wykonywana przez sam dysk (`-t short`, `-t long`) |
| `smartd` | demon smartmontools monitorujący dyski w tle |
| maska bitów | kod wyjścia, w którym każdy bit oznacza inną kategorię problemu |

## 20. Licencja programu

- `smartctl` (smartmontools 7.5): GNU General Public License w wersji 2 lub późniejszej
  (`GPL-2+` dla `Files: *` w `/usr/share/doc/smartmontools/copyright`; pojedyncze pliki źródłowe na
  licencjach BSD-2-Clause i LGPL-2.1+). Bez ograniczeń komercyjnych przy używaniu programu.
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/interpretacja-nvme-i-ata.md](references/interpretacja-nvme-i-ata.md) | gdy oceniasz wartości z raportu: progi, bity ostrzeżeń, atrybuty ATA, przykłady werdyktów |
| [references/uprawnienia-i-serwery.md](references/uprawnienia-i-serwery.md) | gdy widzisz `Permission denied`, pracujesz na danaco-server albo czytasz dziennik `smartd` |
| [references/opcje-i-format-json.md](references/opcje-i-format-json.md) | gdy potrzebujesz opcji spoza tabeli, typu urządzenia `-d` albo kluczy JSON do skryptu |
| [scripts/ocen-smart.py](scripts/ocen-smart.py) | gdy chcesz ocenić wynik `smartctl -j` automatycznie albo rozkodować kod wyjścia |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `smartctl` · danaco-id-1204 · plik `SKILL.md`
