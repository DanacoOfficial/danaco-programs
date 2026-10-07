#!/usr/bin/env python3
"""Analiza surowych metryk k6 (--out csv=plik.csv) w oknach czasowych: tempo żądań, p50/p95, błędy,
pominięte iteracje i VU. Wskazuje „kolano” – pierwsze okno, w którym p95 przekracza próg albo
usługa przestaje nadążać (pominięte iteracje, błędy). Dla testów TYP=przelom/stres/skok.

Użycie: analiza-przelomu.py wyniki/przelom.csv [--okno 5] [--p95 300] [--bledy 0.01]
Kod wyjścia: 0 (kolana nie znaleziono w zakresie testu), 1 (znaleziono – wypisuje tempo graniczne).
"""
import argparse, csv, collections, math, sys


def kwantyl(xs, q):
    if not xs:
        return float("nan")
    xs = sorted(xs)
    k = (len(xs) - 1) * q
    f, c = math.floor(k), math.ceil(k)
    return xs[f] if f == c else xs[f] + (xs[c] - xs[f]) * (k - f)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("csv"); a.add_argument("--okno", type=int, default=5)
    a.add_argument("--p95", type=float, default=300); a.add_argument("--bledy", type=float, default=0.01)
    o = a.parse_args()
    czasy = collections.defaultdict(list); zad = collections.Counter(); bl = collections.Counter()
    pomin = collections.Counter(); vus = collections.defaultdict(int); t0 = None
    with open(o.csv, newline="") as f:
        for w in csv.DictReader(f):
            t = int(w["timestamp"]); t0 = t if t0 is None else min(t0, t)
            okno = t // o.okno
            m = w["metric_name"]
            if m == "http_req_duration":
                czasy[okno].append(float(w["metric_value"]))
            elif m == "http_reqs":
                zad[okno] += 1
            elif m == "http_req_failed" and float(w["metric_value"]) > 0:
                bl[okno] += 1
            elif m == "dropped_iterations":
                pomin[okno] += int(float(w["metric_value"]))
            elif m == "vus":
                vus[okno] = max(vus[okno], int(float(w["metric_value"])))
    if not zad:
        sys.exit("brak metryk http_reqs w pliku – czy to --out csv z k6?")
    start = t0 // o.okno
    print(f"{'od [s]':>6} {'żądań/s':>8} {'pominięte/s':>11} {'błędy %':>7} {'p50 ms':>8} {'p95 ms':>8} {'VU':>5}")
    kolano = None
    for okno in sorted(zad):
        n = zad[okno]; rps = n / o.okno; p95 = kwantyl(czasy[okno], 0.95)
        err = bl[okno] / n if n else 0; drop = pomin[okno] / o.okno
        znak = ""
        if kolano is None and (p95 > o.p95 or err > o.bledy or drop > 0.01 * max(rps, 1)):
            kolano = (okno, rps, p95, err, drop); znak = "  ← KOLANO"
        print(f"{(okno - start) * o.okno:>6} {rps:>8.1f} {drop:>11.1f} {err * 100:>7.2f} "
              f"{kwantyl(czasy[okno], 0.5):>8.1f} {p95:>8.1f} {vus[okno]:>5}{znak}")
    if kolano:
        okno, rps, p95, err, drop = kolano
        przed = [zad[k] / o.okno for k in sorted(zad) if k < okno]
        print(f"\nKOLANO po {(okno - start) * o.okno} s: osiągnięte {rps:.0f} żądań/s, p95 {p95:.0f} ms, "
              f"błędy {err * 100:.2f} %, pominięte {drop:.0f}/s. Ostatnie zdrowe okno: "
              f"{przed[-1]:.0f} żądań/s." if przed else "")
        print("Bezpieczna pojemność robocza ≈ 70–80 % tempa ostatniego zdrowego okna.")
        sys.exit(1)
    print("\nKolana nie znaleziono – zwiększ RPS testu.")


if __name__ == "__main__":
    main()
