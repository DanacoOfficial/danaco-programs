#!/usr/bin/env bash
# skill: checkdmarc
# danaco-id: danaco-id-0057
# program: checkdmarc
# plik: scripts/raport-domen.sh
#
# Jeden wiersz podsumowania na domenę: SPF, liczba zapytań DNS, DMARC, tryb MTA-STS, DNSSEC,
# a pod spodem ostrzeżenia SPF i DMARC. Obsługuje wynik w postaci obiektu (jedna domena) i listy.
# Użycie: raport-domen.sh domena [domena ...]   albo   raport-domen.sh plik-z-lista-domen
# Serwer DNS: zmienna SERWER_DNS (domyślnie https://1.1.1.1/dns-query, czyli DNS-over-HTTPS).
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "użycie: $0 domena [domena ...] | plik-z-lista-domen" >&2
  exit 2
fi

serwer_dns=${SERWER_DNS:-https://1.1.1.1/dns-query}
wynik=$(mktemp)
trap 'rm -f "$wynik"' EXIT

checkdmarc -n "$serwer_dns" -f json "$@" > "$wynik"

jq -r '
  (if type == "array" then .[] else . end)
  | "\(.domain) SPF:\(.spf.valid) lookups:\(.spf.dns_lookups) DMARC:\(.dmarc.record // "brak") MTA-STS:\(.mta_sts.policy.mode // "brak") DNSSEC:\(.dnssec)"
' "$wynik"

jq -r '
  (if type == "array" then .[] else . end)
  | .domain as $domena
  | [(.spf.warnings // [])[], (.dmarc.warnings // [])[]]
  | .[]
  | "ostrzeżenie \($domena): \(.)"
' "$wynik"

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `checkdmarc` · danaco-id-0057 · plik `scripts/raport-domen.sh`
