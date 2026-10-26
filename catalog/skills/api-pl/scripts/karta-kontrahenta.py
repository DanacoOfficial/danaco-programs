# skill: api-pl
# danaco-id: danaco-id-0093
# program: api-pl
# plik: scripts/karta-kontrahenta.py
"""Karta kontrahenta z odpisu KRS: api-pl --json krs NUMER | python3 karta-kontrahenta.py.

Kod wyjścia 0 - brak sygnałów ostrzegawczych, 2 - są ostrzeżenia (lista na końcu wyniku).
"""
import json
import sys
from datetime import date


def biezace(x):
    if isinstance(x, list):
        aktualne = [e for e in x if isinstance(e, dict) and "nrWpisuWykr" not in e]
        return (aktualne or x or [{}])[-1]
    return x if x is not None else {}


def nip_ok(n):
    n = "".join(c for c in str(n or "") if c.isdigit())
    wagi = [6, 5, 7, 2, 3, 4, 5, 6, 7]
    return len(n) == 10 and sum(int(a) * b for a, b in zip(n, wagi)) % 11 == int(n[9])


def regon_ok(r):
    r = str(r or "")
    # KRS dopisuje 00000 do REGON-9 jednostki głównej, więc liczy się pierwsze 9 cyfr.
    if len(r) == 14 and r.endswith("00000"):
        r = r[:9]
    wagi = {9: [8, 9, 2, 3, 4, 5, 6, 7], 14: [2, 4, 8, 5, 0, 9, 7, 3, 6, 1, 2, 4, 8]}.get(len(r))
    return bool(wagi) and r.isdigit() and sum(int(a) * b for a, b in zip(r, wagi)) % 11 % 10 == int(r[-1])


def reprezentacje(dzial2):
    r = dzial2.get("reprezentacja")
    return r if isinstance(r, list) else [r or {}]


def main():
    odpis = json.load(sys.stdin)["odpis"]
    naglowek = odpis.get("naglowekA") or odpis.get("naglowekP") or {}
    dane = odpis["dane"]
    dz1, dz2, dz3, dz6 = (dane.get(k, {}) for k in ("dzial1", "dzial2", "dzial3", "dzial6"))
    podmiot = biezace(dz1.get("danePodmiotu"))
    ident = biezace(podmiot.get("identyfikatory"))
    ident = ident.get("identyfikatory", ident)
    ostrzezenia = []
    print(f"Nazwa:        {biezace(podmiot.get('nazwa'))}")
    print(f"KRS / stan:   {naglowek.get('numerKRS')} / {naglowek.get('stanZDnia')} (ostatni wpis {naglowek.get('dataOstatniegoWpisu')})")
    nip, regon = ident.get("nip"), ident.get("regon")
    print(f"NIP / REGON:  {nip} [{'OK' if nip_ok(nip) else 'ZLA SUMA'}] / {regon} [{'OK' if regon_ok(regon) else 'ZLA SUMA'}]")
    if not nip_ok(nip):
        ostrzezenia.append("NIP brak lub zla suma kontrolna")
    kapital = biezace(dz1.get("kapital", {}).get("wysokoscKapitaluZakladowego"))
    if kapital:
        print(f"Kapital:      {kapital.get('wartosc')} {kapital.get('waluta')}")
    for r in reprezentacje(dz2):
        print(f"Organ:        {r.get('nazwaOrganu')}; osob w skladzie: {len(r.get('sklad') or [])}")
        print(f"Reprezentacja: {(r.get('sposobReprezentacji') or '').replace(chr(10), ' ')}")
    prokurenci = dz2.get("prokurenci") or []
    if prokurenci:
        print(f"Prokura:      {len(prokurenci)} os.; rodzaje: {sorted({x.get('rodzajProkury') for x in prokurenci})}")
    pkd = (dz3.get("przedmiotDzialalnosci") or {}).get("przedmiotPrzewazajacejDzialalnosci") or []
    for k in pkd:
        print(f"PKD glowne:   {k.get('kodDzial')}.{k.get('kodKlasa')}.{k.get('kodPodklasa')} {k.get('opis')}")
    sprawozdania = (dz3.get("wzmiankiOZlozonychDokumentach") or {}).get("wzmiankaOZlozeniuRocznegoSprawozdaniaFinansowego") or []
    if sprawozdania:
        ostatnie = sprawozdania[-1]
        print(f"Sprawozdanie: ostatnie zlozone {ostatnie.get('dataZlozenia')} za {ostatnie.get('zaOkresOdDo')}")
        rok = int(str(ostatnie.get("dataZlozenia", "01.01.1900"))[-4:])
        if rok < date.today().year - 1:
            ostrzezenia.append(f"ostatnie sprawozdanie finansowe zlozone w {rok} - sprawdz, czy podmiot dziala")
    elif "SPÓŁKA" in str(biezace(podmiot.get("formaPrawna"))):
        ostrzezenia.append("brak wzmianek o sprawozdaniach finansowych")
    for klucz, wartosc in dz6.items():
        if wartosc and klucz != "polaczeniePodzialPrzeksztalcenie":
            ostrzezenia.append(f"dzial 6: {klucz} (likwidacja/upadlosc/restrukturyzacja/zawieszenie?)")
    for klucz, wartosc in dane.get("dzial4", {}).items():
        if wartosc:
            ostrzezenia.append(f"dzial 4: {klucz} (zaleglosci/wierzytelnosci/egzekucje)")
    if ostrzezenia:
        print("OSTRZEZENIA:")
        for x in ostrzezenia:
            print(f"  - {x}")
        sys.exit(2)
    print("Ostrzezen brak.")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `api-pl` · danaco-id-0093 · plik `scripts/karta-kontrahenta.py`
