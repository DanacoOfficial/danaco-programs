#!/usr/bin/env bash
# „Gdzie on teraz stoi?” – dwa zrzuty stosów działającego procesu w odstępie N s, dobór narzędzia
# do rodzaju procesu (Python → py-spy, Go → dlv, natywny → gdb) i ocena: zawieszenie (te same
# ramki) czy powolna praca (różne ramki).
# Użycie: zrzut-stosu.sh PID [ODSTĘP_S=3]
# Serwer ma kernel.yama.ptrace_scope=1: podłączyć się można tylko do PROCESU POTOMNEGO. Do innych
# procesów konta – tylko z uprawnieniami (konto admin: sudo; skrypt sam próbuje sudo -n).
set -uo pipefail
P=${1:?PID}; O=${2:-3}
EXE=$(readlink -f /proc/$P/exe 2>/dev/null) || { echo "brak procesu $P"; exit 1; }
CMD=$(tr '\0' ' ' < /proc/$P/cmdline | cut -c1-120)
echo "proces $P: $CMD"
SUDO=""; [ "$(cat /proc/sys/kernel/yama/ptrace_scope 2>/dev/null)" -ge 1 ] && sudo -n true 2>/dev/null && SUDO="sudo -n"
rodzaj=natywny
case "$(basename "$EXE")" in python*|pypy*) rodzaj=python;; esac
if [ "$rodzaj" = natywny ] && /usr/bin/grep -aq 'runtime.gopanic' "$EXE" 2>/dev/null; then rodzaj=go; fi
zrzut() {
  case $rodzaj in
    python) $SUDO /danaco-nexus/danaco-programs/bin/py-spy dump --pid "$P" 2>&1;;
    go)     printf 'goroutines -t\nexit\n' > "${TMPDIR:-/tmp}/dlv-cmd.$$"
            $SUDO /danaco-nexus/danaco-programs/bin/dlv attach "$P" --init "${TMPDIR:-/tmp}/dlv-cmd.$$" --allow-non-terminal-interactive 2>&1 | sed -E "s/\x1b\[[0-9;]*m//g" | head -200
            rm -f "${TMPDIR:-/tmp}/dlv-cmd.$$";;
    natywny) $SUDO /danaco-nexus/danaco-programs/bin/gdb -q -p "$P" -batch -ex 'set pagination off' -ex 'thread apply all bt 25' 2>&1 \
               | /usr/bin/grep -E '^(Thread|#)';;
  esac
}
echo "rodzaj: $rodzaj${SUDO:+ (przez sudo – ptrace_scope=1)}"
cpu() { awk '{print $14+$15}' /proc/$P/stat; }   # utime+stime w taktach zegara
c0=$(cpu); zrzut > "${TMPDIR:-/tmp}/zrzut1.$$"; sleep "$O"; zrzut > "${TMPDIR:-/tmp}/zrzut2.$$"; c1=$(cpu)
proc=$(awk -v a="$c0" -v b="$c1" -v o="$O" -v hz="$(getconf CLK_TCK)" 'BEGIN{printf "%.0f", (b-a)/hz/o*100}')
cat "${TMPDIR:-/tmp}/zrzut2.$$"
if /usr/bin/grep -qiE 'denied|Operation not permitted|Niewłaściwy ioctl|could not attach' "${TMPDIR:-/tmp}/zrzut2.$$"; then
  echo "BRAK DOSTĘPU (ptrace). Uruchom program pod narzędziem od startu: py-spy record -- …, gdb --args …, dlv exec …"
elif diff -q <(sed -E 's/0x[0-9a-f]+//g' "${TMPDIR:-/tmp}/zrzut1.$$") <(sed -E 's/0x[0-9a-f]+//g' "${TMPDIR:-/tmp}/zrzut2.$$") >/dev/null; then
  if [ "$proc" -ge 50 ]; then
    echo "OCENA: stosy identyczne, CPU ${proc}% → PĘTLA / długie obliczenie w tym miejscu (nie blokada); sprawdź warunek wyjścia, --locals"
  else
    echo "OCENA: stosy identyczne, CPU ${proc}% → ZAWIESZENIE: czeka (blokada, kolejka, gniazdo, wejście); szukaj wzajemnego czekania wątków"
  fi
else
  echo "OCENA: stosy różne, CPU ${proc}% → proces PRACUJE (wolno?) – profiluj (skill profilery-wydajnosci)"
fi
rm -f "${TMPDIR:-/tmp}/zrzut1.$$" "${TMPDIR:-/tmp}/zrzut2.$$"
