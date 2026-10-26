#!/usr/bin/env python3
# skill: piper
# danaco-id: danaco-id-0518
# program: piper
# plik: scripts/srt-z-wsadu.py
"""Napisy SRT i jeden plik lektora z wsadu piper --json-input (zdanie = plansza).

Użycie: python3 srt-z-wsadu.py zdania.jsonl lektor.wav > lektor.srt
Każdy wiersz JSONL ma pola text i output_file (pliki WAV już wygenerowane przez piper).
Czasy plansz wynikają z rzeczywistej długości każdego pliku, więc napisy się nie rozjeżdżają.
"""
import json
import sys
import wave


def znacznik(sekundy):
    ms = int(round(sekundy * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: python3 srt-z-wsadu.py zdania.jsonl lektor.wav > lektor.srt")
    wpisy = [json.loads(w) for w in open(sys.argv[1], encoding="utf-8") if w.strip()]
    poczatek = 0.0
    with wave.open(sys.argv[2], "wb") as wynik:
        for nr, wpis in enumerate(wpisy, 1):
            with wave.open(wpis["output_file"], "rb") as fragment:
                if nr == 1:
                    wynik.setparams(fragment.getparams())
                ramki = fragment.readframes(fragment.getnframes())
                dlugosc = fragment.getnframes() / fragment.getframerate()
            wynik.writeframes(ramki)
            print(f"{nr}\n{znacznik(poczatek)} --> {znacznik(poczatek + dlugosc)}\n{wpis['text']}\n")
            poczatek += dlugosc


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `piper` · danaco-id-0518 · plik `scripts/srt-z-wsadu.py`
