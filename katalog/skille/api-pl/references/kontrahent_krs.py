#!/usr/bin/env python3
"""Karta kontrahenta z odpisu KRS (api-pl --json krs NUMER | python3 kontrahent_krs.py).

Wypisuje to, co trzeba ocenic przed umowa: stan podmiotu (dzial 6), sposob reprezentacji,
prokure, kapital, PKD przewazajace, ostatnie sprawozdanie finansowe, sumy kontrolne NIP/REGON.
Kod wyjscia: 0 - brak sygnalow ostrzegawczych, 2 - sa ostrzezenia (lista na koncu).
"""
import json
import sys
from datetime import date


def biezace(x):
    if isinstance(x, list):
        akt = [e for e in x if isinstance(e, dict) and "nrWpisuWykr" not in e]
        return (akt or x or [{}])[-1]
    return x if x is not None else {}


def nip_ok(n):
    n = "".join(c for c in str(n or "") if c.isdigit())
    w = [6, 5, 7, 2, 3, 4, 5, 6, 7]
    return len(n) == 10 and sum(int(a) * b for a, b in zip(n, w)) % 11 == int(n[9])


def regon_ok(r):
    r = str(r or "")
    if len(r) == 14 and r.endswith("00000"):
        r = r[:9]  # KRS dopisuje 00000 do REGON-9 jednostki glownej
    w = {9: [8, 9, 2, 3, 4, 5, 6, 7], 14: [2, 4, 8, 5, 0, 9, 7, 3, 6, 1, 2, 4, 8]}.get(len(r))
    return bool(w) and r.isdigit() and sum(int(a) * b for a, b in zip(r, w)) % 11 % 10 == int(r[-1])


def main():
    o = json.load(sys.stdin)["odpis"]
    nagl = o.get("naglowekA") or o.get("naglowekP") or {}
    d = o["dane"]
    dz1, dz2, dz3, dz6 = (d.get(k, {}) for k in ("dzial1", "dzial2", "dzial3", "dzial6"))
    p = biezace(dz1.get("danePodmiotu"))
    ident = biezace(p.get("identyfikatory"))
    ident = ident.get("identyfikatory", ident)
    ostrz = []
    print(f"Nazwa:        {biezace(p.get('nazwa'))}")
    print(f"KRS / stan:   {nagl.get('numerKRS')} / {nagl.get('stanZDnia')} (ostatni wpis {nagl.get('dataOstatniegoWpisu')})")
    nip, regon = ident.get("nip"), ident.get("regon")
    print(f"NIP / REGON:  {nip} [{'OK' if nip_ok(nip) else 'ZLA SUMA'}] / {regon} [{'OK' if regon_ok(regon) else 'ZLA SUMA'}]")
    if not nip_ok(nip):
        ostrz.append("NIP brak lub zla suma kontrolna")
    kap = biezace(dz1.get("kapital", {}).get("wysokoscKapitaluZakladowego"))
    if kap:
        print(f"Kapital:      {kap.get('wartosc')} {kap.get('waluta')}")
    for r in (dz2.get("reprezentacja") or []) if isinstance(dz2.get("reprezentacja"), list) else [dz2.get("reprezentacja") or {}]:
        print(f"Organ:        {r.get('nazwaOrganu')}; osob w skladzie: {len(r.get('sklad') or [])}")
        print(f"Reprezentacja: {(r.get('sposobReprezentacji') or '').replace(chr(10), ' ')}")
    prok = dz2.get("prokurenci") or []
    if prok:
        print(f"Prokura:      {len(prok)} os.; rodzaje: {sorted({x.get('rodzajProkury') for x in prok})}")
    pkd = (dz3.get("przedmiotDzialalnosci") or {}).get("przedmiotPrzewazajacejDzialalnosci") or []
    for k in pkd:
        print(f"PKD glowne:   {k.get('kodDzial')}.{k.get('kodKlasa')}.{k.get('kodPodklasa')} {k.get('opis')}")
    spr = (dz3.get("wzmiankiOZlozonychDokumentach") or {}).get("wzmiankaOZlozeniuRocznegoSprawozdaniaFinansowego") or []
    if spr:
        ost = spr[-1]
        print(f"Sprawozdanie: ostatnie zlozone {ost.get('dataZlozenia')} za {ost.get('zaOkresOdDo')}")
        rok = int(str(ost.get("dataZlozenia", "01.01.1900"))[-4:])
        if rok < date.today().year - 1:
            ostrz.append(f"ostatnie sprawozdanie finansowe zlozone w {rok} - sprawdz, czy podmiot dziala")
    elif "SPÓŁKA" in str(biezace(p.get("formaPrawna"))):
        ostrz.append("brak wzmianek o sprawozdaniach finansowych")
    for klucz, wartosc in dz6.items():
        if klucz == "polaczeniePodzialPrzeksztalcenie":
            continue  # historia przeksztalcen - informacyjnie
        if wartosc:
            ostrz.append(f"dzial 6: {klucz} (likwidacja/upadlosc/restrukturyzacja/zawieszenie?)")
    for klucz, wartosc in d.get("dzial4", {}).items():
        if wartosc:
            ostrz.append(f"dzial 4: {klucz} (zaleglosci/wierzytelnosci/egzekucje)")
    if ostrz:
        print("OSTRZEZENIA:")
        for x in ostrz:
            print(f"  - {x}")
        sys.exit(2)
    print("Ostrzezen brak.")


if __name__ == "__main__":
    main()
