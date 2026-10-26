#!/usr/bin/env python3
# skill: python-lektor-voxcpm
# danaco-id: danaco-id-0526
# program: python-lektor-voxcpm
# plik: scripts/przygotuj_tekst.py
"""Tekst do syntezy mowy: liczby, daty, godziny, kwoty, skróty i nazwy obce zapisane tak, jak mają zabrzmieć.

Użycie: python3 przygotuj_tekst.py TEKST.txt [-o WYNIK.txt] [--skroty skroty.tsv] [--wymowa wymowa.tsv]

Kolejność zamian: nazwy obce (wymowa.tsv), skróty (skroty.tsv), daty, godziny, kwoty, skale (tys., mln, mld),
jednostki i procenty, lata, numery telefonów i kody pocztowe, ułamki, liczby całkowite. Każda zamiana trafia
na stderr (typ, przed, po), żeby człowiek sprawdził przypadek. Cyfry i symbole, których skrypt nie zamienił,
zostają, a skrypt kończy się kodem 1.
Przypadki poza tabelami skrypt zgaduje z przyimka: rok po „w”, „we”, „przy”, „o” dostaje miejscownik, po „od”,
„do”, „z”, „ze”, „około”, „przed”, „po” i po nazwie miesiąca dopełniacz, w pozostałych miejscach mianownik.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

JEDNOSCI = ["zero", "jeden", "dwa", "trzy", "cztery", "pięć", "sześć", "siedem", "osiem", "dziewięć", "dziesięć",
            "jedenaście", "dwanaście", "trzynaście", "czternaście", "piętnaście", "szesnaście", "siedemnaście",
            "osiemnaście", "dziewiętnaście"]
DZIESIATKI = ["", "", "dwadzieścia", "trzydzieści", "czterdzieści", "pięćdziesiąt", "sześćdziesiąt", "siedemdziesiąt",
              "osiemdziesiąt", "dziewięćdziesiąt"]
SETKI = ["", "sto", "dwieście", "trzysta", "czterysta", "pięćset", "sześćset", "siedemset", "osiemset", "dziewięćset"]
SETKI_PORZADKOWE = ["", "setny", "dwusetny", "trzechsetny", "czterechsetny", "pięćsetny", "sześćsetny", "siedemsetny",
                    "osiemsetny", "dziewięćsetny"]
RZADY = [("", "", ""), ("tysiąc", "tysiące", "tysięcy"), ("milion", "miliony", "milionów"),
         ("miliard", "miliardy", "miliardów"), ("bilion", "biliony", "bilionów")]
RZAD_DOPELNIACZ = {"tys.": "tysiąca", "mln": "miliona", "mld": "miliarda"}
PORZADKOWE = {1: "pierwszy", 2: "drugi", 3: "trzeci", 4: "czwarty", 5: "piąty", 6: "szósty", 7: "siódmy", 8: "ósmy",
              9: "dziewiąty", 10: "dziesiąty", 11: "jedenasty", 12: "dwunasty", 13: "trzynasty", 14: "czternasty",
              15: "piętnasty", 16: "szesnasty", 17: "siedemnasty", 18: "osiemnasty", 19: "dziewiętnasty",
              20: "dwudziesty", 30: "trzydziesty", 40: "czterdziesty", 50: "pięćdziesiąty", 60: "sześćdziesiąty",
              70: "siedemdziesiąty", 80: "osiemdziesiąty", 90: "dziewięćdziesiąty"}
MIESIACE = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września",
            "października", "listopada", "grudnia"]
ULAMKI = {1: ("dziesiąta", "dziesiąte", "dziesiątych"), 2: ("setna", "setne", "setnych"),
          3: ("tysięczna", "tysięczne", "tysięcznych")}
WALUTY = {"zł", "PLN", "EUR", "€", "USD", "$"}
# jednostki: (1, 2-4, 5 i więcej, po ułamku)
JEDNOSTKI = {
    "kg": ("kilogram", "kilogramy", "kilogramów", "kilograma"), "g": ("gram", "gramy", "gramów", "grama"),
    "km": ("kilometr", "kilometry", "kilometrów", "kilometra"), "m": ("metr", "metry", "metrów", "metra"),
    "cm": ("centymetr", "centymetry", "centymetrów", "centymetra"),
    "mm": ("milimetr", "milimetry", "milimetrów", "milimetra"),
    "l": ("litr", "litry", "litrów", "litra"), "ml": ("mililitr", "mililitry", "mililitrów", "mililitra"),
    "min": ("minuta", "minuty", "minut", "minuty"), "s": ("sekunda", "sekundy", "sekund", "sekundy"),
    "GB": ("gigabajt", "gigabajty", "gigabajtów", "gigabajta"),
    "MB": ("megabajt", "megabajty", "megabajtów", "megabajta"),
    "°C": ("stopień Celsjusza", "stopnie Celsjusza", "stopni Celsjusza", "stopnia Celsjusza"),
    "%": ("procent", "procent", "procent", "procent"),
}
FORMY_WALUT = {"zł": ("złoty", "złote", "złotych"), "PLN": ("złoty", "złote", "złotych"),
               "EUR": ("euro", "euro", "euro"), "€": ("euro", "euro", "euro"),
               "USD": ("dolar", "dolary", "dolarów"), "$": ("dolar", "dolary", "dolarów")}
GROSZE = ("grosz", "grosze", "groszy")
CENTY = ("cent", "centy", "centów")
PRZYIMKI_DOPELNIACZ = {"od", "do", "z", "ze", "około", "przed", "po"}
PRZYIMKI_MIEJSCOWNIK = {"w", "we", "przy", "o"}
NBSP = "\u00a0"


def forma(n, formy):
    if n == 1:
        return formy[0]
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return formy[1]
    return formy[2]


def trzy_cyfry(n, zenski=False):
    s, r = divmod(n, 100)
    slowa = [SETKI[s]] if s else []
    if r < 20:
        if r:
            slowa.append(JEDNOSCI[r])
    else:
        slowa.append(DZIESIATKI[r // 10])
        if r % 10:
            slowa.append(JEDNOSCI[r % 10])
    if zenski and slowa:
        slowa[-1] = {"dwa": "dwie", "jeden": "jedna"}.get(slowa[-1], slowa[-1])
    return slowa


def liczba(n, zenski=False):
    """Liczebnik główny w mianowniku; rodzaj żeński tylko w ostatnim członie (ułamki: „dwie setne”)."""
    if n == 0:
        return "zero"
    grupy = []
    while n:
        n, g = divmod(n, 1000)
        grupy.append(g)
    if len(grupy) > len(RZADY):
        raise ValueError("liczba zbyt duża")
    slowa = []
    for rzad in range(len(grupy) - 1, -1, -1):
        g = grupy[rzad]
        if not g:
            continue
        if rzad == 0:
            slowa += trzy_cyfry(g, zenski)
        elif g == 1:
            slowa.append(RZADY[rzad][0])
        else:
            slowa += trzy_cyfry(g) + [forma(g, RZADY[rzad])]
    return " ".join(slowa)


def odmien_porzadkowy(slowo, przypadek):
    if przypadek == "dopelniacz":
        return slowo[:-1] + "ego" if slowo.endswith("y") else slowo + "ego"
    if przypadek == "miejscownik":
        return slowo[:-1] + "ym" if slowo.endswith("y") else slowo + "m"
    return slowo


def porzadkowy_do_99(n, przypadek):
    czesci = [PORZADKOWE[n]] if n in PORZADKOWE else [PORZADKOWE[n - n % 10], PORZADKOWE[n % 10]]
    return " ".join(odmien_porzadkowy(c, przypadek) for c in czesci)


def rok_slowami(rok, przypadek):
    """Rok 1000–2099 liczebnikiem porządkowym: „dwa tysiące dwudziestym szóstym”."""
    tysiace, reszta = divmod(rok, 1000)
    setki, koncowka = divmod(reszta, 100)
    poczatek = "tysiąc" if tysiace == 1 else "dwa tysiące"
    if koncowka:
        return " ".join(filter(None, [poczatek, SETKI[setki], porzadkowy_do_99(koncowka, przypadek)]))
    if setki:
        return poczatek + " " + odmien_porzadkowy(SETKI_PORZADKOWE[setki], przypadek)
    return odmien_porzadkowy("tysięczny" if tysiace == 1 else "dwutysięczny", przypadek)


def godzina_zenska(g, przypadek):
    miejscownik = przypadek == "miejscownik"
    if g == 0:
        return "zerowej" if miejscownik else "zerowa"
    wyrazy = []
    for s in porzadkowy_do_99(g, "mianownik").split():
        if s.endswith("y"):
            s = s[:-1] + ("ej" if miejscownik else "a")
        else:
            s = {"drugi": ("druga", "drugiej"), "trzeci": ("trzecia", "trzeciej")}[s][miejscownik]
        wyrazy.append(s)
    return " ".join(wyrazy)


def ulamek_slowami(calkowita, cyfry_ulamka, jednostka=None):
    miejsca = len(cyfry_ulamka)
    licznik = int(cyfry_ulamka)
    if miejsca not in ULAMKI:
        raise ValueError("ułamek o więcej niż trzech miejscach")
    if licznik == 1:
        zapis = "jedna " + ULAMKI[miejsca][0]
    elif 2 <= licznik % 10 <= 4 and not 12 <= licznik % 100 <= 14:
        zapis = liczba(licznik, zenski=True) + " " + ULAMKI[miejsca][1]
    else:
        zapis = liczba(licznik) + " " + ULAMKI[miejsca][2]
    wynik = f"{liczba(int(calkowita))} i {zapis}"
    return wynik + (" " + jednostka if jednostka else "")


def wczytaj_tabele(sciezka):
    if not sciezka or not Path(sciezka).is_file():
        return []
    wiersze = []
    with open(sciezka, encoding="utf-8") as plik:
        for w in csv.reader((l for l in plik if not l.startswith("#")), delimiter="\t"):
            if len(w) >= 2 and w[0] != "wzorzec":
                wiersze.append((w[0], w[1]))
    return wiersze


def kropka_po_skrocie(m, sufiks):
    """Skrót „r.” przed zdaniem z wielkiej litery albo na końcu tekstu zachowuje kropkę kończącą zdanie."""
    if sufiks != "r.":
        return ""
    reszta = m.string[m.end():]
    return "." if re.match(r"\s+[A-ZĄĆĘŁŃÓŚŹŻ]|\s*$", reszta) else ""


def przygotuj(tekst, skroty, wymowa):
    zamiany = []

    def zapisz(typ, przed, po):
        zamiany.append((typ, przed.strip(), po.strip()))
        return po

    tekst = tekst.replace(NBSP, " ")

    for wzorzec, zapis in wymowa:
        tekst = re.sub(r"(?<!\w)" + re.escape(wzorzec) + r"(\w*)",
                       lambda m, zapis=zapis: zapisz("wymowa", m.group(0), zapis + m.group(1)), tekst, flags=re.I)
    for wzorzec, zapis in skroty:
        tekst = re.sub(wzorzec, lambda m, zapis=zapis: zapisz("skrót", m.group(0), zapis), tekst)

    def data_pelna(m):
        d, mies = int(m.group(1)), int(m.group(2))
        if not (1 <= d <= 31 and 1 <= mies <= 12):
            return m.group(0)
        po = f"{porzadkowy_do_99(d, 'dopelniacz')} {MIESIACE[mies - 1]} {rok_slowami(int(m.group(3)), 'dopelniacz')} roku"
        return zapisz("data", m.group(0), po) + kropka_po_skrocie(m, m.group(4))

    tekst = re.sub(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b(?:\s*(r\.))?", data_pelna, tekst)

    def data_po_dniu(m):
        d, mies = int(m.group(2)), int(m.group(3))
        if not (1 <= d <= 31 and 1 <= mies <= 12):
            return m.group(0)
        return zapisz("data", m.group(0), f"{m.group(1)} {porzadkowy_do_99(d, 'dopelniacz')} {MIESIACE[mies - 1]}")

    tekst = re.sub(r"\b(dnia|dniu)\s+(\d{1,2})\.(\d{1,2})\b(?!\.\d)", data_po_dniu, tekst)

    def dzien_miesiac(m):
        d = int(m.group(1))
        if not 1 <= d <= 31:
            return m.group(0)
        return zapisz("data", m.group(0), f"{porzadkowy_do_99(d, 'dopelniacz')} {m.group(2)}")

    tekst = re.sub(r"\b(\d{1,2})\s+(" + "|".join(MIESIACE) + r")\b", dzien_miesiac, tekst)

    def godzina(m):
        przyimek, g, minuty = m.group(1), int(m.group(2)), int(m.group(3))
        if g > 24 or minuty > 59:
            return m.group(0)
        miejscownik = bool(przyimek) and przyimek.lower() in ("o", "godzinie")
        po = (przyimek + " " if przyimek else "") + godzina_zenska(g, "miejscownik" if miejscownik else "mianownik")
        if minuty:
            po += (" zero " if minuty < 10 else " ") + liczba(minuty)
        return zapisz("godzina", m.group(0), po)

    tekst = re.sub(r"(?:\b(o|godzinie|godzina)\s+)?(?<![\d:])(\d{1,2}):(\d{2})(?![\d:])", godzina, tekst)

    waluty_re = "|".join(re.escape(w) for w in sorted(WALUTY, key=len, reverse=True))

    def kwota(m):
        calk = int(m.group(1).replace(" ", ""))
        jednostka = m.group(3)
        groszy = int(m.group(2) or 0)
        po = "" if calk == 0 and groszy else f"{liczba(calk)} {forma(calk, FORMY_WALUT[jednostka])}"
        if groszy:
            po += f" {liczba(groszy)} {forma(groszy, GROSZE if jednostka in ('zł', 'PLN') else CENTY)}"
        return zapisz("kwota", m.group(0), po.strip())

    tekst = re.sub(r"(?<![\d,])(\d{1,3}(?: \d{3})+|\d+)(?:,(\d{2}))?\s*(" + waluty_re + r")(?![\wąćęłńóśźż])", kwota, tekst)

    def skala(m):
        rzad = {"tys.": RZADY[1], "mln": RZADY[2], "mld": RZADY[3]}[m.group(2)]
        if "," in m.group(1):
            calk, ulamek = m.group(1).split(",")
            po = ulamek_slowami(calk, ulamek, RZAD_DOPELNIACZ[m.group(2)])
        else:
            n = int(m.group(1))
            po = f"{liczba(n)} {forma(n, rzad)}"
        if m.group(3):
            po += " złotych"
        return zapisz("skala", m.group(0), po)

    tekst = re.sub(r"(?<![\d,])(\d+(?:,\d{1,3})?)\s*(tys\.|mln|mld)(?:\s+(zł))?", skala, tekst)

    def z_jednostka(m):
        calk, ulamek, symbol = m.group(1).replace(" ", ""), m.group(2), m.group(3)
        formy = JEDNOSTKI[symbol]
        po = ulamek_slowami(calk, ulamek, formy[3]) if ulamek else f"{liczba(int(calk))} {forma(int(calk), formy[:3])}"
        return zapisz("jednostka", m.group(0), po)

    jednostki_re = "|".join(re.escape(j) for j in sorted(JEDNOSTKI, key=len, reverse=True))
    tekst = re.sub(r"(?<![\d,])(\d{1,3}(?: \d{3})+|\d+)(?:,(\d{1,3}))?\s*(" + jednostki_re + r")(?![\wąćęłńóśźż])",
                   z_jednostka, tekst)

    def rok(m):
        przyimek, slowo, liczba_roku, sufiks = (m.group(1) or ""), m.group(2), m.group(3), m.group(4)
        if not slowo and not sufiks:
            return m.group(0)
        p = przyimek.lower()
        if p in PRZYIMKI_MIEJSCOWNIK:
            przypadek = "miejscownik"
        elif p in PRZYIMKI_DOPELNIACZ or p in MIESIACE:
            przypadek = "dopelniacz"
        else:
            przypadek = "mianownik"
        po = (przyimek + " " if przyimek else "") + (slowo + " " if slowo else "") + rok_slowami(int(liczba_roku), przypadek)
        if sufiks:
            po += " " + ("rok" if przypadek == "mianownik" else "roku")
        return zapisz("rok", m.group(0), po) + kropka_po_skrocie(m, sufiks)

    tekst = re.sub(r"(?:(\b[^\W\d]+)\s+)?(?:(roku|rok)\s+)?\b(1\d{3}|20\d{2})\b(?:\s*(roku|rok|r\.))?", rok, tekst)

    def numer(m):
        cyfry = re.sub(r"\D", "", m.group(0))
        po = ", ".join(" ".join(JEDNOSCI[int(c)] for c in cyfry[i:i + 3]) for i in range(0, len(cyfry), 3))
        return zapisz("numer", m.group(0), po)

    tekst = re.sub(r"(?<![\d,.])(?:\+\d{2} ?)?\d{3}[ -]\d{3}[ -]\d{3}(?!\d|[,.]\d)", numer, tekst)

    def kod_pocztowy(m):
        po = " ".join(JEDNOSCI[int(c)] for c in m.group(1)) + ", " + " ".join(JEDNOSCI[int(c)] for c in m.group(2))
        return zapisz("kod", m.group(0), po)

    tekst = re.sub(r"(?<![\d,.])(\d{2})-(\d{3})(?!\d|[,.]\d)", kod_pocztowy, tekst)
    tekst = re.sub(r"(?<![\d,.])(\d+),(\d{1,3})(?!\d|[,.]\d)",
                   lambda m: zapisz("ułamek", m.group(0), ulamek_slowami(m.group(1), m.group(2))), tekst)
    tekst = re.sub(r"(?<![\d,.])\d{1,3}(?: \d{3})+(?!\d|[,.]\d)|(?<![\d,.])\d+(?!\d|[,.]\d)",
                   lambda m: zapisz("liczba", m.group(0), liczba(int(m.group(0).replace(" ", "")))), tekst)
    return tekst, zamiany


def main():
    p = argparse.ArgumentParser(description="Przygotowanie tekstu pod syntezę mowy")
    p.add_argument("tekst")
    p.add_argument("-o", "--wynik")
    zasoby = Path(__file__).resolve().parent.parent / "assets"
    p.add_argument("--skroty", default=str(zasoby / "skroty.tsv"))
    p.add_argument("--wymowa", default=str(zasoby / "wymowa.tsv"))
    a = p.parse_args()
    gotowy, zamiany = przygotuj(Path(a.tekst).read_text(encoding="utf-8"), wczytaj_tabele(a.skroty),
                                wczytaj_tabele(a.wymowa))
    if a.wynik:
        Path(a.wynik).write_text(gotowy, encoding="utf-8")
    else:
        sys.stdout.write(gotowy)
    for typ, przed, po in zamiany:
        print(f"{typ}\t{przed}\t{po}", file=sys.stderr)
    zostaly = re.findall(r"\S*(?:\d|[%€$°])\S*|\bzł\b", gotowy)
    if zostaly:
        print("UWAGA: zostały cyfry lub symbole: " + ", ".join(zostaly), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-lektor-voxcpm` · danaco-id-0526 · plik `scripts/przygotuj_tekst.py`
