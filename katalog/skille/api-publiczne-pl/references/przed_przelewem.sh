#!/bin/bash
# Bramka przed przelewem B2B: status VAT kontrahenta i obecność rachunku na białej liście.
# Użycie: bash przed_przelewem.sh NIP NRB KWOTA_PLN [plik_dziennika.csv]
# Kod wyjścia: 0 = można płacić; 1 = rachunek spoza listy lub podatnik nie jest czynny (decyzja człowieka).
NIP="$1"; NRB="${2// /}"; KWOTA="$3"; DZIENNIK="${4:-kontrole-bialej-listy.csv}"
WYNIK=$(timeout 30 biala-lista-vat sprawdz "$NIP" "$NRB" 2>/dev/null | sed -n '/^{/,$p')
NA_LISCIE=$(printf '%s' "$WYNIK" | python3 -c "import json,sys; print(json.load(sys.stdin)['result']['accountAssigned'])" 2>/dev/null)
REQ=$(printf '%s' "$WYNIK" | python3 -c "import json,sys; print(json.load(sys.stdin)['result']['requestId'])" 2>/dev/null)
STATUS=$(timeout 30 biala-lista-vat nip "$NIP" 2>/dev/null | python3 -c "import json,sys; s=json.load(sys.stdin)['result']['subject']; print(s['statusVat'] if s else 'BRAK')" 2>/dev/null)
echo "$(date -Iseconds);$NIP;${NRB:0:4}…${NRB: -4};$KWOTA;$STATUS;$NA_LISCIE;$REQ" >> "$DZIENNIK"
echo "NIP $NIP: status VAT $STATUS, rachunek na liście: ${NA_LISCIE:-błąd zapytania}, requestId: ${REQ:-—}"
[ "$NA_LISCIE" = "TAK" ] && [ "$STATUS" = "Czynny" ] && exit 0
if python3 -c "import sys; sys.exit(0 if float('$KWOTA'.replace(',','.')) > 15000 else 1)"; then
  echo "UWAGA: kwota > 15 000 zł – płatność na rachunek spoza listy: brak kosztu podatkowego i solidarna odpowiedzialność za VAT, chyba że ZAW-NR do urzędu skarbowego w 7 dni od zlecenia przelewu."
fi
exit 1
