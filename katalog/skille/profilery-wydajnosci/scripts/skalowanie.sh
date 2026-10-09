#!/usr/bin/env bash
# Jak czas rośnie z rozmiarem danych? Pomiar dla kilku N (zmienna środowiska N) i dopasowanie
# wykładnika k w t ≈ c·N^k (regresja log-log): k≈1 liniowo, k≈2 kwadratowo (pętla w pętli,
# `in` na liście, składanie tekstu), k<1 – dominuje stały narzut (start interpretera).
# Użycie: skalowanie.sh "polecenie" "1000 2000 4000 8000" [PRZEBIEGI=3]
#   Polecenie czyta rozmiar z $N. Czas = minimum z przebiegów (najmniej zaszumione).
set -uo pipefail; export LC_ALL=C
CMD=${1:?polecenie}; ROZM=${2:?rozmiary}; R=${3:-3}
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/konta/$USER/tmp}/skal.XXXX")
for n in $ROZM; do
  N=$n hyperfine -N --runs "$R" --export-json "$T/$n.json" "N=$n $CMD" >/dev/null 2>&1 \
   || hyperfine --runs "$R" --export-json "$T/$n.json" "N=$n $CMD" >/dev/null 2>&1
done
python3 - "$T" $ROZM <<'PY'
import json, math, sys
k, rozm = sys.argv[1], [int(x) for x in sys.argv[2:]]
pkt = [(n, json.load(open(f"{k}/{n}.json"))["results"][0]["min"]) for n in rozm]
for n, t in pkt: print(f"N={n:>9}: {t*1000:9.1f} ms")
xs = [math.log(n) for n, _ in pkt]; ys = [math.log(t) for _, t in pkt]
mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
b = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
# wykładnik z dwóch największych N (mniej zaburzony narzutem startu)
b2 = (ys[-1]-ys[-2])/(xs[-1]-xs[-2])
opis = lambda e: "≈ stały/narzut" if e < 0.5 else "≈ liniowy" if e < 1.3 else "≈ n·log n lub lekko ponad liniowy" if e < 1.7 else "≈ KWADRATOWY" if e < 2.5 else "≈ sześcienny lub gorszy"
print(f"wykładnik (wszystkie punkty): {b:.2f} {opis(b)}; z dwóch największych N: {b2:.2f} {opis(b2)}")
n, t = pkt[-1]
print(f"prognoza dla 10×N ({10*n}): ~{t*10**b2:.1f} s")
PY
rm -r "$T" >/dev/null 2>&1
