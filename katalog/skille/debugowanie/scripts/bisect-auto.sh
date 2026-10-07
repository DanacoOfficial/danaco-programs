#!/usr/bin/env bash
# Automatyczne wskazanie commita, który wprowadził błąd (git bisect run) z rozróżnieniem:
# „nie da się zbudować” (pomiń, kod 125) vs „błąd” vs „dobrze”, limitem czasu i raportem.
# Użycie (w katalogu repozytorium, czyste drzewo robocze):
#   bisect-auto.sh DOBRA_REWIZJA [ZŁA=HEAD] -- "polecenie budowania" "polecenie testu"
#   np. bisect-auto.sh v1.4.0 -- "make -s" "./prog < przypadek.txt | grep -q 'OK'"
#   Budowanie puste ("") = brak kroku budowania. Test: kod 0 = dobrze, ≠0 = błąd.
set -uo pipefail
DOBRA=${1:?dobra rewizja}; shift; ZLA=HEAD
[ "${1:-}" != "--" ] && { ZLA=$1; shift; }
[ "${1:-}" = "--" ] && shift
BUD=${1:-}; TEST=${2:?polecenie testu}
git diff --quiet && git diff --cached --quiet || { echo "BŁĄD: niezatwierdzone zmiany – bisect je pomiesza (git stash)"; exit 2; }
start=$(git rev-parse --abbrev-ref HEAD)
LOG=${TMPDIR:-/tmp}/bisect-$(date +%s).log
cat > "${TMPDIR:-/tmp}/bisect-krok.$$" <<KROK
#!/usr/bin/env bash
r=\$(git rev-parse --short HEAD)
if [ -n "$BUD" ]; then timeout ${LIMIT_BUD:-600} bash -c "$BUD" >/dev/null 2>&1 || { echo "\$r POMIŃ (budowanie)" >> "$LOG"; exit 125; }; fi
timeout ${LIMIT_TEST:-120} bash -c "$TEST" >/dev/null 2>&1; k=\$?
[ \$k = 124 ] && { echo "\$r ZŁA (przekroczony czas testu)" >> "$LOG"; exit 1; }
[ \$k = 0 ] && echo "\$r dobra" >> "$LOG" || echo "\$r ZŁA (kod \$k)" >> "$LOG"
[ \$k = 0 ] && exit 0 || exit 1
KROK
chmod +x "${TMPDIR:-/tmp}/bisect-krok.$$"
n=$(git rev-list --count "$DOBRA..$ZLA")
echo "zakres: $n commitów → oczekiwanie ~$(awk -v n="$n" 'BEGIN{printf "%d", log(n)/log(2)+1}') kroków"
git bisect start "$ZLA" "$DOBRA" >/dev/null
git bisect run "${TMPDIR:-/tmp}/bisect-krok.$$" > "${TMPDIR:-/tmp}/bisect-wyjscie.$$" 2>&1
wynik=$(/usr/bin/grep -m1 -E "is the first bad commit|There are only 'skip'ped commits" "${TMPDIR:-/tmp}/bisect-wyjscie.$$")
c=$(git rev-parse --short refs/bisect/bad 2>/dev/null)
echo "kroki:"; sed 's/^/  /' "$LOG"
if echo "$wynik" | /usr/bin/grep -q "first bad"; then
  echo "PIERWSZY ZŁY COMMIT: $(git log -1 --format='%h %an %ad %s' --date=short "$c")"
  git show --stat --format= "$c" | sed 's/^/  /'
else
  echo "NIEROZSTRZYGNIĘTE: $wynik"; /usr/bin/grep -A20 "only 'skip'ped" "${TMPDIR:-/tmp}/bisect-wyjscie.$$" | head -12
fi
git bisect reset >/dev/null 2>&1; git checkout -q "$start" 2>/dev/null
rm -f "${TMPDIR:-/tmp}/bisect-krok.$$" "${TMPDIR:-/tmp}/bisect-wyjscie.$$"
