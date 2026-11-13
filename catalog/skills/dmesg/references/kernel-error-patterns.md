---
skill: dmesg
danaco-id: danaco-id-1212
program: dmesg
plik: references/kernel-error-patterns.md
temat: "Interpretacja komunikatów jądra: pamięć i OOM, dyski SATA i NVMe, systemy plików, błędy sprzętu MCE i PCIe, procesy i zawieszenia, sieć, temperatura, AppArmor i zapora"
---

# Wzorce błędów jądra i ich znaczenie

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy w wyniku `dmesg` albo `journalctl -k` pojawia się komunikat, którego znaczenia
nie znasz, gdy skrypt `klasyfikuj-komunikaty.sh` zgłosił grupę poważną albo gdy trzeba ocenić, czy
komunikat jest szumem, czy objawem awarii. Każda grupa ma wzorzec `grep -E`, przykładowe wiersze, ocenę
i następny krok. Grupy odpowiadają nazwom ze skryptu paczki.

## 1. Pamięć: `pamiec-oom`

Wzorzec: `Out of memory|oom-kill|invoked oom-killer|Killed process`

```text
python3 invoked oom-killer: gfp_mask=0x140cca(GFP_HIGHUSER_MOVABLE|__GFP_COMP), order=0, oom_score_adj=0
oom-kill:constraint=CONSTRAINT_NONE,nodemask=(null),cpuset=/,mems_allowed=0,global_oom,task_memcg=/system.slice/x.service,task=python3,pid=1234,uid=1001
Out of memory: Killed process 1234 (python3) total-vm:8123456kB, anon-rss:7900000kB, file-rss:0kB
```

Ocena: poważne. Jądro zabiło proces, bo zabrakło pamięci. Pole `task_memcg=` wskazuje usługę albo
sesję, `anon-rss` ile pamięci zajmował proces. `constraint=CONSTRAINT_MEMCG` oznacza limit grupy
(`MemoryMax=` usługi albo kontenera), nie brak pamięci całego serwera.

Następny krok: `sudo journalctl -k -b -g 'oom'` (wszystkie przypadki od rozruchu), `free -h`, limity
usługi `systemctl show X.service -p MemoryMax`, historia pamięci `sar -r`.

## 2. Dyski: `dysk-we-wy`

Wzorzec: `I/O error|blk_update_request|ata[0-9.]+: (failed|exception|hard resetting)|nvme[0-9]+.*(timeout|reset|abort)`

```text
blk_update_request: I/O error, dev sda, sector 2048 op 0x0:(READ) flags 0x0 phys_seg 1 prio class 0
ata1.00: exception Emask 0x0 SAct 0x1 SErr 0x0 action 0x0
ata1.00: failed command: READ FPDMA QUEUED
ata1: hard resetting link
nvme nvme0: I/O 7 QID 2 timeout, aborting
nvme nvme0: Abort status: 0x0
```

Ocena: poważne. Pojedynczy reset łącza po rozruchu bywa przypadkowy; powtarzające się błędy tego samego
sektora albo kolejne timeouty NVMe zapowiadają awarię dysku. `Buffer I/O error on dev` po odłączeniu
urządzenia USB jest normalne.

Następny krok: `sudo smartctl -a /dev/sda` (liczniki `Reallocated_Sector_Ct`, `Current_Pending_Sector`),
`sudo nvme smart-log /dev/nvme0` (`media_errors`, `critical_warning`), mapowanie urządzenia na system
plików `lsblk`.

## 3. Systemy plików: `system-plikow`

Wzorzec: `EXT4-fs (error|warning)|XFS \(.*\): (Corruption|metadata)|BTRFS (error|warning)|Remounting filesystem read-only`

```text
EXT4-fs error (device sda1): ext4_find_entry:1234: inode #2: comm ls: reading directory lblock 0
EXT4-fs (sda1): Remounting filesystem read-only
XFS (nvme0n1p2): Metadata corruption detected at xfs_buf_ioend+0x1a/0x60
```

Ocena: poważne. `Remounting filesystem read-only` oznacza, że zapisy na tym systemie plików już się nie
udają — usługi zaczną zgłaszać błędy zapisu. Naprawa (`fsck`, `xfs_repair`) wymaga odmontowania i
decyzji właściciela.

Następny krok: `findmnt -o TARGET,SOURCE,OPTIONS | grep ro,`, zgłoszenie właścicielowi od razu.

## 4. Sprzęt: `sprzet-mce-pcie`

Wzorzec: `Machine check|mce:|Hardware Error|EDAC|AER:`

```text
mce: [Hardware Error]: Machine check events logged
EDAC MC0: 1 CE memory read error on CPU_SrcID#0_MC#0_Chan#1_DIMM#0
pcieport 0000:00:1c.0: AER: Corrected error message received from 0000:06:00.0
```

