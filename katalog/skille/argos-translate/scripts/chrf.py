# skill: argos-translate
# danaco-id: danaco-id-0374
# program: argos-translate
# plik: scripts/chrf.py
import sys
from collections import Counter

MAKSYMALNY_RZAD_NGRAMU = 6
BETA = 2


def ngramy(tekst, rzad):
    bez_spacji = tekst.replace(" ", "")
    return Counter(bez_spacji[i:i + rzad] for i in range(len(bez_spacji) - rzad + 1))


def chrf(hipotezy, wzorce):
    suma_precyzji = 0.0
    suma_pelnosci = 0.0
    uzyte_rzedy = 0
    for rzad in range(1, MAKSYMALNY_RZAD_NGRAMU + 1):
        trafione = z_hipotez = z_wzorcow = 0
        for hipoteza, wzorzec in zip(hipotezy, wzorce):
            ngramy_hipotezy = ngramy(hipoteza, rzad)
            ngramy_wzorca = ngramy(wzorzec, rzad)
            trafione += sum((ngramy_hipotezy & ngramy_wzorca).values())
            z_hipotez += sum(ngramy_hipotezy.values())
            z_wzorcow += sum(ngramy_wzorca.values())
        if z_hipotez and z_wzorcow:
            suma_precyzji += trafione / z_hipotez
            suma_pelnosci += trafione / z_wzorcow
            uzyte_rzedy += 1
    if uzyte_rzedy == 0:
        return 0.0
    precyzja = suma_precyzji / uzyte_rzedy
    pelnosc = suma_pelnosci / uzyte_rzedy
    if precyzja + pelnosc == 0:
        return 0.0
    return 100 * (1 + BETA ** 2) * precyzja * pelnosc / (BETA ** 2 * precyzja + pelnosc)


def wczytaj_wiersze(sciezka):
    with open(sciezka, encoding="utf-8") as plik:
        return [wiersz.strip() for wiersz in plik]


if len(sys.argv) != 3:
    sys.exit("użycie: chrf.py TLUMACZENIE WZORZEC (chrF2 dla całego zbioru, jedno zdanie w wierszu)")

hipotezy = wczytaj_wiersze(sys.argv[1])
wzorce = wczytaj_wiersze(sys.argv[2])
if len(hipotezy) != len(wzorce):
    sys.exit(f"różna liczba wierszy: {len(hipotezy)} i {len(wzorce)}")

print(f"{chrf(hipotezy, wzorce):.1f}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `argos-translate` · danaco-id-0374 · plik `scripts/chrf.py`
