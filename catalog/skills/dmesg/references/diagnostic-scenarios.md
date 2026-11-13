---
skill: dmesg
danaco-id: danaco-id-1212
program: dmesg
plik: references/diagnostic-scenarios.md
temat: "Diagnoza krok po kroku z dmesg: przegląd jądra, podejrzenie awarii dysku, OOM, spowolnienie, sieć, bufor od klienta, danaco-kvm-gra2"
---

# Scenariusze diagnostyczne z dmesg

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy prowadzisz diagnozę od pytania właściciela do raportu i chcesz kolejnych
kroków: przegląd jądra, dysk, OOM, spowolnienie, sieć, analiza bufora przysłanego przez klienta albo ten
sam przegląd na danaco-kvm-gra2. Polecenia `sudo` dotyczą danaco-nexus (konto `danaco-official` ma
`sudo` bez hasła); na danaco-kvm-gra2 `sudo -n` przez SSH.

## 1. Przegląd jądra: „czy jądro zgłasza błędy?”

1. Zasięg bufora: `sudo dmesg --time-format iso | head -n 1` (na danaco-nexus zwykle około 90 minut).
2. Klasyfikacja: `sudo dmesg --time-format iso | bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh 2`.
3. Gdy `poważne: 0` — sprawdź cały rozruch: `sudo journalctl -q -k -b -p err -o short-iso --no-pager`.
4. Oddziel stałe komunikaty rozruchu (TPM, `snd_hda_intel`) od nowych błędów — lista w
   `references/kernel-error-patterns.md`, sekcja 9.
5. Raport: zasięg bufora, liczby w grupach, nowe błędy z pełnym wierszem.

## 2. Podejrzenie awarii dysku

1. `sudo dmesg --time-format iso | grep -E 'I/O error|blk_update|ata[0-9]|nvme[0-9]|EXT4-fs|XFS|read-only'`.
2. To samo dla rozruchu: `sudo journalctl -q -k -b -g 'I/O error|ata[0-9]|nvme[0-9]|EXT4-fs|XFS' -o short-iso --no-pager`.
3. Ustal urządzenie (`sda`, `nvme0n1`) i jego system plików: `lsblk -o NAME,SIZE,MOUNTPOINTS`.
4. Liczniki zdrowia: `sudo smartctl -H -A /dev/sda` albo `sudo nvme smart-log /dev/nvme0`.
5. Czy system plików przeszedł w tryb tylko do odczytu: `findmnt -o TARGET,OPTIONS | grep -w ro`.
6. Wniosek i pilność: błędy skorygowane jednorazowe — obserwacja; narastające albo `read-only` — od razu
   do właściciela.

## 3. „Kto zabił proces?” (OOM)

1. `sudo dmesg --time-format iso | grep -E 'invoked oom-killer|oom-kill:|Out of memory'`.
2. Gdy bufor jest za krótki: `sudo journalctl -q -k -b -g 'oom-kill|Out of memory' -o short-iso --no-pager`.
3. Z wiersza `oom-kill:` odczytaj `task_memcg=` (usługa), `task=` i `pid=`; z `Out of memory:` — `anon-rss`.
4. `constraint=CONSTRAINT_MEMCG` — limit usługi (`systemctl show X.service -p MemoryMax,MemoryHigh`);
   `global_oom` — brak pamięci całego serwera (`free -h`, `sar -r`).
5. Sprawdź, czy usługa wstała ponownie: `sudo journalctl -q -u X.service -n 20 --no-pager`.

## 4. „Serwer zwalnia”

1. `sudo dmesg --time-format iso | grep -E 'blocked for more than|soft lockup|hung_task|throttled|rcu_sched'`.
2. Zawieszenia procesów razem z błędami dysku wskazują wejście-wyjście; razem z `throttled` — temperaturę.
3. Obciążenie bieżące: `uptime`, `top -b -n 1 | head -20`, historia `sar -u`, `sar -d`.
4. Brak komunikatów jądra przy spowolnieniu kieruje diagnozę do usług (`journalctl -u`) i zasobów
   (`sar`), nie do sprzętu.

## 5. „Sieć znika”

1. `sudo dmesg --time-format iso | grep -E 'Link is (Up|Down)|NETDEV WATCHDOG|carrier'`.
2. Czasy utraty łącza porównaj z dziennikiem usług sieciowych:
   `sudo journalctl -q -b -u systemd-networkd -o short-iso --no-pager | tail -n 30`.
3. Liczniki: `ip -s link show enp6s0`; utrata pakietów do routera: `ping -c 20` adresu routera.
4. Powtarzające się `Link is Down` — zgłoszenie dostawcy serwera z godzinami w UTC.

## 6. Bufor od klienta albo z innej maszyny

1. Zapisz plik w katalogu projektu (nie w `~`).
2. Sprawdź format: `head -n 3 plik`. Wiersze `<3>[  12.5] ...` czyta `dmesg -F plik`; plik bez `<pri>`
   wczyta się bez poziomów; format `/dev/kmsg` (`3,123,12500000,-;...`) czyta `dmesg -K plik`.
3. `dmesg -F plik -x | bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh 3`.
4. Czas zostaw w sekundach od rozruchu klienta: `-T` przeliczyłby go względem rozruchu danaco-nexus.
5. Raport jak w scenariuszu 1, z zaznaczeniem, że bufor pochodzi od klienta.

## 7. Zapis bufora do późniejszej analizy

```bash
sudo dmesg -r > /danaco-nexus/danaco-projects/PROJEKT/diagnoza/dmesg-$(date -u +%Y%m%dT%H%M).txt
```

Zapis `-r` zachowuje poziomy, więc plik czyta później `dmesg -F` bez roota. Bufor zawiera adresy IP
z wpisów zapory i nazwy kont, więc plik traktuj jako poufny i nie wysyłaj go poza zasoby właściciela.

## 8. danaco-kvm-gra2

```bash
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n dmesg --time-format iso --level=err+ | tail -n 40'
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n dmesg --time-format iso' | bash $SKILL_DIR/scripts/klasyfikuj-komunikaty.sh 2
ssh -o BatchMode=yes danaco-kvm-gra2 'sudo -n journalctl -q -k -b -p err -o short-iso --no-pager'
```

Drugie polecenie przesyła bufor do danaco-nexus i klasyfikuje go lokalnym skryptem paczki (na
danaco-kvm-gra2 paczki nie ma). Trzecie wymaga `sudo -n`, bo konto `danaco-official` na danaco-kvm-gra2 nie należy do grup
`adm` i `systemd-journal` (bez `sudo` widzi tylko własne wpisy). Bez `sudo` zdalne `dmesg` kończy się `read kernel buffer failed: Operation not permitted`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dmesg` · danaco-id-1212 · plik `references/diagnostic-scenarios.md`
