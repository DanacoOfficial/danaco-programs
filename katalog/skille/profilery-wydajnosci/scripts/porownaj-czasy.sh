#!/usr/bin/env bash
# Rzetelne porównanie czasu „przed” i „po” (optymalizacja, zmiana biblioteki, flaga kompilatora):
# hyperfine z rozgrzewką i wieloma przebiegami, potem przyspieszenie z niepewnością i test istotności
# (Welch t, |t| > 3 ≈ różnica pewna, a nie szum serwera współdzielonego).
# Użycie: porownaj-czasy.sh "polecenie przed" "polecenie po" [PRZEBIEGI=20] [ROZGRZEWKA=3]
#   Polecenia muszą dawać TEN SAM wynik – skrypt porównuje sumy kontrolne wyjścia przed pomiarem.
set -uo pipefail; export LC_ALL=C
A=${1:?przed}; B=${2:?po}; N=${3:-20}; W=${4:-3}
T=$(mktemp -d "${TMPDIR:-/danaco-nexus/danaco-cache/konta/$USER/tmp}/porown.XXXX")
ha=$(bash -c "$A" 2>/dev/null | sha256sum | cut -c1-16); hb=$(bash -c "$B" 2>/dev/null | sha256sum | cut -c1-16)
[ "$ha" = "$hb" ] && echo "wyjście identyczne (sha256 $ha) – porównujemy to samo zadanie" \
                  || echo "UWAGA: wyjścia RÓŻNE ($ha vs $hb) – optymalizacja zmieniła wynik!"
hyperfine -N --warmup "$W" --runs "$N" --export-json "$T/h.json" -n przed "$A" -n po "$B" >/dev/null 2>&1 \
 || hyperfine --warmup "$W" --runs "$N" --export-json "$T/h.json" -n przed "$A" -n po "$B" >/dev/null 2>&1
python3 - "$T/h.json" <<'PY'
import json, math, sys
r = json.load(open(sys.argv[1]))["results"]
a, b = r[0], r[1]
def opis(x): return f"{x['mean']*1000:9.1f} ms ± {x['stddev']*1000:6.1f} (min {x['min']*1000:.1f}, mediana {x['median']*1000:.1f}, n={len(x['times'])})"
print(f"przed: {opis(a)}\npo:    {opis(b)}")
na, nb = len(a["times"]), len(b["times"])
s = a["mean"] / b["mean"]
ds = s * math.sqrt((a["stddev"] / a["mean"]) ** 2 / na + (b["stddev"] / b["mean"]) ** 2 / nb) * 1.96
t = (a["mean"] - b["mean"]) / math.sqrt(a["stddev"] ** 2 / na + b["stddev"] ** 2 / nb + 1e-18)
werdykt = "różnica pewna" if abs(t) > 3 else ("prawdopodobna – więcej przebiegów" if abs(t) > 2 else "NIEROZSTRZYGNIĘTE – w granicach szumu")
print(f"przyspieszenie: {s:.2f}× (95%: {s-ds:.2f}–{s+ds:.2f}×), Welch t = {t:.1f} → {werdykt}")
cv = max(a["stddev"] / a["mean"], b["stddev"] / b["mean"])
if cv > 0.1:
    print(f"UWAGA: rozrzut {cv*100:.0f}% – serwer obciążony; zwiększ PRZEBIEGI lub mierz w spokojniejszej chwili")
PY
rm -r "$T" >/dev/null 2>&1
