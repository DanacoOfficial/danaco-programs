#!/usr/bin/env bash
# skill: sar
# danaco-id: danaco-id-1202
# program: sar
# plik: scripts/podsumowanie-dnia.sh
# Podsumowanie pliku danych sysstat: średnia i szczyt CPU, szczyt obciążenia, pamięci, %iowait
# i najbardziej zajętego urządzenia blokowego (z godziną). Liczby zawsze z kropką dziesiętną.
# Użycie: podsumowanie-dnia.sh PLIK_SA
set -euo pipefail
plik="${1:?podaj plik danych sysstat (np. /var/log/sysstat/sa09)}"
[ -r "$plik" ] || { echo "BŁĄD: nie można odczytać $plik" >&2; exit 2; }
LC_ALL=C sadf -j "$plik" -- -u -q -r -d | jq -r '
  def r2: . * 100 | round / 100;
  .sysstat.hosts[0] as $h
  | [$h.statistics[] | select(.timestamp != null)] as $s
  | if ($s | length) == 0 then "BŁĄD: plik nie zawiera próbek" | halt_error(1) else . end
  | [$s[] | {t: .timestamp.time, c: (."cpu-load"[] | select(.cpu == "all"))}] as $cpu
  | [$s[] | {t: .timestamp.time, q: .queue}] as $q
  | [$s[] | {t: .timestamp.time, m: .memory}] as $m
  | [$s[] | .timestamp.time as $t | .disk[]? | {t: $t, d: ."disk-device", u: ."util-percent", a: .await}] as $d
  | ($cpu | max_by(100 - .c.idle)) as $cmax
  | ($cpu | max_by(.c.iowait)) as $wmax
  | ($q | max_by(.q."ldavg-1")) as $qmax
  | ($m | max_by(.m."memused-percent")) as $mmax
  | "host: \($h.nodename), CPU: \($h."number-of-cpus"), data: \($h."file-date"), próbek: \($s | length)",
    "cpu średnio zajęte %: \(([$cpu[] | 100 - .c.idle] | add / length) | r2)",
    "cpu szczyt %: \((100 - $cmax.c.idle) | r2) o \($cmax.t)",
    "iowait szczyt %: \($wmax.c.iowait) o \($wmax.t)",
    "ldavg-1 szczyt: \($qmax.q."ldavg-1") o \($qmax.t)",
    "pamięć zajęta szczyt %: \($mmax.m."memused-percent") o \($mmax.t)",
    (if ($d | length) > 0 then ($d | max_by(.u)) as $dmax
      | "dysk %util szczyt: \($dmax.u) \($dmax.d) o \($dmax.t) (await \($dmax.a) ms)"
     else "dysk: brak danych -d w pliku" end)'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sar` · danaco-id-1202 · plik `scripts/podsumowanie-dnia.sh`
