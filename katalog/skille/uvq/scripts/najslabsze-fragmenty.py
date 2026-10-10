#!/usr/bin/env python3
# skill: uvq
# danaco-id: danaco-id-1262
# program: uvq
# plik: scripts/najslabsze-fragmenty.py
"""Wskazuje najsłabsze miejsca filmu na podstawie wyniku `uvq --output_all_stats`.

Użycie: uvq film.mp4 --fps 2 --output_all_stats | najslabsze-fragmenty.py --fps-zrodla 25 [--prog 3.0]

Czyta JSON UVQ 1.5 ze standardowego wejścia (pomija wiersze, które nie są JSON),
zamienia indeksy klatek na czas i wypisuje próbki poniżej progu, od najgorszej.
Bez --prog wypisuje trzy najsłabsze próbki.
"""
import argparse
import json
import sys


def wczytaj_wynik(strumien):
    for wiersz in strumien:
        wiersz = wiersz.strip()
        if wiersz.startswith("{"):
            return json.loads(wiersz)
    raise SystemExit("brak wyniku JSON na wejściu; uruchom uvq z --output_all_stats")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fps-zrodla", type=float, required=True, help="klatkaż filmu (ffprobe r_frame_rate)")
    parser.add_argument("--prog", type=float, help="wypisz próbki z oceną poniżej tej wartości")
    args = parser.parse_args()

    wynik = wczytaj_wynik(sys.stdin)
    if "per_frame_scores" not in wynik:
        raise SystemExit("wynik nie zawiera per_frame_scores; ten skrypt obsługuje UVQ 1.5")
    probki = sorted(zip(wynik["per_frame_scores"], wynik["frame_indices"]))
    if args.prog is not None:
        probki = [p for p in probki if p[0] < args.prog]
    else:
        probki = probki[:3]

    print(f"ocena_filmu {wynik['uvq1p5_score']:.3f}")
    for ocena, klatka in probki:
        sekunda = klatka / args.fps_zrodla
        print(f"{sekunda:8.2f} s  klatka {klatka:6d}  ocena {ocena:.3f}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `uvq` · danaco-id-1262 · plik `scripts/najslabsze-fragmenty.py`
