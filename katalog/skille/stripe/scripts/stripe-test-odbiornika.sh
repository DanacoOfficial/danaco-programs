#!/bin/bash
# skill: stripe · danaco-id: danaco-id-1109 · program: stripe · plik: scripts/stripe-test-odbiornika.sh
# Test odbiornika bez konta Stripe: poprawny podpis, duplikat, zmieniona treść, stary znacznik czasu, przeformatowany JSON.
set -eu
adres="${1:?użycie: stripe-test-odbiornika.sh <http://127.0.0.1:PORT/sciezka> [plik-zdarzenia.json]}"
plik="${2:-zdarzenie.json}"
katalog=$(dirname "$0")
: "${STRIPE_WEBHOOK_SECRET:?ustaw STRIPE_WEBHOOK_SECRET}"
if [ ! -f "$plik" ]; then
  printf '%s' '{"id": "evt_test_0001", "type": "checkout.session.completed", "data": {"object": {"id": "cs_test_0001", "payment_status": "paid", "client_reference_id": "ZAM-2026-001", "amount_total": 12900, "currency": "pln"}}}' > "$plik"
fi
wyslij() {
  curl -s -o odpowiedz.txt -w '%{http_code}' -X POST "$adres" -H "Stripe-Signature: $2" \
    -H 'Content-Type: application/json' --data-binary "@$1"
  echo " $(cat odpowiedz.txt)"
}
podpis=$(python3 "$katalog/stripe-odbiornik.py" podpisz "$plik")
echo "poprawny podpis: $(wyslij "$plik" "$podpis")"
echo "to samo zdarzenie drugi raz: $(wyslij "$plik" "$podpis")"
sed 's/12900/1/' "$plik" > zmieniona.json
echo "zmieniona kwota, stary podpis: $(wyslij zmieniona.json "$podpis")"
stary=$(python3 "$katalog/stripe-odbiornik.py" podpisz "$plik" --czas $(( $(date +%s) - 600 )))
echo "znacznik sprzed 10 min: $(wyslij "$plik" "$stary")"
python3 -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1])), indent=2))' "$plik" > przeformatowana.json
echo "przeformatowany JSON: $(wyslij przeformatowana.json "$podpis")"
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
