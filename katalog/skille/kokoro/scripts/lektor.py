# skill: kokoro
# danaco-id: danaco-id-0502
# program: kokoro
# plik: scripts/lektor.py
"""Lektor z pliku tekstowego przez API Kokoro: akapity z pauzami, opcjonalnie napisy SRT z czasów słów.

Użycie (Python środowiska głosu): /danaco-nexus/danaco-programs/dzwiek/glos/srodowisko/bin/python lektor.py
  TEKST.txt WYJŚCIE.wav [--glos af_heart] [--jezyk a] [--tempo 1.0] [--pauza 0.4] [--srt NAPISY.srt] [--slow 6]
Akapity rozdziela pusty wiersz; model ładuje się raz, więc wiele akapitów to jeden proces.
"""

import argparse
import time

import numpy as np
import soundfile as sf
from kokoro import KPipeline

CZESTOTLIWOSC = 24000

parser = argparse.ArgumentParser()
parser.add_argument("tekst")
parser.add_argument("wyjscie")
parser.add_argument("--glos", default="af_heart")
parser.add_argument("--jezyk", help="kod języka (a, b, e, f, h, i, j, p, z); domyślnie pierwsza litera głosu")
parser.add_argument("--tempo", type=float, default=1.0)
parser.add_argument("--pauza", type=float, default=0.4, help="sekundy ciszy po akapicie")
parser.add_argument("--srt", help="plik napisów SRT z czasów słów")
parser.add_argument("--slow", type=int, default=6, help="najwyżej tyle słów w jednym napisie")
arg = parser.parse_args()


def czas(sekundy):
    godz, reszta = divmod(sekundy, 3600)
    minuty, reszta = divmod(reszta, 60)
    return f"{int(godz):02d}:{int(minuty):02d}:{int(reszta):02d},{int(round((reszta - int(reszta)) * 1000)):03d}"


start = time.monotonic()
potok = KPipeline(lang_code=arg.jezyk or arg.glos[0], repo_id="hexgrad/Kokoro-82M")
czesci, napisy, przesuniecie = [], [], 0.0
for wynik in potok(open(arg.tekst, encoding="utf-8").read(), voice=arg.glos, speed=arg.tempo, split_pattern=r"\n\s*\n"):
    dzwiek = wynik.audio.numpy()
    slowa = [t for t in (wynik.tokens or []) if t.start_ts is not None and t.text.strip() not in ".,!?;:"]
    for i in range(0, len(slowa), arg.slow):
        grupa = slowa[i : i + arg.slow]
        poczatek, koniec = przesuniecie + grupa[0].start_ts, przesuniecie + grupa[-1].end_ts
        napisy.append(f"{len(napisy) + 1}\n{czas(poczatek)} --> {czas(koniec)}\n{' '.join(t.text for t in grupa)}\n")
    cisza = np.zeros(int(CZESTOTLIWOSC * arg.pauza), dtype=np.float32)
    czesci += [dzwiek, cisza]
    przesuniecie += (len(dzwiek) + len(cisza)) / CZESTOTLIWOSC

sf.write(arg.wyjscie, np.concatenate(czesci), CZESTOTLIWOSC)
if arg.srt:
    open(arg.srt, "w", encoding="utf-8").write("\n".join(napisy))
print(f"zapisano {arg.wyjscie}: {przesuniecie:.2f} s dźwięku, akapity {len(czesci) // 2}, napisy {len(napisy)}, czas {time.monotonic() - start:.1f} s")
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kokoro` · danaco-id-0502 · plik `scripts/lektor.py`
