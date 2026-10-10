---
name: sensors
description: "sensors z lm-sensors 3.6.2: odczyt temperatur sprzętu z jądra (hwmon) bez roota: procesor AMD przez k10temp (Tctl, Tccd1, Tccd2) i dyski NVMe (Composite z progami high i crit), wynik tekstowy, surowy -u i JSON -j, wybór układu po nazwie, własne etykiety przez -c. Sięgaj po ten skill przy zleceniach: jaka jest temperatura procesora albo dysków, czy serwer się przegrzewa, czy NVMe zbliża się do progu, monitoring temperatur do raportu lub skryptu, porównanie temperatur danaco-nexus i danaco-server, dlaczego procesor zwalnia pod obciążeniem. sensors-detect nie jest potrzebny i nie wolno go uruchamiać; wentylatorów i napięć płyty jądro tu nie widzi."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program sensors (lm-sensors): GPL-2.0-or-later, biblioteka libsensors: LGPL-2.1-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie sensors (bez roota); danaco-server: brak sensors, te same czujniki w /sys/class/hwmon przez ssh danaco-server (skrypt paczki w trybie sysfs); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1214
  program: sensors
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "3.6.2"
---

# sensors — temperatury procesora i dysków NVMe

Polecenie `sensors` czyta czujniki udostępnione przez sterowniki jądra w `/sys/class/hwmon` i wypisuje
je z nazwami, jednostkami i progami. Na serwerach Danaco są to temperatury procesora AMD (sterownik
`k10temp`) i dwóch dysków NVMe (sterownik `nvme`). Program działa bez roota, odpowiada w kilkanaście
milisekund i ma wynik JSON (`-j`), więc nadaje się do raportów i skryptów monitorujących.

Najważniejsza wiedza: `Tctl` procesora nie ma w jądrze progów `high` i `crit` — ocenę robisz względem
specyfikacji procesora, a nie wyniku `sensors`. Dla NVMe próg ma tylko czujnik `Composite`; wartości
`high = +65261.8°C` przy `Sensor 1` i `Sensor 2` to brak progu, nie prawdziwa granica. `sensors-detect`
nie jest potrzebny (sterowniki są załadowane) i nie wolno go uruchamiać: sonduje magistrale sprzętowe
i proponuje zmiany w konfiguracji systemu.

Ten plik jest rdzeniem paczki. Szczegóły i skrypt wymienia sekcja „Pliki paczki” na końcu.

## 1. Do czego służy `sensors`

- Jaka jest temperatura procesora i dysków NVMe teraz.
- Czy serwer się przegrzewa albo czy NVMe zbliża się do progu `high`/`crit`.
- Dlaczego procesor zwalnia pod obciążeniem (temperatura przy pełnym obciążeniu).
- Monitoring temperatur w skrypcie lub raporcie (JSON, TSV skryptem paczki).
- Porównanie temperatur danaco-nexus i danaco-server.

## 2. Kiedy inny program zamiast `sensors`

| Zadanie | Program | Dlaczego |
|---|---|---|
| historia temperatury NVMe, przekroczenia progów w przeszłości | `sudo smartctl -a /dev/nvme0`, `sudo nvme smart-log /dev/nvme0` | dysk liczy czas powyżej progów |
| obciążenie CPU, które grzeje | `sar -u`, `pidstat`, `mpstat -P ALL` | `sensors` nie mówi, co obciąża |
| obroty wentylatorów, napięcia płyty, temperatura otoczenia | BMC serwera (IPMI) | na tych płytach czujniki płyty są w BMC, nie w jądrze |
| częstotliwość rdzeni | `grep MHz /proc/cpuinfo`, `lscpu` | `sensors` nie pokazuje taktowania |
| inwentarz sprzętu | `lshw`, `lspci` | `sensors` tylko czujniki |

## 3. Instalacja i ścieżki na serwerze

