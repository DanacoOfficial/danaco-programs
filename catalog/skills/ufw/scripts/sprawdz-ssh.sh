#!/usr/bin/env bash
# skill: ufw
# danaco-id: danaco-id-1207
# program: ufw
# plik: scripts/sprawdz-ssh.sh
# Ocena ryzyka odcięcia SSH na podstawie wyniku ufw status (verbose albo numbered, po polsku lub angielsku).
# Tylko analiza tekstu: nie wywołuje ufw i niczego nie zmienia.
# Użycie: sudo ufw status verbose | sprawdz-ssh.sh [--port N] [PLIK]
set -euo pipefail

port=22
if [ "${1:-}" = "--port" ]; then
  port="${2:?podaj numer portu SSH}"
  shift 2
fi
plik="${1:--}"

awk -v port="$port" '
function obejmuje(spec,    czesci, n, i, zakres) {
  sub(/\/(tcp|udp)$/, "", spec)
  if (spec == "Anywhere" || (spec == "OpenSSH" && port == 22)) return 1
  n = split(spec, czesci, ",")
  for (i = 1; i <= n; i++) {
    if (czesci[i] == port) return 1
    if (split(czesci[i], zakres, ":") == 2 && port + 0 >= zakres[1] + 0 && port + 0 <= zakres[2] + 0) return 1
  }
  return 0
}
/^#/ { next }
/^(Status|Stan):/ { stan = $2; next }
/^(Default|Domyślnie):/ { polityka = $2; next }
{
  wiersz = $0
  sub(/^\[ *[0-9]+\] */, "", wiersz)
  n = split(wiersz, t, /[ \t]+/)
  akcja = 0
  for (i = 2; i <= n; i++) if (t[i] ~ /^(ALLOW|DENY|REJECT|LIMIT)$/) { akcja = i; break }
  if (!akcja || !obejmuje(t[1])) next
  if (wiersz ~ /\(v6\)/) next
  if (t[akcja + 1] == "OUT" || t[akcja + 1] == "FWD") next
  zrodlo = (t[akcja + 1] == "IN") ? t[akcja + 2] : t[akcja + 1]
  printf "reguła dotycząca portu %s: %s\n", port, wiersz
  if (t[akcja] ~ /^(DENY|REJECT)$/ && zrodlo == "Anywhere" && !dozwolony_wszedzie) zablokowany = 1
  if (t[akcja] ~ /^(ALLOW|LIMIT)$/) {
    if (zrodlo == "Anywhere" && !zablokowany) dozwolony_wszedzie = 1
    else if (zrodlo != "Anywhere") zrodla = zrodla " " zrodlo
  }
}
END {
  if (stan == "") { print "BŁĄD: brak wiersza Status/Stan — to nie jest wynik ufw status"; exit 2 }
  printf "zapora: %s, polityka przychodzących: %s\n", stan, (polityka == "" ? "nieznana (użyj status verbose)" : polityka)
  if (stan == "inactive" || stan == "nieaktywny") {
    print "UWAGA: zapora wyłączona; przed ufw enable musi istnieć reguła ALLOW lub LIMIT dla portu " port
    exit (dozwolony_wszedzie ? 0 : 1)
  }
  if (dozwolony_wszedzie) { print "wynik: SSH (port " port ") dozwolony ze wszystkich adresów"; exit 0 }
  if (zrodla != "") { print "wynik: SSH (port " port ") dozwolony tylko z:" zrodla " — sprawdź, czy obejmuje adres administratora"; exit 0 }
  print "UWAGA: brak reguły dopuszczającej SSH (port " port "); zmiana zasad lub reload grozi odcięciem dostępu"
  exit 1
}
' "$plik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ufw` · danaco-id-1207 · plik `scripts/sprawdz-ssh.sh`
