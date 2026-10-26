#!/usr/bin/env bash
# skill: c2patool · danaco-id: danaco-id-0950 · program: c2patool · plik: scripts/manifest.sh
# Wypisuje manifest C2PA (JSON) z jedną akcją, podpisywany plikami cert.pem i klucz.pem z bieżącego katalogu.
# Użycie: manifest.sh TYTUŁ TYP_MIME AKCJA [DIGITAL_SOURCE_TYPE] > manifest.json
# Przykład: manifest.sh grafika.jpg image/jpeg c2pa.created trainedAlgorithmicMedia > m1.json
set -eo pipefail
if [ $# -lt 3 ]; then
  echo "użycie: manifest.sh TYTUŁ TYP_MIME AKCJA [DIGITAL_SOURCE_TYPE]" >&2
  exit 2
fi
tytul=$1 format=$2 akcja=$3 zrodlo=${4:-}
if [ -n "$zrodlo" ]; then
  akcja_json="{\"action\": \"$akcja\", \"digitalSourceType\": \"http://cv.iptc.org/newscodes/digitalsourcetype/$zrodlo\"}"
else
  akcja_json="{\"action\": \"$akcja\"}"
fi
cat <<JSON
{"claim_generator": "danaco-nexus/1.0", "title": "$tytul", "format": "$format",
 "alg": "es256", "sign_cert": "cert.pem", "private_key": "klucz.pem",
 "assertions": [{"label": "c2pa.actions", "data": {"actions": [$akcja_json]}}]}
JSON
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `c2patool` · danaco-id-0950 · plik `scripts/manifest.sh`
