#!/usr/bin/env python3
"""Minimalizacja wejścia wywołującego błąd (delta debugging, ddmin, Zeller 2002).

Użycie:
  python3 minimalizuj.py WEJŚCIE WYJŚCIE -- polecenie {} [args…]
      {} zostaje zastąpione ścieżką pliku kandydata. Błąd „jest”, gdy polecenie kończy się kodem ≠ 0
      (albo zgodnie z --kod N / --tekst "fragment wyjścia" – zawęża do TEGO SAMEGO błędu, a nie
      dowolnej porażki, np. błędu składni zamiast pierwotnego wyjątku).
  --jednostka wiersze|znaki   (domyślnie wiersze; po wierszach warto przejść na znaki)
Wynik: najmniejszy (1-minimalny) plik, dla którego błąd nadal występuje + statystyka.
"""
import argparse
import os
import subprocess
import sys
import tempfile

ap = argparse.ArgumentParser()
ap.add_argument("wejscie")
ap.add_argument("wyjscie")
ap.add_argument("--jednostka", choices=["wiersze", "znaki"], default="wiersze")
ap.add_argument("--kod", type=int, help="oczekiwany kod wyjścia błędu")
ap.add_argument("--tekst", help="fragment stdout/stderr, który musi wystąpić")
ap.add_argument("--limit", type=float, default=30, help="limit czasu jednego uruchomienia (s)")
if "--" not in sys.argv:
    sys.exit("Podaj polecenie po „--”, np.: minimalizuj.py wej.txt min.txt --tekst Błąd -- python3 prog.py {}")
k = sys.argv.index("--")
a = ap.parse_args(sys.argv[1:k])
pol = sys.argv[k + 1:]
dane = open(a.wejscie, encoding="utf-8", errors="surrogateescape").read()
czesci = dane.splitlines(keepends=True) if a.jednostka == "wiersze" else list(dane)
tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
proby = 0
pamiec = {}


def blad(cz):
    global proby
    klucz = "".join(cz)
    if klucz in pamiec:
        return pamiec[klucz]
    proby += 1
    p = os.path.join(tmp, "kandydat" + os.path.splitext(a.wejscie)[1])
    open(p, "w", encoding="utf-8", errors="surrogateescape").write(klucz)
    try:
        r = subprocess.run([x.replace("{}", p) for x in pol], capture_output=True, text=True, timeout=a.limit)
        jest = r.returncode != 0
        if a.kod is not None:
            jest = r.returncode == a.kod
        if a.tekst is not None:
            jest = jest and a.tekst in (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        jest = False
    pamiec[klucz] = jest
    return jest


if not blad(czesci):
    sys.exit("Błąd nie występuje dla pełnego wejścia – sprawdź polecenie i warunek (--kod/--tekst).")
n = 2
while len(czesci) >= 2:
    kawal = max(1, len(czesci) // n)
    podzial = [czesci[i:i + kawal] for i in range(0, len(czesci), kawal)]
    zmiana = False
    for i, pd in enumerate(podzial):            # 1) czy sam fragment wystarcza?
        if blad(pd):
            czesci, n, zmiana = pd, 2, True
            break
    if not zmiana:
        for i in range(len(podzial)):           # 2) czy dopełnienie (bez fragmentu) wystarcza?
            dop = [x for j, pd in enumerate(podzial) if j != i for x in pd]
            if blad(dop):
                czesci, n, zmiana = dop, max(n - 1, 2), True
                break
    if not zmiana:
        if n >= len(czesci):
            break
        n = min(len(czesci), 2 * n)
open(a.wyjscie, "w", encoding="utf-8", errors="surrogateescape").write("".join(czesci))
przed = len(dane.splitlines()) if a.jednostka == "wiersze" else len(dane)
print(f"{a.jednostka}: {przed} → {len(czesci)}, uruchomień testu: {proby}; wynik: {a.wyjscie}")
subprocess.run(["rm", "-r", tmp])
