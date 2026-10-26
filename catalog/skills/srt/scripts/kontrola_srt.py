#!/usr/bin/env python3
# skill: srt
# danaco-id: danaco-id-1172
# program: srt
# plik: scripts/kontrola_srt.py
"""kontrola_srt.py NAPISY.srt [--znaki 42] [--linie 2] [--cps 17] [--min-s 1] [--max-s 7] [--przerwa 0.08]

Sprawdza plik SRT względem norm czytelności napisów: długość linii, liczba linii, prędkość czytania
(znaki/s), czas planszy, nakładanie się plansz, minimalna przerwa między planszami, puste plansze,
jednoliterowe wyrazy na końcu linii. Kod wyjścia 0 = bez uwag, 1 = są uwagi. Bez zależności (czysty Python).
"""
import argparse, re, sys
p = argparse.ArgumentParser(); p.add_argument('srt'); p.add_argument('--znaki', type=int, default=42)
p.add_argument('--linie', type=int, default=2); p.add_argument('--cps', type=float, default=17)
p.add_argument('--min-s', type=float, default=1.0); p.add_argument('--max-s', type=float, default=7.0)
p.add_argument('--przerwa', type=float, default=0.08); a = p.parse_args()
def t(s): h, m, r = s.strip().replace('.', ',').split(':'); s, ms = r.split(','); return int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000
bloki = [b for b in re.split(r'\n\s*\n', open(a.srt, encoding='utf-8-sig').read().strip()) if b.strip()]
uwagi, pop_e, cps_all = [], None, []
for b in bloki:
    l = b.splitlines(); nr = l[0].strip()
    try: s, e = (t(x) for x in l[1].split('-->'))
    except Exception: uwagi.append(f'{nr}: zły znacznik czasu {l[1]!r}'); continue
    tekst = [re.sub(r'<[^>]+>', '', x) for x in l[2:]]
    dl, zn = e - s, sum(len(x) for x in tekst)
    if not ''.join(tekst).strip(): uwagi.append(f'{nr}: pusta plansza')
    if len(tekst) > a.linie: uwagi.append(f'{nr}: {len(tekst)} linie (> {a.linie})')
    for x in tekst:
        if len(x) > a.znaki: uwagi.append(f'{nr}: linia {len(x)} zn. (> {a.znaki}): {x[:30]}…')
        if re.search(r'(^|\s)[aiouwzAIOUWZ]$', x.rstrip()): uwagi.append(f'{nr}: sierota na końcu linii: …{x[-15:]}')
    if dl <= 0: uwagi.append(f'{nr}: czas ≤ 0')
    else:
        cps = zn / dl; cps_all.append(cps)
        if cps > a.cps: uwagi.append(f'{nr}: {cps:.1f} zn/s (> {a.cps})')
        if dl < a.min_s: uwagi.append(f'{nr}: {dl:.2f} s (< {a.min_s})')
        if dl > a.max_s: uwagi.append(f'{nr}: {dl:.2f} s (> {a.max_s})')
    if pop_e is not None:
        if s < pop_e: uwagi.append(f'{nr}: nakłada się na poprzednią o {pop_e - s:.2f} s')
        elif s - pop_e < a.przerwa - 0.005: uwagi.append(f'{nr}: przerwa {1000*(s-pop_e):.0f} ms (< {1000*a.przerwa:.0f})')
    pop_e = e
print(f'plansz {len(bloki)}, średnio {sum(cps_all)/max(1,len(cps_all)):.1f} zn/s, uwag {len(uwagi)}')
for u in uwagi[:60]: print(' -', u)
sys.exit(1 if uwagi else 0)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `srt` · danaco-id-1172 · plik `scripts/kontrola_srt.py`
