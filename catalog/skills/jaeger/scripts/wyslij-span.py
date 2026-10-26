#!/usr/bin/env python3
# skill: jaeger
# danaco-id: danaco-id-0287
# program: jaeger
# plik: scripts/wyslij-span.py
"""Wysyła jeden span OTLP/JSON do odbiornika OTLP HTTP bez SDK OpenTelemetry.

Użycie: wyslij-span.py ADRES_OTLP_HTTP USŁUGA NAZWA_SPANU [CZAS_MS]
Wypisuje kod HTTP i trace_id; kod wyjścia 1 przy odpowiedzi innej niż 200.
"""
import json
import secrets
import sys
import time
import urllib.request

adres, usluga, nazwa = sys.argv[1:4]
czas_ms = int(sys.argv[4]) if len(sys.argv) > 4 else 5
teraz = time.time_ns()
trace_id = secrets.token_hex(16)
dane = {"resourceSpans": [{
    "resource": {"attributes": [{"key": "service.name", "value": {"stringValue": usluga}}]},
    "scopeSpans": [{"scope": {"name": "wyslij-span"}, "spans": [{
        "traceId": trace_id, "spanId": secrets.token_hex(8), "name": nazwa, "kind": 2,
        "startTimeUnixNano": str(teraz), "endTimeUnixNano": str(teraz + czas_ms * 1_000_000)}]}]}]}
zadanie = urllib.request.Request(f"{adres}/v1/traces", data=json.dumps(dane).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(zadanie, timeout=10) as odp:
    print(f"kod={odp.status} trace_id={trace_id}")
    sys.exit(0 if odp.status == 200 else 1)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `jaeger` · danaco-id-0287 · plik `scripts/wyslij-span.py`