Ocena: `CE` (corrected error) i `AER: Corrected` to błędy skorygowane — pojedyncze są tolerowane,
narastające wskazują wymianę modułu pamięci albo karty. `Uncorrected` i `Fatal` są krytyczne. Na
serwerach OVH taki wpis przekazuje się dostawcy.

Następny krok: `sudo journalctl -k -b -g 'EDAC|mce|AER'` (liczba od rozruchu), `lshw -class memory`.

## 5. Procesy i jądro: `procesy-i-jadro`

Wzorzec: `segfault at|general protection|traps:|Call Trace|BUG:|soft lockup|blocked for more than|Kernel panic`

```text
python3[999]: segfault at 0 ip 00007f... sp 00007ffd... error 4 in libc.so.6[7f...+195000]
INFO: task kworker/u64:2:123 blocked for more than 122 seconds.
watchdog: BUG: soft lockup - CPU#3 stuck for 26s! [qemu-system-x86:4567]
```

Ocena: `segfault` dotyczy jednego programu (błąd programu albo uszkodzona biblioteka); `blocked for more
than` — proces czeka na wejście-wyjście (dysk, NFS), często razem z grupą `dysk-we-wy`; `soft lockup` i
`Call Trace` — problem jądra albo sterownika, poważny.

Następny krok: dla `segfault` dziennik usługi i wersja pakietu; dla zawieszeń `sar -d`, `iostat -x 1 5`.

## 6. Sieć: `siec`

Wzorzec: `NETDEV WATCHDOG|Link is Down|link down|carrier lost`

```text
igb 0000:06:00.0 enp6s0: NIC Link is Down
NETDEV WATCHDOG: enp6s0 (igb): transmit queue 0 timed out
```

Ocena: utrata łącza fizycznego albo zawieszenie karty. Pojedyncze `Link is Down`/`Up` przy pracach
dostawcy jest normalne; powtarzające się — kabel, port przełącznika, sterownik.

Następny krok: `ip -s link show enp6s0` (liczniki błędów), `ethtool enp6s0`, zgłoszenie dostawcy.

## 7. Temperatura: `temperatura`

Wzorzec: `temperature above threshold|throttled`

```text
CPU0: Core temperature above threshold, cpu clock throttled (total events = 1)
```

Ocena: procesor zwalnia z powodu temperatury; wydajność spada. Następny krok: `sensors`.

## 8. Szum: `zapora-ufw` i `apparmor`

```text
[UFW BLOCK] IN=enp6s0 OUT= MAC=... SRC=31.59.220.26 DST=5.39.69.152 ... PROTO=TCP SPT=43400 DPT=5901
audit: type=1400 audit(...): apparmor="DENIED" operation="open" class="file" profile="who" name="/etc/passwd" pid=3616922 comm="who"
kauditd_printk_skb: 6 callbacks suppressed
```

Ocena: `[UFW BLOCK]` to odrzucone połączenia z internetu (skanowanie portów) — normalne przy włączonym
logowaniu zapory. `apparmor="DENIED"` to odmowa dostępu przez profil; na danaco-nexus 09.10.2026
odmowy dotyczyły profilu `who` i stanowiły większość bufora. `callbacks suppressed` znaczy, że jądro
ograniczyło liczbę komunikatów audytu. Same w sobie nie są awarią, ale wypierają z bufora inne wpisy.

Następny krok: szum odfiltruj przed analizą; nietypowy profil AppArmor (np. usługa produkcyjna) zgłoś
właścicielowi.

## 9. Komunikaty z rozruchu, które nie są awarią

| Komunikat | Znaczenie |
|---|---|
| `[Firmware Bug]: Failed to parse event in TPM Final Events Log` | błąd w dzienniku TPM oprogramowania płyty; nieszkodliwy |
| `snd_hda_intel ...: no codecs found!` | brak kodeka audio w serwerze; nieszkodliwy |
| `audit: backlog limit exceeded` | kolejka audytu przepełniona chwilowo; sprawdź, czy się powtarza |
| `NOTICE: Automounting of tracing to debugfs is deprecated` | informacja o zmianie w jądrze |

Pierwsze dwa wpisy pojawiają się na danaco-nexus i danaco-kvm-gra2 przy każdym rozruchu z priorytetem
`err`, więc w raporcie trzeba je oddzielić od nowych błędów. `audit: backlog limit exceeded` wystąpił na
danaco-nexus 08.10.2026 o 14:06 UTC jako `err`; ostatni ma priorytet `warn`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dmesg` · danaco-id-1212 · plik `references/kernel-error-patterns.md`
