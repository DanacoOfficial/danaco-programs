#!/usr/bin/env python3
# skill: whisperx
# danaco-id: danaco-id-0535
# program: whisperx
# plik: scripts/srt_ze_slow.py
"""srt_ze_slow.py WYNIK.json [WYJ.srt] [--znaki 42] [--linie 2] [--max-s 7] [--cps 17]

Buduje napisy SRT z czasów słów whisperx (JSON z wyrównaniem, bez --no_align) według norm
czytelności: do 42 znaków w linii, do 2 linii, do 7 s na planszę, prędkość czytania ≤ 17 znaków/s;
łamie najchętniej po kropce/pytajniku, potem po przecinku, nie zostawia „sierot” (a, i, w, z…) na
końcu linii. Plansza nie przechodzi przez zmianę mówcy. Wypisuje statystykę kontrolną.
"""
import argparse, json, sys

p = argparse.ArgumentParser(); p.add_argument('json'); p.add_argument('wyj', nargs='?')
p.add_argument('--znaki', type=int, default=42); p.add_argument('--linie', type=int, default=2)
p.add_argument('--max-s', type=float, default=7.0); p.add_argument('--cps', type=float, default=17.0)
a = p.parse_args()
SIEROTY = {'a', 'i', 'o', 'u', 'w', 'z', 'że', 'na', 'do', 'od', 'ze', 'we', 'się', 'nie'}
d = json.load(open(a.json, encoding='utf-8'))
slowa = []
for s in d['segments']:
    for w in s.get('words', []):
        if 'start' in w:
            slowa.append(dict(t=w['word'].strip(), s=w['start'], e=w['end'], m=w.get('speaker', s.get('speaker'))))
if not slowa:
    sys.exit('brak czasów słów - uruchom whisperx bez --no_align')
maks = a.znaki * a.linie

def zlam(tekst):
    """dzieli tekst na linie <= znaki, równoważąc długości"""
    if len(tekst) <= a.znaki: return [tekst]
    w = tekst.split(); best = None
    for i in range(1, len(w)):
        l1, l2 = ' '.join(w[:i]), ' '.join(w[i:])
        if len(l1) > a.znaki or len(l2) > a.znaki: continue
        kara = abs(len(l1) - len(l2)) + (100 if w[i - 1].lower() in SIEROTY else 0) - (15 if w[i - 1][-1] in ',;:' else 0)
        if best is None or kara < best[0]: best = (kara, [l1, l2])
    return best[1] if best else None

def miesci(tekst):
    return len(tekst) <= a.znaki or (a.linie > 1 and zlam(tekst) is not None)

plansze, biez = [], []
def zamknij():
    if biez: plansze.append(biez.copy()); biez.clear()
for w in slowa:
    if biez:
        tekst = ' '.join(x['t'] for x in biez + [w]); dl = w['e'] - biez[0]['s']
        if not miesci(tekst) or dl > a.max_s or w['m'] != biez[0]['m']:
            # cofnij się do ostatniej interpunkcji w bieżącej planszy, jeśli jest w drugiej połowie
            cut = max((i for i, x in enumerate(biez) if x['t'][-1] in '.?!,;:'), default=None)
            if cut is not None and cut >= len(biez) // 2 and cut < len(biez) - 1:
                reszta = biez[cut + 1:]; del biez[cut + 1:]; zamknij(); biez.extend(reszta)
            else:
                zamknij()
    biez.append(w)
    if w['t'][-1] in '.?!' and len(' '.join(x['t'] for x in biez)) > maks * 0.5:
        zamknij()
zamknij()

def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
out, za_szybko = [], 0
for i, pl in enumerate(plansze):
    s, e = pl[0]['s'], pl[-1]['e']
    tekst = ' '.join(x['t'] for x in pl)
    nast = plansze[i + 1][0]['s'] if i + 1 < len(plansze) else e + 2
    e = min(max(e, s + len(tekst) / a.cps, s + 1.0), nast - 0.08)     # wydłuż do prędkości czytania; przerwa ≥ 2 klatki (80 ms)
    if len(tekst) / (e - s) > a.cps + 0.5: za_szybko += 1
    out.append(f"{i + 1}\n{ts(s)} --> {ts(e)}\n" + '\n'.join(zlam(tekst) or [tekst]) + "\n")
srt = '\n'.join(out)
if a.wyj: open(a.wyj, 'w', encoding='utf-8').write(srt)
else: print(srt)
dl = [len(l) for b in out for l in b.split('\n')[2:] if l]
print(f"plansz {len(out)}, najdłuższa linia {max(dl)} zn, za szybkich (> {a.cps} zn/s) {za_szybko}", file=sys.stderr)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `whisperx` · danaco-id-0535 · plik `scripts/srt_ze_slow.py`
