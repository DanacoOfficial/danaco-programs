# chrF2 (Popović 2015): F-beta (beta=2) z n-gramów znakowych 1..6, bez spacji; wynik 0–100 na korpusie.
import sys
from collections import Counter
def ngramy(s, n):
    s = s.replace(" ", "")
    return Counter(s[i:i+n] for i in range(len(s)-n+1))
def chrf(hipotezy, wzorce, N=6, beta=2):
    p_sum = r_sum = 0.0; k = 0
    for n in range(1, N+1):
        traf = hyp = ref = 0
        for h, r in zip(hipotezy, wzorce):
            H, R = ngramy(h, n), ngramy(r, n)
            traf += sum((H & R).values()); hyp += sum(H.values()); ref += sum(R.values())
        if hyp and ref:
            p_sum += traf / hyp; r_sum += traf / ref; k += 1
    P, R = p_sum / k, r_sum / k
    return 0 if P + R == 0 else 100 * (1 + beta**2) * P * R / (beta**2 * P + R)
h = [l.strip() for l in open(sys.argv[1], encoding="utf-8")]
r = [l.strip() for l in open(sys.argv[2], encoding="utf-8")]
assert len(h) == len(r), (len(h), len(r))
print("%.1f" % chrf(h, r))
