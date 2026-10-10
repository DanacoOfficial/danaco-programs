---
name: dmesg
description: "dmesg (util-linux 2.41.3): odczyt bufora komunikatów jądra Linux: błędy sprzętu i dysków (ata, nvme, I/O error), system plików, OOM killer, segfault i zawieszenia, karta sieciowa, czytelny czas (-T, --time-format iso), poziomy (--level err+), wynik JSON (-J) i odczyt zapisanego bufora z pliku (-F). Na danaco-nexus i danaco-server bez roota kończy się komunikatem Operacja niedozwolona (kernel.dmesg_restrict=1), więc bufor czyta się przez sudo; bufor ma 256 KiB i sięga tylko około półtorej godziny wstecz. Sięgaj po ten skill przy zleceniach: czy jądro zgłasza błędy, czy dysk się sypie, kto zabił proces (OOM), czemu serwer zwalnia, co pokazał dmesg, błędy sprzętowe po restarcie."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program dmesg (util-linux): GPL-2.0-or-later"
compatibility: "danaco-nexus: uruchamianie po nazwie dmesg, bufor jądra tylko przez sudo (bez roota działa odczyt pliku -F); danaco-server: /usr/bin/dmesg 2.41.3 przez ssh danaco-server i sudo"
metadata:
  danaco-id: danaco-id-1212
  program: dmesg
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "2.41.3"
---

# dmesg — bufor komunikatów jądra

`dmesg` wypisuje bufor pierścieniowy jądra Linux: komunikaty sterowników, dysków, systemów plików,
karty sieciowej, OOM killera, błędów procesów (segfault) i zabezpieczeń (AppArmor, zapora). To pierwsze
miejsce, gdzie widać problemy sprzętowe i niskopoziomowe, zanim usługa zacznie zgłaszać błędy.

Najważniejsza wiedza:

- Na danaco-nexus i danaco-server `kernel.dmesg_restrict = 1`, więc bez roota `dmesg` kończy się
  `dmesg: odczyt bufora jądra nie powiódł się: Operacja niedozwolona` (po angielsku
  `read kernel buffer failed: Operation not permitted`) i kodem 1. Bufor czytasz `sudo dmesg`.
- Bufor ma 256 KiB (`CONFIG_LOG_BUF_SHIFT=18`). Na danaco-nexus zapełniają go wpisy `[UFW BLOCK]` i
  odmowy AppArmor, więc 09.10.2026 sięgał tylko około 90 minut wstecz. Starsze komunikaty jądra, także z
  rozruchu i poprzednich rozruchów, czytasz `sudo journalctl -k`.
- Bez roota działa odczyt zapisanego bufora z pliku (`dmesg -F plik`) — tak działają przepisy tej paczki.

Ten plik jest rdzeniem paczki. Szczegóły leżą w plikach z sekcji „Pliki paczki”.

## 1. Do czego służy `dmesg`

- Czy jądro zgłasza błędy: `sudo dmesg --level=err+ --time-format iso`.
- Czy dysk się sypie: `ata`, `nvme`, `I/O error`, `EXT4-fs error`.
- Kto zabił proces: `Out of memory: Killed process`.
- Czy proces się wywraca: `segfault at`, `general protection`.
- Czy karta sieciowa traci łącze: `Link is Down`, `NETDEV WATCHDOG`.
- Co jądro mówi teraz: `sudo timeout 30 dmesg -W`.
- Odczyt bufora zapisanego do pliku albo przysłanego przez klienta: `dmesg -F plik`.

## 2. Kiedy inny program zamiast `dmesg`

| Pytanie | Program | Dlaczego |
|---|---|---|
| komunikaty jądra starsze niż bufor, z rozruchu | `sudo journalctl -k -b` | dziennik przechowuje wszystko od rozruchu |
| komunikaty jądra z poprzedniego rozruchu | `sudo journalctl -k -b -1` | bufor jądra znika przy restarcie |
| stan SMART dysku | `smartctl`, `nvme smart-log` | `dmesg` pokazuje objawy, nie liczniki |
| sprzęt w maszynie | `lshw`, `lspci`, `dmidecode` | inwentarz, nie zdarzenia |
| temperatury | `sensors` | odczyt bieżący |
| błędy usług | `journalctl -u` | usługi nie piszą do bufora jądra |
| pakiety odrzucone przez zaporę | `ufw status`, `journalctl -k -g 'UFW BLOCK'` | `dmesg` widzi tylko ostatnie |