| Rzecz | Wartość |
|---|---|
| Polecenie | `sensors`, plik `/danaco-nexus/danaco-programs/bin/sensors` |
| Program | lm-sensors 3.6.2 zbudowany ze źródeł w `/danaco-nexus/danaco-programs/devops/lm-sensors` |
| Biblioteka | `lib/libsensors.so.5.0.0` (RUNPATH na katalog programu) |
| Konfiguracja | `/danaco-nexus/danaco-programs/devops/lm-sensors/etc/sensors3.conf` i pusty `etc/sensors.d/` |
| Podręcznik | `man -l /danaco-nexus/danaco-programs/devops/lm-sensors/man/man1/sensors.1` (polecenie `man sensors` go nie znajdzie) |
| Wersja | `sensors -v` → `sensors version 3.6.2 with libsensors version 3.6.2` |
| Pakiet systemowy | `lm-sensors` nie jest zainstalowany; jest tylko `libsensors5` z `/etc/sensors3.conf` (z niego ten program nie korzysta) |
| Uprawnienia | odczyt bez roota; `-s` (zapis ustawień do układu) tylko root |
| danaco-server | brak `sensors`; czujniki `k10temp` i `nvme` czytelne w `/sys/class/hwmon` |

W `sbin/` instalacji leżą też `sensors-detect`, `pwmconfig`, `fancontrol`, `isadump`, `isaset` — nie
uruchamiaj ich: sondują sprzęt albo sterują wentylatorami.

## 4. Szybki start

```bash
sensors                         # wszystkie układy, czytelnie
sensors -A 'k10temp-*'          # tylko procesor, bez wiersza Adapter
sensors -j | jq .               # JSON
sensors -u 'nvme-*'             # surowe pola: temp1_input, temp1_max, temp1_crit
bash $SKILL_DIR/scripts/temperatury.sh    # TSV z oceną progów, kod 1 przy przekroczeniu
```

## 5. Układy na danaco-nexus

Stan sprawdzony 09.10.2026 (procesor AMD Ryzen 9 9950X, dwa dyski Samsung MZQL2960HCJR-00A07):

| Układ (`sensors`) | Urządzenie | Czujniki | Progi w jądrze |
|---|---|---|---|
| `k10temp-pci-00c3` | procesor (PCI `00:18.3`) | `Tctl`, `Tccd1`, `Tccd2` | brak |
| `nvme-pci-0100` | `nvme0` (PCI `01:00.0`) | `Composite`, `Sensor 1`, `Sensor 2` | `Composite`: high 79,85 °C, crit 82,85 °C |
| `nvme-pci-0200` | `nvme1` (PCI `02:00.0`) | jak wyżej | jak wyżej |

Odczyty z tego dnia: `Tctl` 51–71 °C (zależnie od obciążenia), `Tccd1`/`Tccd2` 40–68 °C, NVMe
`Composite` 40–41 °C, `Sensor 2` 50–51 °C.

Dopasowanie układu do urządzenia: `nvme-pci-0100` to adres PCI `0000:01:00.0`, a
`readlink -f /sys/class/nvme/nvme0/device` kończy się na `0000:01:00.0` — to `nvme0`.

## 6. Znaczenie czujników

| Czujnik | Znaczenie |
|---|---|
| `Tctl` | temperatura sterująca procesora AMD, według niej działa ograniczanie taktowania |
| `Tccd1`, `Tccd2` | temperatura chipletów rdzeni (CCD); 9950X i 9900X mają po dwa |
| `Composite` (NVMe) | temperatura zbiorcza raportowana przez dysk, z progami producenta |
| `Sensor 1`, `Sensor 2` (NVMe) | czujniki wewnętrzne dysku (kontroler, pamięć) bez progów |

Progi procesora pochodzą ze specyfikacji producenta, nie z serwera: AMD podaje dla Ryzen 9 9950X i
9900X maksymalną temperaturę 95 °C. Przy pełnym obciążeniu wszystkich rdzeni `Tctl` powyżej 90 °C
oznacza pracę przy granicy i obniżanie taktowania. Szczegóły i progi: `references/czujniki-i-progi.md`.

## 7. Opcje

| Opcja | Znaczenie |
|---|---|
| (brak) | wszystkie układy, wynik czytelny |
| `UKŁAD` | wybrany układ albo wzorzec: `k10temp-*`, `nvme-pci-0100`, `nvme-*` |
| `-A` | bez wiersza `Adapter:` |
| `-u` | surowe wartości: `temp1_input: 39.850` |
| `-j` | JSON |
| `-f` | stopnie Fahrenheita |
| `-c PLIK` | inny plik konfiguracji (`-` = standardowe wejście) |
| `-n` | nie kończ błędem, gdy w systemie nie ma żadnych czujników |
| `-s` | wykonaj instrukcje `set` z konfiguracji (tylko root, zmienia ustawienia układu) |
| `--bus-list` | wiersze `bus` do konfiguracji (dla układów I2C) |
| `-v` | wersja |

