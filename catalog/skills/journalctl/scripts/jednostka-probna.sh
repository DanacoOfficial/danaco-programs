#!/usr/bin/env bash
# skill: journalctl
# danaco-id: danaco-id-1201
# program: journalctl
# plik: scripts/jednostka-probna.sh
# Odtwarza awarię na własnej przejściowej jednostce użytkownika i wypisuje jej dziennik; jednostka znika po próbie.
# Użycie: jednostka-probna.sh exit|oom|timeout|restart|lancuch
# Nie dotyka usług serwera: systemd-run --user, nazwy danaco-proba-<scenariusz>-<pid>, opcja --collect.
set -euo pipefail
scenariusz="${1:?podaj scenariusz: exit, oom, timeout, restart albo lancuch}"
nazwa="danaco-proba-$scenariusz-$$"
uruchom() { systemd-run --user --collect --quiet -p SyslogIdentifier="$nazwa" "$@"; }
case "$scenariusz" in
  exit)
    uruchom --wait --unit="$nazwa" bash -c 'echo "<6>wczytuję konfigurację"; echo "<3>brak pliku konfiguracji"; exit 2' || true ;;
  oom)
    uruchom --wait --unit="$nazwa" -p MemoryMax=48M -p MemorySwapMax=0 \
      python3 -c 'b = bytearray(300 * 1024 * 1024); [b.__setitem__(i, 1) for i in range(0, len(b), 4096)]' || true ;;
  timeout)
    uruchom --wait --unit="$nazwa" -p RuntimeMaxSec=2 sleep 30 || true ;;
  restart)
    uruchom --unit="$nazwa" -p Restart=on-failure -p RestartSec=1 -p StartLimitBurst=3 -p StartLimitIntervalSec=30 \
      bash -c 'echo "<3>pada przy starcie"; exit 1'
    sleep 7 ;;
  lancuch)
    for rola in a b; do
      uruchom --unit="$nazwa-$rola" bash -c "sleep $([ $rola = a ] && echo 0 || echo 2); echo \"<3>awaria etapu $rola\"; exit 1"
    done
    sleep 4 ;;
  *) echo "nieznany scenariusz: $scenariusz" >&2; exit 2 ;;
esac
sleep 1
journalctl -q --no-pager --user -u "$nazwa*" -o cat | cut -c1-140

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `journalctl` · danaco-id-1201 · plik `scripts/jednostka-probna.sh`
