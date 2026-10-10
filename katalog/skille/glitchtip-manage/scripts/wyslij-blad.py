# skill: glitchtip-manage
# danaco-id: danaco-id-0271
# program: glitchtip-manage
# plik: scripts/wyslij-blad.py
"""Wysyła wyjątek przez SDK Sentry do GlitchTip — próba łańcucha przyjęcia błędu.

Uruchamiaj interpreterem środowiska GlitchTip (ma sentry_sdk):
/danaco-nexus/danaco-programs/aplikacje/glitchtip/srodowisko/bin/python wyslij-blad.py DSN [LICZBA]
"""
import sys

import sentry_sdk


def waliduj_nip(nip):
    raise ValueError(f"Niepoprawny NIP w fakturze FV/1/2026: {nip}")


def main():
    sentry_sdk.init(dsn=sys.argv[1], traces_sample_rate=0)
    liczba = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for _ in range(liczba):
        try:
            waliduj_nip("123")
        except ValueError as blad:
            sentry_sdk.capture_exception(blad)
    sentry_sdk.flush(10)
    print(f"wyslano zdarzen: {liczba}")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `glitchtip-manage` · danaco-id-0271 · plik `scripts/wyslij-blad.py`
