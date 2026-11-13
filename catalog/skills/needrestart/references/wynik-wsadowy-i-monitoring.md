---
skill: needrestart
danaco-id: danaco-id-1206
program: needrestart
plik: references/wynik-wsadowy-i-monitoring.md
temat: "Format wyniku needrestart: wiersze NEEDRESTART-* trybu wsadowego, wtyczka Nagios (-p) z kodami 0-3, OpenMetrics (-o) i przetwarzanie w skryptach"
---

# Wynik wsadowy, Nagios i OpenMetrics

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy odczytujesz albo przetwarzasz wynik `needrestart` w skrypcie: znaczenie
każdego wiersza `NEEDRESTART-*`, wiersz wtyczki Nagios (`-p`) z danymi wydajnościowymi, metryki
OpenMetrics (`-o`) dla Prometheusa i kody wyjścia. Przykłady pochodzą z danaco-nexus i danaco-kvm-gra2
(09.10.2026, `needrestart` 3.11, uruchomienie przez `sudo`).

## 1. Tryb wsadowy (`-b`)

Format jest zgodny z protokołem apt-dater: jeden wiersz `KLUCZ: wartość`, klucze w stałej kolejności.

| Klucz | Kiedy się pojawia | Wartość |
|---|---|---|
| `NEEDRESTART-VER` | zawsze | wersja programu |
| `NEEDRESTART-KCUR` | sprawdzenie jądra | uruchomione jądro (`uname -r`) |
| `NEEDRESTART-KEXP` | sprawdzenie jądra, gdy znane | najnowsze jądro w `/boot` |
| `NEEDRESTART-KSTA` | sprawdzenie jądra | 0 nieznany, 1 aktualne, 2 zgodna z ABI aktualizacja czeka, 3 nowa wersja czeka |
| `NEEDRESTART-UCSTA` | sprawdzenie mikrokodu | 0 nieznany, 1 aktualny, 2 przestarzały |
| `NEEDRESTART-UCCUR` | mikrokod znany | rewizja załadowana |
| `NEEDRESTART-UCEXP` | mikrokod znany | rewizja dostępna w pakiecie |
| `NEEDRESTART-SVC` | root, usługa do restartu | nazwa jednostki, np. `networkd-dispatcher.service` |
| `NEEDRESTART-CONT` | root, kontener LXC/LXD | `LXC web1` |
| `NEEDRESTART-SESS` | root, sesja na starych programach | `danaco-official @ session #1192`, `danaco-official @ user manager service` |
| `NEEDRESTART-PID` | bez roota, własne procesy | `nazwa=pid,pid` |

Opcje `-k`, `-l`, `-w` ograniczają sprawdzenia, więc i klucze: `-b -l` daje tylko `VER` i `SVC`
(`CONT`, `SESS`), `-b -k` — `VER` i wiersze `K*`, `-b -w` — `VER` i `UC*`.

Wartości odczytasz `awk -F': '`. Skrypt paczki `podsumuj-wynik.sh` robi to i zwraca kod:

| Kod | Znaczenie |
|---|---|
| 0 | nic nie wymaga restartu |
| 1 | restart usług, kontenerów, sesji albo własnych procesów |
| 2 | ponowny rozruch (`KSTA` 2/3 albo `UCSTA` 2) |
| 3 | brak danych: brak wejścia albo wynik bez jądra, mikrokodu i usług (zwykle bez roota) |

Sam `needrestart -b` kończy się kodem 0 niezależnie od wyniku — o stanie mówi treść, nie kod.

## 2. Wtyczka Nagios (`-p`)

Wynik z danaco-nexus:

```text
WARN - Kernel: 7.0.0-38-generic, Microcode: CURRENT, Services: 1 (!), Containers: none, Sessions: none|Kernel=0;0;;0;2 Microcode=0;0;;0;1 Services=1;;0;0 Containers=0;;0;0 Sessions=0;0;;0
Services:
- unattended-upgrades.service
```

| Kod | Słowo | Znaczenie |
|---|---|---|
| 0 | `OK` | nic do zrobienia |
| 1 | `WARN` | usługi, sesje albo kontenery do restartu |
| 2 | `CRIT` | wymagany ponowny rozruch (jądro, mikrokod) albo przekroczone progi |
| 3 | `UNKN` | błąd albo brak roota: `UNKN - This plugin needs to be run as root!` |

Część po `|` to dane wydajnościowe w formacie Nagios: `Etykieta=wartość;ostrzeżenie;krytyczny;min;max`.
`Kernel=0` oznacza brak oczekującego jądra, `Services=1` — jedną usługę. Przy kilku sesjach pojawiają
się bloki `Sessions:` z listą. `-p` włącza tryb wsadowy, więc niczego nie restartuje.

Monitoring wywołuje wtyczkę przez `sudo` z regułą dla konta monitoringu (wzór reguły w
`/usr/share/doc/needrestart/examples/needrestart-nagios`). Nadanie takiej reguły to zmiana konfiguracji `sudo` — decyzja
właściciela.

## 3. OpenMetrics (`-o`)

```text
needrestart_build_info{version="3.11",perl_version="v5.40.1"} 1
needrestart_kernel_status{needrestart_kernel_status="current"} 1
needrestart_kernel{running="7.0.0-38-generic",expected="7.0.0-38-generic"} 1
needrestart_ucode_status{needrestart_ucode_status="current"} 1
needrestart_ucode{running="0x0b404035",expected="0x0b404035"} 1
needrestart_processes_with_outdated_libraries 1
```

Każda metryka ma wiersze `# TYPE` i `# HELP`; wynik kończy `# EOF`. `-o` nie wypisuje nazw usług, tylko
liczbę procesów ze starymi bibliotekami. Do eksportera tekstowego (`node_exporter`, katalog
`textfile`) zapisuje się wynik do pliku `.prom` — to też zmiana systemu, wymagająca decyzji.

## 4. Przetwarzanie w skryptach

```bash
sudo needrestart -b -r l > wynik.txt
awk -F': ' '$1 == "NEEDRESTART-SVC" { print $2 }' wynik.txt
awk -F': ' '$1 == "NEEDRESTART-KSTA" { exit !($2 >= 2) }' wynik.txt && echo "potrzebny rozruch"
bash $SKILL_DIR/scripts/podsumuj-wynik.sh < wynik.txt; echo "kod=$?"
```

Przy wielu serwerach wynik każdego zapisz osobno (`wynik-danaco-nexus.txt`, `wynik-danaco-kvm-gra2.txt`),
a podsumowanie zbierz w tabeli: serwer, `KSTA`, `UCSTA`, liczba `SVC`, liczba `SESS`, kod.

## 5. Tekst trybu listy (bez `-b`)

`sudo needrestart -r l` bez terminala pisze zdania po angielsku: `Running kernel seems to be up-to-date.`,
`The processor microcode seems to be up-to-date.`, `Services to be restarted:`, `Service restarts being
deferred:` (usługi z `override_rc` z gotowym poleceniem `systemctl restart ...`), `No containers need to
be restarted.`, `No user sessions are running outdated binaries.`. Przed tym na stderr pojawiają się
komunikaty `debconf` o braku terminala. Do skryptów ten tryb się nie nadaje; do pokazania właścicielowi
gotowych poleceń restartu — tak.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `needrestart` · danaco-id-1206 · plik `references/wynik-wsadowy-i-monitoring.md`
