# skill: scribus
# danaco-id: danaco-id-0607
# program: scribus
# plik: scripts/typografia.py
"""Polska typografia tekstu przed wstawieniem do ramki: twarde spacje, półpauzy, cudzysłowy.

Czysty Python bez zależności: działa w Scribusie (import przez skladlib) i w zwykłym
python3 / python-druk (np. do HTML dla weasyprint). Zasady: PN i Wskazówki typograficzne
Miłosza Wojtczaka — spójnik jednoliterowy nie kończy wiersza, liczba nie odrywa się od
jednostki, skrót nie odrywa się od liczby lub nazwy, pauza ma spację twardą przed sobą.
"""
import re

NBSP = " "
NNBSP = NBSP
PAUZA = "–"
CUDZYSLOW_OTW = "„"
CUDZYSLOW_ZAM = "”"

JEDNOLITEROWE = "aiouwzAIOUWZ"
SKROTY_PRZED_NAZWA = ("ul", "al", "pl", "os", "nr", "np", "tj", "tzw", "ok", "św", "ks", "dr", "inż", "mgr",
                      "prof", "im", "pt", "godz", "tel", "wg", "zob", "por", "r", "s", "ss", "t", "tys", "mln", "mld")
JEDNOSTKI = ("zł", "PLN", "EUR", "USD", "€", "%", "‰", "mm", "cm", "m", "km", "kg", "g", "l", "ml", "szt", "min",
             "godz", "s", "zł/m", "m²", "m2", "ha", "kW", "kWh", "W", "V", "A", "MB", "GB", "TB", "dpi", "ppi",
             "pkt", "r", "roku", "lat", "lata", "dni", "dzień", "tys", "mln", "mld")


def zamien_cudzyslowy(tekst: str) -> str:
    """"x" -> „x”, 'x' w środku słowa zostaje apostrofem typograficznym."""
    wynik, otwarty = [], False
    for z in tekst:
        if z == '"':
            wynik.append(CUDZYSLOW_ZAM if otwarty else CUDZYSLOW_OTW)
            otwarty = not otwarty
        else:
            wynik.append(z)
    return "".join(wynik).replace("'", "’")


def popraw(tekst: str, wdowa: bool = True) -> str:
    """Zwraca tekst z twardymi spacjami i właściwymi znakami; wejście w UTF-8, bez znaczników."""
    t = zamien_cudzyslowy(tekst)
    t = t.replace("...", "…")
    # pauza: " - " i " -- " -> twarda spacja + półpauza + zwykła spacja (pauza nie zaczyna wiersza)
    t = re.sub(r"\s+(?:-{1,2}|—)\s+", NBSP + PAUZA + " ", t)
    # zakresy liczbowe 10-12, 1939-1945 -> półpauza bez spacji; kod pocztowy 24-120 i numery
    # w łańcuchu (600-100-200, 2026-10-10) zostają z łącznikiem
    t = re.sub(r"(?<![\d-])(\d{1,4})-(\d{1,4})(?![\d-])",
               lambda m: m.group(0) if (len(m.group(1)), len(m.group(2))) == (2, 3) else m.group(1) + PAUZA + m.group(2), t)
    # jednoliterowe spójniki i przyimki (także po nawiasie i cudzysłowie, także kolejne: "a w")
    jednolit = "[" + JEDNOLITEROWE + "]"
    for _ in range(2):
        t = re.sub(r"(?<![\wąćęłńóśźżĄĆĘŁŃÓŚŹŻ])(" + jednolit + r") +(?=\S)", lambda m: m.group(1) + NBSP, t)
    # liczba + jednostka, liczba + skrót
    jedn = "|".join(re.escape(j) for j in sorted(JEDNOSTKI, key=len, reverse=True))
    t = re.sub(r"(\d) +(?=(?:" + jedn + r")(?![\wąćęłńóśźż]))", lambda m: m.group(1) + NBSP, t)
    # skrót + następne słowo: ul. Długa, nr 5, dr Nowak
    skr = "|".join(SKROTY_PRZED_NAZWA)
    t = re.sub(r"(?<![\wąćęłńóśźż])((?:" + skr + r")\.?) +(?=[\wA-ZĄĆĘŁŃÓŚŹŻ0-9])",
               lambda m: m.group(1) + NBSP, t)
    # grupy cyfr: 12 500 -> 12 500 ze spacją nierozdzielną
    t = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", NNBSP, t)
    # numer domu / mieszkania: Długa 12 m. 5, 12/3 — liczba po słowie nie zostaje sama w wierszu
    if wdowa:
        t = ostatnie_slowa_razem(t)
    return t


def ostatnie_slowa_razem(tekst: str) -> str:
    """Sklej dwa ostatnie wyrazy każdego akapitu twardą spacją: ostatni wiersz nie ma jednego słowa (wdowa)."""
    akapity = tekst.split("\n")
    wynik = []
    for a in akapity:
        m = re.search(r"(\S+) (\S+)\s*$", a)
        if m and len(a) > 40 and len(m.group(2)) <= 14:
            a = a[:m.start()] + m.group(1) + NBSP + m.group(2) + a[m.end():]
        wynik.append(a)
    return "\n".join(wynik)


def usun_podwojne_spacje(tekst: str) -> str:
    return re.sub(r"[ \t]{2,}", " ", tekst).strip()


if __name__ == "__main__":
    import sys
    wejscie = sys.stdin.read() if len(sys.argv) < 2 else " ".join(sys.argv[1:])
    sys.stdout.write(popraw(usun_podwojne_spacje(wejscie)).replace(NBSP, "␣"))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `scribus` · danaco-id-0607 · plik `scripts/typografia.py`
