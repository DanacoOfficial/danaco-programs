# skill: hypothesis
# danaco-id: danaco-id-1026
# program: hypothesis
# plik: assets/conftest.py
# Profile ustawień Hypothesis dla projektu: wybór przez --hypothesis-profile=NAZWA albo zmienną HYPOTHESIS_PROFILE.
import os

from hypothesis import HealthCheck, settings

settings.register_profile("dev", max_examples=100)
settings.register_profile("szybki", max_examples=20, deadline=None, suppress_health_check=[HealthCheck.too_slow])
settings.register_profile("ci", max_examples=500, derandomize=True, deadline=None, print_blob=True)
settings.register_profile("noc", max_examples=5000, deadline=None)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "dev"))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hypothesis` · danaco-id-1026 · plik `assets/conftest.py`