## 3. Instalacja i ścieżki

| Rzecz | danaco-nexus | danaco-server |
|---|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/dmesg` (dowiązanie do `/usr/bin/dmesg`) | `/usr/bin/dmesg` |
| wersja | util-linux 2.41.3 (`dmesg -V`) | util-linux 2.41.3 |
| bez roota | `Operacja niedozwolona`, kod 1 | `Operation not permitted`, kod 1 |
| z sudo | działa (konta `admin`, `agent` bez hasła) | działa (`sudo -n` bez hasła) |
| `kernel.dmesg_restrict` | 1 | 1 |
| jądro | 7.0.0-38-generic | 7.0.0-38-generic |
| rozmiar bufora | 256 KiB, około 1270 wierszy | około 1230 wierszy, od 15:31 UTC przy odczycie o 18:33 |

Grupy `adm` i `systemd-journal` nie dają dostępu do bufora (potrzebna jest zdolność `CAP_SYSLOG`), ale
dają odczyt `journalctl -k` — na danaco-server konto `admin` czyta komunikaty jądra z dziennika bez `sudo`.

## 4. Najważniejsze opcje

| Opcja | Znaczenie |
|---|---|
| `-T` | czas zegarowy według lokalnego formatu (`[pią  9 paź 17:03:38 2026]`) |
| `--time-format iso` | czas ISO 8601 (`2026-10-09T17:03:58,428006+00:00`) — do raportów |
| `-t` | bez znaczników czasu |
| `-d` | różnica czasu między kolejnymi komunikatami |
| `-l`, `--level=err,warn` | wybrane poziomy |
| `--level=err+` | poziom err i poważniejsze (crit, alert, emerg) |
| `--level=+err` | poziom err i łagodniejsze (warn, notice, info, debug) |
| `-f`, `--facility=kern` | wybrane źródła (`kern`, `user`, `daemon` …) |
| `-x` | nazwa źródła i poziomu przed komunikatem (`kern  :err   :`) |
| `-k`, `-u` | tylko jądro, tylko przestrzeń użytkownika |
| `-J` | JSON (`{"dmesg":[{"pri":3,"time":12.5,"msg":"..."}]}`) |
| `-F plik` | odczyt z pliku zamiast z jądra (format `<pri>[czas] tekst`) |
| `-K plik` | odczyt pliku w formacie `/dev/kmsg` |
| `-r` | surowy bufor z prefiksem `<pri>` |
| `-w`, `-W` | śledzenie: wszystkie i nowe, albo tylko nowe komunikaty |
| `--since`, `--until` | okno czasu (liczone względem czasu rozruchu) |
| `-L never`, `-P` | bez kolorów, bez stronicowania |
| `-C`, `-c` | czyszczenie bufora — zmienia system, tylko na polecenie właściciela |

Pełny opis opcji, poziomów i formatów: `references/opcje-poziomy-i-formaty.md`.

## 5. Szybki start

```bash
sudo dmesg --time-format iso --level=err+ | tail -n 40
sudo dmesg --time-format iso | bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh 2
sudo dmesg --time-format iso | grep -v 'UFW BLOCK' | grep -v 'apparmor="DENIED"' | tail -n 40
sudo journalctl -q -k -b -p err -o short-iso --no-pager
```

Pierwsze polecenie pokazuje błędy w buforze, drugie dzieli cały bufor na grupy, trzecie odcina szum
zapory i AppArmor, czwarte sięga do rozruchu przez dziennik. Na danaco-server to samo przez SSH:

```bash
ssh -o BatchMode=yes danaco-server 'sudo -n dmesg --time-format iso --level=err+ | tail -n 40'
```

## 6. Przepisy sprawdzalne

Przepisy nie używają `sudo`: tworzą przykładowy bufor w formacie `<poziom>[czas] tekst` i czytają go
`dmesg -F`. Liczba w nawiasie ostrym to poziom (0 emerg … 7 debug) albo `źródło*8+poziom` (14 to
`user.info`). Zmienna `SKILL_DIR` wskazuje katalog paczki.

### Przepis 1: wersja

```bash przepis
LC_ALL=C dmesg -V
# oczekiwane: util-linux 2.41.3
```

### Przepis 2: odczyt bufora z pliku z nazwami poziomów

```bash przepis
printf '<6>[    1.000000] Linux version 7.0.0\n<3>[   12.500000] ata1.00: failed command: READ FPDMA QUEUED\n' > bufor.txt
dmesg -F bufor.txt -x
# oczekiwane: kern  :err   : [   12.500000] ata1.00: failed command
```

### Przepis 3: tylko błędy i poważniejsze

```bash przepis
cat > bufor.txt <<'KONIEC'
<6>[    1.000000] Linux version 7.0.0
<3>[   12.500000] ata1.00: failed command: READ FPDMA QUEUED
<4>[   20.000000] EXT4-fs warning (device sda1): mounting fs with errors
<3>[  300.100000] Out of memory: Killed process 1234 (python3) total-vm:100kB
<0>[  400.000000] Kernel panic - not syncing: test
KONIEC
dmesg -F bufor.txt --level=err+ -t
echo "bledow: $(dmesg -F bufor.txt --level=err+ | wc -l)"
# oczekiwane: Out of memory: Killed process 1234 (python3)
# oczekiwane: bledow: 3
```

### Przepis 4: poziom i łagodniejsze (+warn)

```bash przepis
printf '<3>[ 1.0] blad\n<4>[ 2.0] ostrzezenie\n<6>[ 3.0] informacja\n' > bufor.txt
dmesg -F bufor.txt --level=+warn -t
# oczekiwane: ostrzezenie
# oczekiwane: informacja
```

### Przepis 5: JSON i jq

```bash przepis
printf '<6>[    1.000000] Linux version 7.0.0\n<3>[   12.500000] nvme nvme0: I/O 7 QID 2 timeout, aborting\n' > bufor.txt
dmesg -F bufor.txt -J | jq -r '.dmesg[] | select(.pri <= 3) | "pri=\(.pri) \(.msg)"'
# oczekiwane: pri=3 nvme nvme0: I/O 7 QID 2 timeout, aborting
```

### Przepis 6: klasyfikacja komunikatów skryptem paczki

```bash przepis
cat > bufor.txt <<'KONIEC'
<3>[  300.100000] Out of memory: Killed process 1234 (python3) total-vm:100kB
<3>[  310.000000] blk_update_request: I/O error, dev sda, sector 2048 op 0x0:(READ)
<6>[  320.000000] python3[999]: segfault at 0 ip 00007f0000000000 sp 00007ffd00000000 error 4
<4>[  330.000000] [UFW BLOCK] IN=enp6s0 OUT= SRC=203.0.113.5 DST=198.51.100.7 PROTO=TCP DPT=22
KONIEC
dmesg -F bufor.txt -t | bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh
# oczekiwane: pamiec-oom       1
# oczekiwane: zapora-ufw       1
# oczekiwane: poważne: 3
```

### Przepis 7: źródło komunikatu (facility)

```bash przepis
printf '<6>[ 1.0] jadro startuje\n<14>[ 5.0] systemd[1]: wpis z przestrzeni uzytkownika\n' > bufor.txt
dmesg -F bufor.txt -f user -x
# oczekiwane: user  :info  :
```

### Przepis 8: odstępy czasu między komunikatami

```bash przepis
printf '<4>[ 10.000000] link down\n<4>[ 12.500000] link up\n' > bufor.txt
LC_ALL=C dmesg -F bufor.txt -d
# oczekiwane: <    2.500000>
```

### Przepis 9: stan dostępu do bufora jądra

Przepis nie zakłada wyniku dostępu: wypisuje go i ustawienie `dmesg_restrict`.

```bash przepis
if LC_ALL=C dmesg > /dev/null 2> blad.txt; then echo "bufor jadra: dostepny"; else echo "bufor jadra: brak dostepu ($(cat blad.txt))"; fi
echo "dmesg_restrict=$(cat /proc/sys/kernel/dmesg_restrict)"
# oczekiwane: dmesg_restrict=
```

### Przepis 10: brak pliku to kod 1

```bash przepis
LC_ALL=C dmesg -F nie-ma-takiego-pliku.txt 2>&1 || echo "kod=$?"
# oczekiwane: kod=1
```

### Przepis 11: surowy zapis z prefiksem poziomu

`-r` oddaje bufor w tym samym formacie, który czyta `-F`, więc zapis `sudo dmesg -r > plik` da się
później analizować bez roota.

```bash przepis
printf '<3>[ 12.500000] ata1.00: failed command\n' > bufor.txt
dmesg -F bufor.txt -r
# oczekiwane: <3>[ 12.500000] ata1.00: failed command
```

### Przepis 12: odfiltrowanie szumu zapory i AppArmor

```bash przepis
cat > bufor.txt <<'KONIEC'
<4>[ 1.0] [UFW BLOCK] IN=enp6s0 OUT= SRC=203.0.113.5 DST=198.51.100.7 PROTO=TCP DPT=5901
<5>[ 2.0] audit: type=1400 apparmor="DENIED" operation="open" profile="who" name="/etc/passwd"
<3>[ 3.0] EXT4-fs error (device sda1): ext4_find_entry:1234: inode #2: comm ls: reading directory lblock 0
KONIEC
dmesg -F bufor.txt -t | grep -v 'UFW BLOCK' | grep -v 'apparmor="DENIED"'
# oczekiwane: EXT4-fs error (device sda1)
```

### Przepis 13: tylko komunikaty jądra (-k)

```bash przepis
printf '<6>[ 1.0] komunikat jadra\n<14>[ 2.0] komunikat uzytkownika\n' > bufor.txt
dmesg -F bufor.txt -k -t
echo "jadra: $(dmesg -F bufor.txt -k | wc -l)"
# oczekiwane: jadra: 1
```

### Przepisy wymagające roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); bez niego dmesg kończy się Operacja niedozwolona
sudo dmesg --time-format iso --level=err+ | tail -n 40
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo)
sudo dmesg --time-format iso | bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh 2
```

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo); śledzenie ograniczone czasem
sudo timeout 30 dmesg -W --time-format iso
```

```bash przepis-bez-uruchomienia
# powód: wymaga połączenia SSH z danaco-server i sudo na nim
ssh -o BatchMode=yes danaco-server 'sudo -n dmesg --time-format iso --level=err+ | tail -n 40'
```

## 7. Wzorce użycia

| Chcę | Zapis |
|---|---|
| błędy w buforze | `sudo dmesg --time-format iso --level=err+` |
| ostrzeżenia bez szumu zapory | `sudo dmesg --time-format iso --level=warn+ \| grep -v 'UFW BLOCK'` |
| OOM | `sudo dmesg --time-format iso \| grep -E 'Out of memory\|oom-kill\|Killed process'` |
| dyski | `sudo dmesg --time-format iso \| grep -E 'I/O error\|ata[0-9]\|nvme[0-9]\|blk_update'` |
| systemy plików | `sudo dmesg --time-format iso \| grep -E 'EXT4-fs\|XFS\|BTRFS\|read-only'` |
| karta sieciowa | `sudo dmesg --time-format iso \| grep -E 'Link is (Up\|Down)\|NETDEV WATCHDOG'` |
| podział na grupy | `sudo dmesg --time-format iso \| bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh` |
| zapis bufora do analizy | `sudo dmesg -r > bufor-$(date +%F).txt`, potem `dmesg -F` bez roota |
| na żywo przez 30 s | `sudo timeout 30 dmesg -W --time-format iso` |
| komunikaty jądra z rozruchu | `sudo journalctl -q -k -b -o short-iso --no-pager \| head -n 100` |

## 8. Pułapki

1. **Bez roota nic.** `Operacja niedozwolona` i kod 1; nie myl z pustym buforem. Dopisz `sudo`.
2. **Krótki bufor.** 256 KiB na danaco-nexus to około 90 minut przy obecnym szumie; błąd sprzed dwóch
   godzin jest już tylko w `journalctl -k`. Pusty wynik `--level=err+` nie znaczy, że od rozruchu nie było
   błędów: 09.10.2026 bufor nie miał żadnego, a `journalctl -k -b -p err` pokazał trzy z rozruchu
   (`[Firmware Bug]: Failed to parse event in TPM Final Events Log`, `snd_hda_intel ...: no codecs found!`,
   `audit: backlog limit exceeded`).
3. **`-T` bywa niedokładny.** Czas liczony jest z czasu od rozruchu; po uśpieniu maszyny przesuwa się.
   Pomoc programu ostrzega: `may be inaccurate!`. Dla serwerów bez uśpienia różnica jest pomijalna.
4. **`-T` i `--time-format iso` na pliku (`-F`)** przeliczają czas względem bieżącego rozruchu
   maszyny, na której czytasz, a nie tej, z której pochodzi bufor. Dla cudzego pliku używaj czasu w
   sekundach.
5. **Format daty `-T` zależy od języka** (`pią  9 paź` po polsku); w raportach `--time-format iso`.
6. **`err+` i `+err` to przeciwieństwa.** `err+` to err i poważniejsze, `+err` to err i łagodniejsze.
7. **`pri` w JSON** bez `-x` to liczba łączona `źródło*8+poziom` (dla jądra równa poziomowi); z `-x`
   pola `fac` i `pri` są nazwami.
8. **`-w` nie kończy się sam.** Zawsze z `timeout`.
9. **`-C` i `-c` czyszczą bufor** dla wszystkich; po nich diagnoza traci dowody. Tylko na polecenie
   właściciela.
10. **Szum.** Na danaco-nexus 860 z około 1270 wierszy bufora to odmowy AppArmor dla profilu `who`
    (`/etc/passwd`, `/etc/nsswitch.conf`), a 270 to `[UFW BLOCK]`; odfiltruj je przed szukaniem błędów.

Szczegóły wzorców błędów i ich znaczenia: `references/wzorce-bledow-jadra.md`.

## 9. Odczyt typowych komunikatów

| Komunikat | Znaczenie | Następny krok |
|---|---|---|
| `Out of memory: Killed process 1234 (python3)` | OOM killer zabił proces | `journalctl -k -g oom`, pamięć usług, limity |
| `blk_update_request: I/O error, dev sda` | błąd odczytu lub zapisu dysku | `smartctl -a /dev/sda` |
| `ata1.00: failed command`, `hard resetting link` | problem łącza SATA albo dysku | `smartctl`, kabel, kontroler |
| `nvme nvme0: I/O ... timeout, aborting` | dysk NVMe nie odpowiada | `nvme smart-log /dev/nvme0` |
| `EXT4-fs error`, `Remounting filesystem read-only` | uszkodzenie systemu plików | zgłoś właścicielowi, `fsck` tylko odmontowany |
| `segfault at ... error 4 in libc` | proces odwołał się do złej pamięci | dziennik usługi, wersja programu |
| `INFO: task ... blocked for more than 120 seconds` | proces czeka na wejście-wyjście | dyski, NFS, obciążenie |
| `watchdog: BUG: soft lockup` | rdzeń CPU zablokowany | jądro, sterownik, sprzęt |
| `mce: [Hardware Error]`, `EDAC`, `AER:` | błąd sprzętowy (CPU, RAM, PCIe) | `journalctl -k`, dostawca serwera |
| `NIC Link is Down` | karta sieciowa straciła łącze | `ip link`, dostawca |
| `[UFW BLOCK]` | zapora odrzuciła pakiet | normalne; analiza w skillu `ufw` |
| `apparmor="DENIED"` | profil AppArmor zablokował dostęp | profil i program w polu `profile=` |

## 10. Weryfikacja wyniku

1. Odczyt miał `sudo` (albo dotyczył pliku `-F`); kod wyjścia 0.
2. Sprawdzono zasięg bufora: pierwszy wiersz `sudo dmesg --time-format iso | head -n 1`.
3. Okres sprzed bufora uzupełniono `sudo journalctl -k -b`.
4. Szum (`UFW BLOCK`, `apparmor="DENIED"`) odfiltrowano albo policzono osobno.
5. Każdy poważny komunikat potwierdzono drugim narzędziem (`smartctl`, `journalctl`, `free`).
6. Czas podano w UTC w formacie ISO.

## 11. Scenariusze zleceń

| Zlecenie | Co zrobić |
|---|---|
| „Czy jądro zgłasza błędy?” | `--level=err+` w buforze i `journalctl -k -b -p err` dla całego rozruchu |
| „Czy dysk się sypie?” | wzorce dysku w `dmesg` i `journalctl -k`, potem `smartctl` albo `nvme smart-log` |
| „Kto zabił proces?” | `grep -E 'Out of memory\|Killed process'`, potem pamięć i limity usługi |
| „Serwer zwalnia” | `blocked for more than`, `soft lockup`, `throttled`, potem `sar` |
| „Sieć znika” | `Link is Down`, `NETDEV WATCHDOG`, potem `ip -s link` |
| „Klient przysłał dmesg” | zapisz plik i `dmesg -F plik -x` bez roota, klasyfikacja skryptem |
| „Sprawdź też danaco-server” | `ssh -o BatchMode=yes danaco-server 'sudo -n dmesg ...'` |

Scenariusze krok po kroku: `references/scenariusze-diagnostyczne.md`.

## 12. Polecenia zmieniające stan (tylko ilustracja)

Poniższe polecenia zmieniają system. Asystent diagnostyki ich nie uruchamia bez polecenia właściciela.

```bash
sudo dmesg -C
sudo dmesg -n 1
sudo sysctl kernel.dmesg_restrict=0
```

`-C` czyści bufor, `-n` zmienia poziom komunikatów wypisywanych na konsolę, a zmiana `dmesg_restrict`
otwiera bufor wszystkim kontom (osłabia zabezpieczenie: bufor zawiera adresy jądra).

## 13. Raport z użycia

Raport zawiera: serwer, polecenie (z `sudo`), zasięg bufora (pierwszy i ostatni czas), liczby w
grupach ze skryptu `klasyfikuj-komunikaty.sh`, pełne wiersze poważnych komunikatów, wynik uzupełnienia
z `journalctl -k`, wniosek i następny krok. Pusty wynik raport opisuje jako „brak błędów w buforze od
GODZINY”, nie „brak błędów”.

## 14. Czego nie robić

- Nie czyść bufora (`-C`, `-c`) w trakcie diagnozy.
- Nie zmieniaj `kernel.dmesg_restrict`.
- Nie uruchamiaj `-w` bez `timeout`.
- Nie wklejaj całego bufora do kontekstu: najpierw klasyfikacja, potem wybrane wiersze.
- Nie wyciągaj wniosków o całym rozruchu z samego bufora.

## 15. Kolejność działań

1. Ustal serwer i okres, o który pyta właściciel.
2. `sudo dmesg --time-format iso | head -n 1` — od kiedy jest bufor.
3. Klasyfikacja: `sudo dmesg --time-format iso | bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh 2`.
4. Poważne grupy: pełne wiersze z kontekstem (`grep -B3 -A3`).
5. Okres sprzed bufora: `sudo journalctl -k -b` z tym samym wzorcem.
6. Potwierdzenie drugim narzędziem i raport.

## 16. `dmesg` a `journalctl -k`

| Cecha | `dmesg` | `journalctl -k` |
|---|---|---|
| źródło | bufor jądra (`/dev/kmsg`) | dziennik journald (kopia bufora) |
| zasięg | ostatnie 256 KiB (na danaco-nexus około 90 minut) | od rozruchu, także poprzednie rozruchy (`-b -1`) |
| uprawnienia na danaco-nexus | `sudo` | `sudo` |
| uprawnienia na danaco-server | `sudo` | konto `admin` bez `sudo` (grupa `adm`) |
| czas | sekundy od rozruchu z mikrosekundami | czas zegarowy wpisu |
| filtr poziomu | `--level=err+` | `-p err` |
| gdy journald nie działa | działa | nie działa |

Zasada: najpierw `dmesg` dla tego, co dzieje się teraz, potem `journalctl -k` dla całego rozruchu.

## 17. Stan zmierzony 09.10.2026

| Rzecz | danaco-nexus | danaco-server |
|---|---|---|
| wierszy w buforze | około 1270 | około 1230 |
| najstarszy wpis bufora | 17:03 UTC (odczyt 18:33) | 15:31 UTC (odczyt 18:33) |
| `--level=err+` w buforze | 0 | 0 |
| błędy jądra od rozruchu (`journalctl -k -p err`) | 3, z rozruchu 08.10 | 2, z rozruchu 08.10 (TPM, `snd_hda_intel`) |
| odmowy AppArmor w buforze | 860 (profil `who`) | 551 |
| `[UFW BLOCK]` w buforze | 270 | 576 |

## 18. Pytania i odpowiedzi

**Dlaczego `dmesg` działa w terminalu właściciela, a u agenta nie?** Właściciel uruchamia go z `sudo`
albo jako root. Konto bez `CAP_SYSLOG` dostaje `Operacja niedozwolona`.

**Czy `journalctl -k` widzi to samo?** Tak, te same komunikaty, ale od rozruchu i z poprzednich
rozruchów. `dmesg` daje znaczniki czasu jądra z mikrosekundami i działa, gdy journald nie działa.

**Czy mogę przeczytać bufor bez sudo?** Bezpośrednio nie. Można przeczytać plik zapisany wcześniej
przez roota (`sudo dmesg -r > plik`) albo przysłany przez klienta: `dmesg -F plik`.

**Czym różni się `-T` od `--time-format iso`?** Ten sam czas, inny zapis; ISO nie zależy od języka i
zawiera strefę.

**Skąd tyle odmów AppArmor dla `who`?** Profil `who` nie pozwala czytać `/etc/passwd` i
`/etc/nsswitch.conf`, a jakiś proces cyklicznie uruchamia `who`. To szum, nie atak; źródło wskaże pole
`pid=` i `ps`, a poprawka profilu należy do właściciela.

**Jak policzyć komunikaty według poziomu?** `sudo dmesg -x | cut -d: -f1,2 | tr -d ' ' | sort | uniq -c`
(wiersze w postaci `356 kern:warn`).

## 19. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| bufor pierścieniowy | pamięć jądra na komunikaty; nowe nadpisują najstarsze |
| poziom (level) | ważność 0–7: emerg, alert, crit, err, warn, notice, info, debug |
| źródło (facility) | kto zapisał: `kern` (jądro), `user`, `daemon` i inne |
| `dmesg_restrict` | ustawienie jądra: 1 — bufor czyta tylko root (`CAP_SYSLOG`) |
| OOM killer | mechanizm jądra zabijający proces przy braku pamięci |

## 20. Licencja programu

- `dmesg` należy do util-linux; według `/usr/share/doc/util-linux/copyright` pliki bez osobnego wpisu
  (`Files: *`, w tym `dmesg`) są na licencji GPL-2+ (GPL-2.0-or-later).
- Treść tego skilla: © 2025–2026 Danaco Holding Group Sp. z o.o.

## 21. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/opcje-poziomy-i-formaty.md](references/opcje-poziomy-i-formaty.md) | gdy dobierasz poziomy, źródła, format czasu, JSON albo czytasz bufor z pliku |
| [references/wzorce-bledow-jadra.md](references/wzorce-bledow-jadra.md) | gdy musisz zinterpretować komunikat: pamięć, dysk, system plików, sprzęt, sieć, AppArmor |
| [references/scenariusze-diagnostyczne.md](references/scenariusze-diagnostyczne.md) | gdy prowadzisz diagnozę krok po kroku na danaco-nexus albo danaco-server |
| [scripts/klasyfikuj-komunikaty.sh](scripts/klasyfikuj-komunikaty.sh) | gdy chcesz podzielić bufor na grupy i policzyć poważne komunikaty |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dmesg` · danaco-id-1212 · plik `SKILL.md`
