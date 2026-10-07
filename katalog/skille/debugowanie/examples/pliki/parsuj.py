import sys
rabat = 0
suma = 0.0
for nr, w in enumerate(open(sys.argv[1], encoding="utf-8"), 1):
    k, _, v = w.strip().partition(";")
    if k == "rabat":
        rabat = int(v)
    elif k == "ilosc":
        cena = 100 * (100 - rabat) / 100
        suma += cena / int(v) if rabat == 100 else cena * int(v)   # błąd: dzielenie przy rabacie 100%
print(round(suma, 2))
