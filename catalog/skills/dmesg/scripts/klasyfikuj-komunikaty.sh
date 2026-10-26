#!/usr/bin/env bash
# skill: dmesg
# danaco-id: danaco-id-1212
# program: dmesg
# plik: scripts/klasyfikuj-komunikaty.sh
# Dzieli komunikaty jądra (wyjście dmesg albo journalctl -k) na grupy diagnostyczne, liczy je i pokazuje przykłady.
# Grupy poważne (pamięć, dysk, system plików, sprzęt, jądro, sieć, temperatura) liczy razem w wierszu „poważne”.
# Użycie: sudo dmesg --time-format iso | klasyfikuj-komunikaty.sh [PRZYKŁADÓW_NA_GRUPĘ]
set -euo pipefail
przykladow="${1:-1}"
awk -v n="$przykladow" '
  function dodaj(k) { ile[k]++; if (ile[k] <= n) wzor[k] = wzor[k] "    " $0 "\n" }
  /Out of memory|oom-kill|invoked oom-killer|Killed process/ { dodaj("pamiec-oom"); next }
  /I\/O error|blk_update_request|ata[0-9.]+: (failed|exception|hard resetting)|nvme[0-9]+.*(timeout|reset|abort)/ { dodaj("dysk-we-wy"); next }
  /EXT4-fs (error|warning)|XFS \(.*\): (Corruption|metadata)|BTRFS (error|warning)|Remounting filesystem read-only/ { dodaj("system-plikow"); next }
  /Machine check|mce:|Hardware Error|EDAC|AER:/ { dodaj("sprzet-mce-pcie"); next }
  /segfault at|general protection|traps:|Call Trace|BUG:|soft lockup|blocked for more than|Kernel panic/ { dodaj("procesy-i-jadro"); next }
  /NETDEV WATCHDOG|Link is Down|link down|carrier lost/ { dodaj("siec"); next }
  /temperature above threshold|throttled/ { dodaj("temperatura"); next }
  /UFW BLOCK/ { dodaj("zapora-ufw"); next }
  /apparmor="DENIED"/ { dodaj("apparmor"); next }
  NF { ile["inne"]++ }
  END {
    split("pamiec-oom dysk-we-wy system-plikow sprzet-mce-pcie procesy-i-jadro siec temperatura zapora-ufw apparmor inne", grupy, " ")
    for (i = 1; i <= 10; i++) {
      k = grupy[i]
      if (!(k in ile)) continue
      printf "%-16s %d\n", k, ile[k]
      printf "%s", wzor[k]
      if (i <= 7) powazne += ile[k]
    }
    if (length(ile) == 0) { print "brak komunikatów na wejściu"; exit }
    printf "poważne: %d\n", powazne
  }'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `dmesg` · danaco-id-1212 · plik `scripts/klasyfikuj-komunikaty.sh`
