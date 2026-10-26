# skill: opentelemetry-instrument
# danaco-id: danaco-id-0315
# program: opentelemetry-instrument
# plik: scripts/skrypt-probny.py
print("hej")
try:
    from opentelemetry import trace
except ImportError:
    print("brak opentelemetry")
else:
    print(type(trace.get_tracer_provider()).__name__)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `opentelemetry-instrument` · danaco-id-0315 · plik `scripts/skrypt-probny.py`
