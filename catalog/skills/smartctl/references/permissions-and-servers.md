---
skill: smartctl
danaco-id: danaco-id-1204
program: smartctl
plik: references/permissions-and-servers.md
temat: "Uprawnienia smartctl, komunikaty błędów, praca na danaco-kvm-gra2 bez smartctl, demon smartd i jego dziennik"
---

# Uprawnienia, serwery i demon smartd

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `smartctl` zgłasza `Permission denied` albo inny błąd otwarcia urządzenia,
gdy diagnozujesz dyski na danaco-kvm-gra2 (tam `smartctl` nie jest zainstalowany), gdy chcesz odczytać
dane dysku bez roota albo gdy sprawdzasz, co zgłasza demon `smartd`.

## 1. Dlaczego potrzebny jest root

`smartctl` wysyła do dysku polecenia administracyjne (NVMe Admin Command, ATA PASS-THROUGH). Jądro
pozwala na to tylko procesowi, który może otworzyć urządzenie i ma uprawnienie `CAP_SYS_ADMIN` albo
`CAP_SYS_RAWIO`. Stan uprawnień na danaco-nexus (09.10.2026):

| Urządzenie | Prawa | Właściciel | Skutek dla konta `danaco-official` |
|---|---|---|---|
| `/dev/nvme0`, `/dev/nvme1` (kontroler) | `crw-------` | `root root` | brak dostępu |
| `/dev/nvme0n1`, `/dev/nvme1n1` (przestrzeń nazw) | `brw-rw----` | `root disk` | brak dostępu, konto nie jest w grupie `disk` |
| `/dev/ng0n1`, `/dev/ng1n1` (urządzenie ogólne) | `crw-------` | `root root` | brak dostępu |

Konto `danaco-official` ma `sudo` bez hasła, więc pełny odczyt to `sudo smartctl ...`. Nie
dopisuj kont do grupy `disk` i nie zmieniaj praw urządzeń: grupa `disk` daje odczyt i zapis
surowych danych całego dysku z pominięciem praw plików.

## 2. Co działa bez roota

| Polecenie | Wynik |
|---|---|
| `smartctl --version` | wersja, kod 0 |
| `smartctl --scan` | `/dev/nvme0 -d nvme # /dev/nvme0, NVMe device` i tak samo `nvme1`, kod 0 |
| `smartctl -j --scan` | ta sama lista w JSON (`devices[].name`, `type`, `protocol`) |
| `smartctl -d test /dev/nvme0` | `Device of type 'nvme' [NVMe] detected`, potem błąd otwarcia, kod 2 |
| `cat /sys/class/nvme/nvme0/model` | model kontrolera |
| `cat /sys/class/nvme/nvme0/firmware_rev` | wersja firmware |
| `cat /sys/class/nvme/nvme0/state` | `live` dla działającego kontrolera |
| `cat /sys/class/nvme/nvme0/hwmon*/temp1_input` | temperatura w tysięcznych °C (`39850`) |
| `sensors` | temperatura `Composite` z progami `high` i `crit` |
| `nvme list` | lista dysków z modelem, zajętością i firmware |

## 3. Komunikaty i kody

| Komunikat | Kod | Przyczyna | Postępowanie |
|---|---|---|---|
| `Smartctl open device: /dev/nvme0 failed: Permission denied` | 2 | brak roota | `sudo` |
| `Smartctl open device: /dev/nvme9 failed: No such device` | 2 | nie ma takiego urządzenia | `smartctl --scan` |
| `SMART overall-health self-assessment test result: FAILED!` | bit 3 | werdykt producenta | wymiana dysku |
| `Error Information Log Entries` rośnie | bit 6 | wpisy w dzienniku kontrolera | `-l error`, porównaj z dziennikiem jądra |

W wyniku JSON komunikaty błędów są w `smartctl.messages[]` (`string`, `severity`), a kod w
`smartctl.exit_status`. Przy błędzie otwarcia JSON nie ma sekcji `device` ani `smart_status`;
nazwę urządzenia znajdziesz w `smartctl.argv`.

## 4. danaco-kvm-gra2

Sprawdzone 09.10.2026 przez `ssh -o BatchMode=yes danaco-kvm-gra2`:

| Rzecz | Stan |
|---|---|
| system | Ubuntu 26.04.1 LTS, `LANG=C.UTF-8` |
| `smartctl` | brak (`command -v smartctl` puste) |
| `nvme` | brak |
| dyski | `nvme0n1`, `nvme1n1`: SAMSUNG MZVL2512HCJQ-00B07, 476,9 GiB, firmware GXA7802Q |
| temperatura z sysfs | `29850` (29,85 °C) dla `nvme0` |

Do pełnej diagnozy SMART na danaco-kvm-gra2 potrzebny jest pakiet `smartmontools` (dostarcza
`smartctl` i usługę `smartd`). Instalacja pakietu to zmiana systemu: decyzję podejmuje właściciel.
Do tego czasu odczyt bez instalacji:

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'for d in /sys/class/nvme/nvme*; do echo "$d $(cat $d/model) $(cat $d/firmware_rev) $(cat $d/hwmon*/temp1_input)"; done'
```

Sysfs nie podaje zużycia, zapasu ani błędów nośnika — te pola są tylko w logu SMART.

## 5. Demon `smartd` na danaco-nexus

| Rzecz | Wartość |
|---|---|
| usługa | `smartmontools.service`, aktywna i włączona |
| konfiguracja | `/etc/smartd.conf`: `DEVICESCAN -d removable -n standby -m root -M exec /usr/share/smartmontools/smartd-runner` |
| monitorowane | 2 urządzenia NVMe (`Monitoring 0 ATA/SATA, 0 SCSI/SAS and 2 NVMe devices`) |
| stan | `/var/lib/smartmontools/smartd.<model>-<numer>.nvme.state` |
| powiadomienia | poczta do `root` przez `smartd-runner` |
| testy według harmonogramu | brak (w konfiguracji nie ma dyrektywy `-s`) |

Dziennik demona: `sudo journalctl -u smartmontools --since -7d`. Bez `sudo` konto `danaco-official` widzi w
`journalctl` tylko część wpisów; polecenie `journalctl -t smartd` bez roota zwróciło `-- No entries --`.
Zmiana `/etc/smartd.conf` i restart usługi to zmiana konfiguracji systemu — tylko na polecenie
właściciela.

## 6. Lokalizacja wyniku

Na danaco-nexus `LANG=pl_PL.UTF-8`, więc tekstowy wynik `smartctl -a` ma separatory tysięcy i
przecinek dziesiętny: `Data Units Read: 43 284 388 [22,1 TB]`. Z `LC_ALL=C` ten sam wiersz to
`43,284,389 [22.1 TB]`. Na danaco-nexus `sudo` przekazuje zmienne `LC_*`, więc działają obie
postaci: `LC_ALL=C sudo smartctl -A /dev/nvme0` i `sudo env LC_ALL=C smartctl -A /dev/nvme0`
(sprawdzone 09.10.2026). Na innym serwerze polityka `env_keep` w `sudoers` może być inna, dlatego
w skryptach pewniejsza jest druga postać, a najlepiej wynik `-j`, który zawsze ma surowe liczby.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `smartctl` · danaco-id-1204 · plik `references/permissions-and-servers.md`