Kod wyjścia: 0 przy poprawnym odczycie; 1 przy nieznanym układzie („Specified sensor(s) not found!”)
albo błędnym wzorcu („Parse error in chip name”). `-n` nie pomaga przy nieznanym układzie — działa tylko,
gdy brak jakichkolwiek czujników.

## 8. Formaty wyniku

Tekst (domyślnie):

```text
nvme-pci-0100
Adapter: PCI adapter
Composite:    +39.9°C  (low  = -273.1°C, high = +79.8°C)
                       (crit = +82.8°C)
```

Surowy (`-u`): nazwy pól jądra z trzema miejscami po przecinku (`temp1_input: 39.850`,
`temp1_max: 79.850`, `temp1_crit: 82.850`, `temp1_alarm: 0.000`).

JSON (`-j`): obiekt układów, w nim `Adapter` i obiekty czujników z polami jak w `-u`
(`{"k10temp-pci-00c3":{"Tctl":{"temp1_input":70.750000}}}`). Liczby zawsze z kropką, także w polskim
locale (sprawdzone w `pl_PL.UTF-8`). Tekst zaokrągla do 0,1 °C i obcina progi (79,85 → `+79.8°C`).

## 9. Konfiguracja i własne etykiety

- Program czyta `/danaco-nexus/danaco-programs/devops/lm-sensors/etc/sensors3.conf` (domyślny plik
  lm-sensors z etykietami dla starszych układów płyt) i pliki z `etc/sensors.d/` (pusty).
- `k10temp` i `nvme` nie wymagają konfiguracji — nazwy czujników daje sterownik.
- Katalog programów jest tylko do odczytu, więc własne etykiety podajesz plikiem `-c`:

```bash
printf 'chip "k10temp-*"\n  label temp1 "Procesor Tctl"\n' > "$TMPDIR/czujniki.conf"
sensors -c "$TMPDIR/czujniki.conf" 'k10temp-*'
```

Plik `-c` zastępuje domyślny, więc etykiety innych układów znikają (dla `k10temp` i `nvme` bez znaczenia).
Więcej: `references/konfiguracja-i-sysfs.md`.

## 10. Uprawnienia

| Działanie | Bez roota | Uwagi |
|---|---|---|
| `sensors`, `-u`, `-j`, wybór układu | tak | pełne dane |
| odczyt `/sys/class/hwmon/*/temp*_input` | tak | to samo źródło co `sensors` |
| `sensors -s` | nie | zapis ustawień układu; tylko na polecenie właściciela |
| `sensors-detect`, `pwmconfig`, `fancontrol` | nie uruchamiać | sondowanie sprzętu, sterowanie wentylatorami |
| temperatura z SMART NVMe | `sudo smartctl -A /dev/nvme0` | uzupełnienie, nie zamiennik |

## 11. danaco-server

Na danaco-server nie ma `sensors` (sprawdzone 09.10.2026), ale jądro udostępnia te same sterowniki:
`k10temp` (AMD Ryzen 9 9900X) i dwa `nvme` (Samsung MZVL2512HCJQ-00B07, progi `Composite` high 80,85 °C,
crit 84,85 °C). Skrypt paczki w trybie `sysfs` działa tam bez instalacji:

```bash
ssh -o BatchMode=yes danaco-server 'bash -s sysfs' < "$SKILL_DIR/scripts/temperatury.sh"
```

Wynik z 09.10.2026: `Tctl` 38,2 °C, NVMe `Composite` 29,9 i 31,9 °C. Ręcznie:
`ssh danaco-server 'grep . /sys/class/hwmon/hwmon*/temp*_input'` (wartości w milistopniach).

## 12. Skrypt paczki

| Skrypt | Argumenty | Działanie |
|---|---|---|
| `scripts/temperatury.sh` | `[auto\|sensors\|sysfs] [PRÓG_C]` | TSV `uklad czujnik temp_c high_c crit_c ocena`; ocena `OK`, `WYSOKA`, `KRYTYCZNA`; progi powyżej 200 °C pomijane; czujniki bez progów porównywane z `PRÓG_C` (domyślnie 90); kod 1 przy przekroczeniu |

Tryb `auto` wybiera `sensors`, gdy program jest w `PATH`, inaczej `/sys/class/hwmon`.

## 13. Przepisy

