#!/usr/bin/env python3
"""Buduje minimalny slad OTLP w formacie JSON (bez potrzeby biblioteki
OpenTelemetry SDK) i wypisuje go na stdout - do wyslania przez:
  python3 wyslij-span-jaeger.py > span.json
  curl -X POST http://127.0.0.1:4318/v1/traces -H "Content-Type: application/json" -d @span.json
Jaeger (tryb all-in-one, `jaeger` bez argumentow) nasluchuje OTLP/HTTP na porcie 4318.
"""
import json
import secrets
import time

now = time.time_ns()
trace_id = secrets.token_hex(16)  # 32 znaki hex wymagane przez OTLP
span_id = secrets.token_hex(8)  # 16 znakow hex wymagane przez OTLP

payload = {
    "resourceSpans": [{
        "resource": {"attributes": [
            {"key": "service.name", "value": {"stringValue": "nexus-faktury-test"}}
        ]},
        "scopeSpans": [{
            "scope": {"name": "nexus-manual-test"},
            "spans": [{
                "traceId": trace_id,
                "spanId": span_id,
                "name": "wystaw-fakture-nexus",
                "kind": 1,
                "startTimeUnixNano": str(now),
                "endTimeUnixNano": str(now + 5_000_000),
            }]
        }]
    }]
}
print(json.dumps(payload))
