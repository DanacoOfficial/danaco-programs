"""wer.py WZORZEC.txt TRANSKRYPCJA.txt - WER (błędy słów) po normalizacji: małe litery, bez interpunkcji."""
import re, sys
def slowa(f): return re.findall(r"\w+", open(f, encoding='utf-8').read().lower())
r, h = slowa(sys.argv[1]), slowa(sys.argv[2])
d = list(range(len(h) + 1))
for i in range(1, len(r) + 1):
    p, d[0] = d[0], i
    for j in range(1, len(h) + 1):
        p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
print(f"WER {100 * d[-1] / len(r):.1f}% ({d[-1]} błędów / {len(r)} słów)")