Przepisy tylko czytają czujniki. `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja programu

```bash przepis
sensors -v
# oczekiwane: sensors version 3.6.2
```

### Przepis 2: temperatura procesora

```bash przepis
sensors -A 'k10temp-*'
# oczekiwane: Tctl:
# oczekiwane: Tccd1:
```

### Przepis 3: lista układów z JSON

```bash przepis
sensors -j | jq -r 'keys[]'
# oczekiwane: k10temp-pci-00c3
# oczekiwane: nvme-pci-0100
```

### Przepis 4: progi NVMe w trybie surowym

```bash przepis
sensors -u nvme-pci-0100 | grep -E 'temp1_(max|crit):'
# oczekiwane: temp1_crit: 82.850
```

### Przepis 5: liczba Tctl do skryptu

```bash przepis
t=$(sensors -j 'k10temp-*' | jq -r '.[] | .Tctl.temp1_input')
awk -v t="$t" 'BEGIN { if (t > 0 && t < 120) print "tctl-poprawny"; else exit 1 }'
# oczekiwane: tctl-poprawny
```

### Przepis 6: ocena progów skryptem paczki

Kod 1 oznacza przekroczenie progu, nie błąd skryptu; przepis akceptuje oba wyniki.

```bash przepis
kod=0
bash "$SKILL_DIR/scripts/temperatury.sh" > t.tsv || kod=$?
[ "$kod" -le 1 ] && head -1 t.tsv && grep -c Composite t.tsv
# oczekiwane: ocena
# oczekiwane: 2
```

### Przepis 7: odczyt bez programu (sysfs)

```bash przepis
kod=0
bash "$SKILL_DIR/scripts/temperatury.sh" sysfs > t.tsv || kod=$?
[ "$kod" -le 1 ] && cut -f1 t.tsv | sort -u | grep -c '^nvme-hwmon'
# oczekiwane: 2
```

### Przepis 8: własna etykieta z konfiguracji

```bash przepis
printf 'chip "k10temp-*"\n  label temp1 "Procesor Tctl"\n' > czujniki.conf
sensors -c czujniki.conf -A 'k10temp-*'
# oczekiwane: Procesor Tctl:
```

### Przepis 9: nieznany układ daje kod 1

```bash przepis
sensors 'coretemp-*' > wynik.txt 2>&1 || echo "kod=$?"
cat wynik.txt
# oczekiwane: kod=1
# oczekiwane: Specified sensor(s) not found!
```

### Przepis 10: błędny wzorzec układu

```bash przepis
sensors nieznany-uklad 2>&1 | head -1 || true
# oczekiwane: Parse error in chip name
```

### Przepis 11: stopnie Fahrenheita

```bash przepis
sensors -f -A 'k10temp-*' | grep Tctl
# oczekiwane: °F
```

### Przepis 12: źródło danych w jądrze

```bash przepis
cat /sys/class/hwmon/hwmon*/name | sort | uniq -c
# oczekiwane: k10temp
# oczekiwane: 2 nvme
```

### Przepis 13: wykrywanie czujników (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) i sonduje magistrale sprzętowe; na serwerach Danaco sterowniki są już załadowane
sudo /danaco-nexus/danaco-programs/devops/lm-sensors/sbin/sensors-detect
```

