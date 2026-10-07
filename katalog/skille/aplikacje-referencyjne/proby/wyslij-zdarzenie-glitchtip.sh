#!/bin/bash
# Wysyla zdarzenie w formacie Sentry (endpoint "store") do lokalnej instancji GlitchTip -
# sprawdzenie przyjmowania bledow bez SDK. Uzycie:
#   wyslij-zdarzenie-glitchtip.sh HOST:PORT ID_PROJEKTU KLUCZ_PUBLICZNY_DSN
# (ID i klucz wypisuje: glitchtip-manage shell < utworz-projekt-glitchtip.py)
set -e
HOST="${1:?podaj HOST:PORT}"; PROJEKT="${2:?podaj ID projektu}"; KLUCZ="${3:?podaj klucz publiczny DSN}"
PLIK="${TMPDIR:-.}/zdarzenie-glitchtip.json"
python3 - > "$PLIK" <<'PY'
import json, uuid, time
print(json.dumps({"event_id": uuid.uuid4().hex, "timestamp": time.time(), "level": "error",
  "platform": "python", "logger": "faktury",
  "exception": {"values": [{"type": "ValueError", "value": "Niepoprawny NIP w fakturze FV/1/2026",
    "stacktrace": {"frames": [{"filename": "faktury.py", "function": "waliduj_nip", "lineno": 42}]}}]}}))
PY
curl -s -o /dev/null -w "kod /api/${PROJEKT}/store/: %{http_code}\n" \
  "http://${HOST}/api/${PROJEKT}/store/?sentry_key=${KLUCZ}" -H "Content-Type: application/json" -d @"$PLIK"
rm "$PLIK"
