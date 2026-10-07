# Usuwa miękkie dywizy (U+00AD) z adresów WWW, e-maili i nazw zastrzeżonych po dziel-wyrazy.
import re, sys
NAZWY = ["Danaco", "Nexus"]                       # marki i nazwy własne, których nie dzielimy
t = open(sys.argv[1], encoding="utf-8").read()
czysc = lambda m: m.group(0).replace("­", "").replace("\u200b", "")
t = re.sub(r"(https?://|www\.)[^\s<\"]+", czysc, t)
t = re.sub(r"[\w.­+-]+@[\w­.-]+", czysc, t)
for n in NAZWY:
    t = re.sub("­?".join(map(re.escape, n)), n, t)
sys.stdout.write(t)