### Przepis 14: temperatury danaco-server

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server, gdzie nie ma sensors (tryb sysfs skryptu)
ssh -o BatchMode=yes danaco-server 'bash -s sysfs' < "$SKILL_DIR/scripts/temperatury.sh"
```

## 14. Wzorce użycia

| Chcę | Zapis |
|---|---|
| wszystkie temperatury | `sensors` |
| tylko procesor | `sensors -A 'k10temp-*'` |
| tylko dyski | `sensors -A 'nvme-*'` |
| `Tctl` jako liczba | `sensors -j 'k10temp-*' \| jq '.[] .Tctl.temp1_input'` |
| `Composite` obu dysków | `sensors -j 'nvme-*' \| jq -r 'to_entries[] \| [.key, .value.Composite.temp1_input] \| @tsv'` |
| ocena progów z kodem wyjścia | `bash $SKILL_DIR/scripts/temperatury.sh` |
| próg procesora 85 °C | `bash $SKILL_DIR/scripts/temperatury.sh auto 85` |
| pomiar pod obciążeniem co 5 s | `for i in $(seq 12); do sensors -j 'k10temp-*' \| jq -r '.[] .Tctl.temp1_input'; sleep 5; done` |
| temperatury danaco-server | `ssh danaco-server 'bash -s sysfs' < $SKILL_DIR/scripts/temperatury.sh` |

## 15. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `high = +65261.8°C` | czujnik bez progu (wartość zastępcza sterownika) | ignoruj; progi tylko `Composite` |
| `low = -273.1°C` | brak dolnego progu | ignoruj |
| brak progów dla `Tctl` | `k10temp` ich nie udostępnia | specyfikacja procesora (95 °C) |
| brak wentylatorów i napięć | czujniki płyty w BMC, nie w jądrze | IPMI przez BMC |
| `man sensors` nie działa | podręcznik w katalogu programu | `man -l .../man/man1/sensors.1` |
| „Specified sensor(s) not found!” | zły wzorzec układu (`coretemp-*` na AMD) | `sensors -j \| jq keys` |
| własne etykiety innych układów zniknęły | `-c` zastępuje domyślny plik | dopisz potrzebne układy do własnego pliku |
| `Tctl` skacze o kilkanaście stopni | zmienne obciążenie, krótki pomiar | serię odczytów i `sar -u` z tego czasu |
| na danaco-server `sensors: command not found` | program tylko na danaco-nexus | tryb `sysfs` skryptu |

## 16. Weryfikacja wyniku

1. Odczyt zawiera `k10temp` i oba `nvme` (trzy układy na każdym serwerze).
2. Ocena NVMe oparta na `Composite` i jego `high`/`crit`, nie na `Sensor 1/2`.
3. Ocena procesora względem specyfikacji (95 °C) i z informacją o obciążeniu (`sar -u`, `mpstat`).
4. Pojedynczy odczyt pod zmiennym obciążeniem zastąpiony serią.
5. Raport podaje godzinę pomiaru (UTC) i serwer.

## 17. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Jaka jest temperatura procesora?” | `sensors -A 'k10temp-*'`, wynik `Tctl` z obciążeniem z `mpstat` |
| „Czy dyski się nie przegrzewają?” | `sensors -A 'nvme-*'`, `Composite` wobec `high`/`crit`; historia: `sudo smartctl -A` |
| „Czy serwer się przegrzewa pod obciążeniem?” | seria odczytów co 5 s w czasie pracy, porównanie z `sar -u` |
| „Monitoring temperatur do skryptu” | `temperatury.sh`, kod wyjścia 1 = przekroczenie |
| „Porównaj z danaco-server” | ten sam skrypt w trybie `sysfs` przez SSH |
| „Dlaczego procesor zwalnia?” | `Tctl` pod obciążeniem, `grep MHz /proc/cpuinfo`, porównanie z 95 °C |

## 18. Kolejność działań

1. `sensors -j | jq keys` — jakie układy są widoczne.
2. Odczyt temperatur (`sensors -A` albo skrypt paczki).
3. Ocena NVMe względem `Composite` high/crit; procesora względem 95 °C.
4. Gdy wartości wysokie: obciążenie w tym czasie (`sar -u`, `pidstat -u`).
5. Dla dysków historia z SMART (`sudo smartctl -A /dev/nvme0`).
6. Raport z godziną, serwerem i wartościami.

## 19. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| hwmon | podsystem jądra udostępniający czujniki w `/sys/class/hwmon` |
| układ (chip) | urządzenie z czujnikami, np. `k10temp-pci-00c3` |
| `k10temp` | sterownik temperatur procesorów AMD |
| `Tctl` | temperatura sterująca procesora AMD |
| CCD | chiplet z rdzeniami procesora AMD |
| `Composite` | zbiorcza temperatura dysku NVMe |
| BMC | kontroler zarządzania płytą serwerową (IPMI) |
| milistopień | jednostka w sysfs: 39850 = 39,85 °C |

## 20. Seria pomiarów pod obciążeniem

Jeden odczyt `Tctl` mówi mało: przy zmiennym obciążeniu wartość zmienia się o kilkanaście stopni w
ciągu sekund (09.10.2026 na danaco-nexus od 51 do 71 °C w ciągu kilku minut). Do oceny chłodzenia
zbierz serię razem z obciążeniem:

```bash
for i in $(seq 60); do
  t=$(sensors -j 'k10temp-*' | jq -r '.[] .Tctl.temp1_input')
  c=$(LC_ALL=C mpstat 1 1 | awk '$1 == "Average:" { print 100 - $NF }')
  printf '%s\t%s\t%s\n' "$(date -u +%T)" "$t" "$c"
