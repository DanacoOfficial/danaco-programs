#!/bin/bash
# skill: biala-lista-vat
# danaco-id: danaco-id-0094
# program: biala-lista-vat
# plik: scripts/przed-przelewem.sh
# Kontrola przed przelewem B2B: status VAT kontrahenta i obecność rachunku na białej liście, wpis do dziennika CSV.
# Użycie: przed-przelewem.sh NIP NRB KWOTA_PLN [dziennik.csv]
# Kod wyjścia: 0 = można płacić; 1 = rachunek spoza listy, podatnik nie jest czynny albo błąd zapytania (decyzja człowieka).
NIP="$1"; NRB="${2// /}"; KWOTA="$3"; DZIENNIK="${4:-kontrole-bialej-listy.csv}"
WYNIK=$(timeout 30 biala-lista-vat sprawdz "$NIP" "$NRB" 2>/dev/null | sed -n '/^{/,$p')
NA_LISCIE=$(printf '%s' "$WYNIK" | jq -r '.result.accountAssigned // empty' 2>/dev/null)
REQ=$(printf '%s' "$WYNIK" | jq -r '.result.requestId // empty' 2>/dev/null)
STATUS=$(timeout 30 biala-lista-vat nip "$NIP" 2>/dev/null | jq -r '.result.subject.statusVat // "BRAK"' 2>/dev/null)
echo "$(date -Iseconds);$NIP;${NRB:0:4}…${NRB: -4};$KWOTA;${STATUS:-BLAD};${NA_LISCIE:-BLAD};$REQ" >> "$DZIENNIK"
echo "NIP $NIP: status VAT ${STATUS:-błąd zapytania}, rachunek na liście: ${NA_LISCIE:-błąd zapytania}, requestId: ${REQ:-brak}"
[ "$NA_LISCIE" = "TAK" ] && [ "$STATUS" = "Czynny" ] && exit 0
if awk -v k="${KWOTA/,/.}" 'BEGIN { exit !(k > 15000) }'; then
  echo "UWAGA: kwota powyżej 15 000 zł - płatność na rachunek spoza listy: brak kosztu podatkowego i solidarna odpowiedzialność za VAT, chyba że ZAW-NR do urzędu skarbowego w 7 dni od zlecenia przelewu."
fi
exit 1

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `biala-lista-vat` · danaco-id-0094 · plik `scripts/przed-przelewem.sh`
