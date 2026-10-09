"""napraw_czasy.py WE.srt WY.srt - minimalny czas planszy 1 s i przerwa ≥ 80 ms bez nakładania (biblioteka srt).
Uruchamiaj interpreterem środowiska z biblioteką srt: /danaco-nexus/danaco-programs/wideo/manim/srodowisko/bin/python."""
import srt, sys, datetime as dt
s = list(srt.parse(open(sys.argv[1], encoding='utf-8').read()))
G, MIN = dt.timedelta(milliseconds=80), dt.timedelta(seconds=1)
for a, b in zip(s, s[1:] + [None]):
    if a.end - a.start < MIN: a.end = a.start + MIN                 # minimalny czas planszy
    if b and a.end > b.start - G: a.end = b.start - G              # przerwa ≥ 80 ms, bez nakładania
open(sys.argv[2], 'w', encoding='utf-8').write(srt.compose(s))