done > "$TMPDIR/tctl-seria.tsv"
sort -t $'\t' -k2,2nr "$TMPDIR/tctl-seria.tsv" | head -3
```

Kolumny: czas UTC, `Tctl`, zajętość CPU w procentach. Wysoka temperatura przy niskiej zajętości wskazuje
na chłodzenie (radiator, przepływ powietrza w szafie); wysoka przy pełnej zajętości jest oczekiwana, o
ile nie przekracza 95 °C.

Przykład z danaco-nexus (09.10.2026, 18:41 UTC):

| Czas | `Tctl` | zajętość CPU |
|---|---|---|
| 18:41:11 | 69,4 °C | 3,3% |
| 18:41:12 | 67,4 °C | 1,3% |

Procesory Zen 5 podnoszą taktowanie pojedynczych rdzeni nawet przy małej średniej zajętości, więc
`Tctl` około 70 °C przy kilku procentach CPU nie jest objawem awarii chłodzenia. Sygnałem problemu jest
dopiero stała temperatura blisko 95 °C albo wzrost w kolejnych dniach przy podobnym obciążeniu.

## 21. Pytania i odpowiedzi

**Czy `sensors` wymaga roota?** Nie. Czyta pliki `/sys/class/hwmon`, dostępne dla wszystkich kont.

**Dlaczego nie widać wentylatorów?** Płyty B650D4U mają czujniki płyty w BMC (AST, IPMI). Jądro nie ma
sterownika układu płyty, więc `sensors` ich nie pokazuje. Narzędzia IPMI nie są zainstalowane.

**Czy trzeba uruchomić `sensors-detect`?** Nie. `k10temp` i `nvme` ładują się same; `sensors-detect`
służy do szukania układów I2C/ISA i proponuje zmiany w modułach jądra.

**Skąd różnica między `Composite` a `Sensor 2`?** To różne miejsca w dysku; `Sensor 2` bywa o
10 °C wyższy (kontroler). Producent definiuje progi tylko dla `Composite`.

**Czy `Tctl` to temperatura rdzeni?** To wartość sterująca; temperatury chipletów rdzeni to `Tccd1` i
`Tccd2`. Przy obciążeniu jednego chipletu jego `Tccd` rośnie szybciej.

**Dlaczego `hwmon0` na danaco-server to inny dysk niż na danaco-nexus?** Numeracja `hwmonN` zależy od
kolejności ładowania sterowników. Identyfikuj układ po nazwie i adresie PCI, nie po numerze.

## 22. Raport z użycia

Raport zawiera: serwer, czas pomiaru (UTC), obciążenie w tym czasie, temperatury `Tctl`, `Tccd*` i
`Composite` obu dysków, progi `high`/`crit` NVMe, ocenę względem specyfikacji procesora, zastrzeżenia
(brak czujników płyty i wentylatorów w jądrze) i rekomendację.

## 23. Czego nie robić

- Nie uruchamiaj `sensors-detect`, `pwmconfig`, `fancontrol`, `isaset`.
- Nie używaj `sensors -s` bez polecenia właściciela.
- Nie oceniaj dysku po `Sensor 1/2` z progiem 65261,8 °C.
- Nie zmieniaj plików w `/danaco-nexus/danaco-programs/devops/lm-sensors/etc` — własne etykiety przez `-c`.
- Nie instaluj pakietu `lm-sensors` na danaco-server — wystarczy tryb `sysfs`.
- Nie wyciągaj wniosków z jednego odczytu przy zmiennym obciążeniu.

## 24. Licencja programu

- `sensors` (lm-sensors): GPL-2.0-or-later; tekst licencji GPL-2 w
  `/danaco-nexus/danaco-programs/devops/lm-sensors/LICENSE`.
- `libsensors`: LGPL-2.1-or-later (nagłówek `include/sensors/sensors.h`).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 25. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/czujniki-i-progi.md](references/czujniki-i-progi.md) | gdy oceniasz, czy temperatury procesora lub NVMe są bezpieczne, i łączysz je z obciążeniem |
| [references/konfiguracja-i-sysfs.md](references/konfiguracja-i-sysfs.md) | gdy zmieniasz etykiety, czytasz czujniki bez programu (danaco-server) albo szukasz brakującego czujnika |
| [scripts/temperatury.sh](scripts/temperatury.sh) | gdy potrzebujesz tabeli temperatur z oceną progów i kodem wyjścia do monitoringu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sensors` · danaco-id-1214 · plik `SKILL.md`
