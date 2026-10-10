#!/usr/bin/env python3
# skill: tone-render
# danaco-id: danaco-id-0534
# program: tone-render
# plik: scripts/kontrola-wav.py
"""Kontrola krótkiego dźwięku WAV (16 albo 24 bity): obcięte próbki, największy skok między próbkami, cisza na końcu.

Użycie: kontrola-wav.py PLIK.wav [...]
Progi: obciete=0; max_skok < 0,3 (wyżej słychać kliknięcie); cisza_na_koncu 0,05–0,2 s (0,00 = ucięty ogon).
Czyta pierwszy kanał; działa na systemowym python3 bez dodatkowych pakietów.
"""
import sys
import wave

PROG_CISZY = 1e-4
PROG_OBCIECIA = 0.9999


def probki(sciezka):
    with wave.open(sciezka) as w:
        kanaly, szer, czest = w.getnchannels(), w.getsampwidth(), w.getframerate()
        dane = w.readframes(w.getnframes())
    if szer not in (2, 3):
        raise SystemExit(f"{sciezka}: obsługiwane są tylko WAV 16 i 24 bity (jest {8 * szer})")
    skala = float(2 ** (8 * szer - 1) - 1)
    krok = szer * kanaly
    wynik = [int.from_bytes(dane[i:i + szer], "little", signed=True) / skala
             for i in range(0, len(dane) - krok + 1, krok)]
    return wynik, czest


def main():
    for sciezka in sys.argv[1:]:
        x, czest = probki(sciezka)
        obciete = sum(1 for v in x if abs(v) >= PROG_OBCIECIA)
        skok = max((abs(b - a) for a, b in zip(x, x[1:])), default=0.0)
        glosne = [i for i, v in enumerate(x) if abs(v) > PROG_CISZY]
        cisza = (len(x) - glosne[-1]) / czest if glosne else 0.0
        print(f"{sciezka}: obciete={obciete} max_skok={skok:.3f} cisza_na_koncu={cisza:.2f}s")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tone-render` · danaco-id-0534 · plik `scripts/kontrola-wav.py`
