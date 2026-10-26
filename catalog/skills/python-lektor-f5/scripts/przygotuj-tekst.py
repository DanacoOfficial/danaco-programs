# skill: python-lektor-f5
# danaco-id: danaco-id-0523
# program: python-lektor-f5
# plik: scripts/przygotuj-tekst.py
"""Przygotowuje tekst do lektora F5: rozwija liczby, kwoty, telefony, daty i skróty słownie, dzieli na zdania
i łączy zbyt krótkie z sąsiednimi. Wynik: jeden akapit w wierszu (format opcji --plik skryptu lektor_f5.py),
a na stderr lista tokenów, których nie udało się rozwinąć (w tym skrót godz., bo jego forma zależy od przypadku). Użycie: python-lektor-f5 przygotuj-tekst.py WEJSCIE.txt [WYJSCIE.txt]"""
import re
import sys

SKROTY = {
    r"\bul\.": "ulica", r"\btel\.": "telefon", r"\bnr\b\.?": "numer", r"\bnp\.": "na przykład",
    r"\bm\.in\.": "między innymi", r"\bitd\.": "i tak dalej", r"\bitp\.": "i tym podobne",
    r"\btzn\.": "to znaczy", r"\bok\.": "około", r"\bpl\.": "plac",
    r"\bal\.": "aleja", r"\bpt\.": "pod tytułem", r"\bdr\b\.?": "doktor", r"\bprof\.": "profesor",
}
MIESIACE = "stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|listopada|grudnia"
DNI = ["", "pierwszego", "drugiego", "trzeciego", "czwartego", "piątego", "szóstego", "siódmego", "ósmego", "dziewiątego",
       "dziesiątego", "jedenastego", "dwunastego", "trzynastego", "czternastego", "piętnastego", "szesnastego", "siedemnastego",
       "osiemnastego", "dziewiętnastego", "dwudziestego", "dwudziestego pierwszego", "dwudziestego drugiego",
       "dwudziestego trzeciego", "dwudziestego czwartego", "dwudziestego piątego", "dwudziestego szóstego",
       "dwudziestego siódmego", "dwudziestego ósmego", "dwudziestego dziewiątego", "trzydziestego", "trzydziestego pierwszego"]


JEDNOSCI = ["zero", "jeden", "dwa", "trzy", "cztery", "pięć", "sześć", "siedem", "osiem", "dziewięć", "dziesięć", "jedenaście",
            "dwanaście", "trzynaście", "czternaście", "piętnaście", "szesnaście", "siedemnaście", "osiemnaście", "dziewiętnaście"]
DZIESIATKI = ["", "", "dwadzieścia", "trzydzieści", "czterdzieści", "pięćdziesiąt", "sześćdziesiąt", "siedemdziesiąt",
              "osiemdziesiąt", "dziewięćdziesiąt"]
SETKI = ["", "sto", "dwieście", "trzysta", "czterysta", "pięćset", "sześćset", "siedemset", "osiemset", "dziewięćset"]
RZEDY = [("tysiąc", "tysiące", "tysięcy"), ("milion", "miliony", "milionów"), ("miliard", "miliardy", "miliardów")]


def trzycyfrowa(n):
    czesci = [SETKI[n // 100]] if n >= 100 else []
    reszta = n % 100
    if reszta >= 20:
        czesci.append(DZIESIATKI[reszta // 10])
        reszta %= 10
        if reszta:
            czesci.append(JEDNOSCI[reszta])
    elif reszta:
        czesci.append(JEDNOSCI[reszta])
    return " ".join(czesci)


def slownie(n):
    n = int(n)
    if n == 0:
        return "zero"
    czesci = []
    for i in range(len(RZEDY), -1, -1):
        blok = (n // 1000 ** i) % 1000
        if not blok:
            continue
        if i == 0:
            czesci.append(trzycyfrowa(blok))
        else:
            nazwa = forma(blok, *RZEDY[i - 1])
            czesci.append(nazwa if blok == 1 else f"{trzycyfrowa(blok)} {nazwa}")
    return " ".join(czesci)


def forma(n, jeden, dwa, piec):
    n = int(n)
    if n == 1:
        return jeden
    return dwa if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else piec


def kwota(m):
    zl, gr = int(m.group(1).replace(" ", "")), int(m.group(2) or 0)
    tekst = f"{slownie(zl)} {forma(zl, 'złoty', 'złote', 'złotych')}"
    if gr:
        tekst += f" {slownie(gr)} {forma(gr, 'grosz', 'grosze', 'groszy')}"
    return tekst


def telefon(m):
    cyfry = re.sub(r"\D", "", m.group(0))
    grupy = [cyfry[i:i + 3] for i in range(0, len(cyfry), 3)]
    return ", ".join(" ".join(slownie(c) for c in g) for g in grupy)


def przygotuj(tekst):
    for wzor, zamiana in SKROTY.items():
        tekst = re.sub(wzor, zamiana, tekst, flags=re.IGNORECASE)
    tekst = re.sub(rf"\b(\d{{1,2}}) ({MIESIACE})", lambda m: f"{DNI[int(m.group(1))]} {m.group(2)}" if 1 <= int(m.group(1)) <= 31 else m.group(0), tekst)
    tekst = re.sub(r"\b(\d{1,3}(?: \d{3})*)(?:,(\d{2}))? ?(?:zł|PLN)", kwota, tekst)
    tekst = re.sub(r"\b\d{3}(?:[ -]\d{3}){2,3}\b", telefon, tekst)
    tekst = re.sub(r"(\d+),(\d+)", lambda m: f"{slownie(m.group(1))} przecinek {' '.join(slownie(c) for c in m.group(2))}", tekst)
    tekst = re.sub(r"(\d+) ?%", lambda m: f"{slownie(m.group(1))} procent", tekst)
    tekst = re.sub(r"(\d+) ?°C", lambda m: f"{slownie(m.group(1))} stopni Celsjusza", tekst)
    return re.sub(r"\d+", lambda m: slownie(m.group(0)), tekst)


def akapity(tekst, minimum=6, maksimum=22):
    zdania = [z.strip() for z in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", tekst)) if z.strip()]
    wyniki = []
    for z in zdania:
        if wyniki and (len(wyniki[-1].split()) < minimum or len(z.split()) < minimum) and len(wyniki[-1].split()) + len(z.split()) <= maksimum + 8:
            wyniki[-1] += " " + z
        else:
            wyniki.append(z)
    return wyniki


if len(sys.argv) < 2:
    sys.exit("użycie: przygotuj-tekst.py WEJSCIE.txt [WYJSCIE.txt]")
surowy = open(sys.argv[1], encoding="utf-8").read()
wynik = akapity(przygotuj(surowy))
reszta = sorted({t for z in wynik for t in re.findall(r"\S*[\d%°$€&@#/\\]\S*|\bgodz\.", z)})
tekst_wyjscia = "\n".join(wynik) + "\n"
if len(sys.argv) > 2:
    open(sys.argv[2], "w", encoding="utf-8").write(tekst_wyjscia)
else:
    sys.stdout.write(tekst_wyjscia)
if reszta:
    print("nierozwiniete: " + " ".join(reszta), file=sys.stderr)
print(f"akapitow {len(wynik)}, slow {sum(len(z.split()) for z in wynik)}", file=sys.stderr)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-f5` · danaco-id-0523 · plik `scripts/przygotuj-tekst.py`
