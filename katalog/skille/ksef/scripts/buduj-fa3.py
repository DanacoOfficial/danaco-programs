#!/usr/bin/env python3
# skill: ksef
# danaco-id: danaco-id-0102
# program: ksef
# plik: scripts/buduj-fa3.py
"""Buduje XML faktury FA(3) z opisu w JSON, z kwotami liczonymi na Decimal.

Użycie:
  buduj-fa3.py dane.json [-o faktura.xml] [--raport-vat]

Zasady liczenia (art. 106e ustawy o VAT, zaokrąglenie do grosza metodą half-up):
  - wartość wiersza P_11 = ilość x cena netto, zaokrąglona do grosza;
  - VAT liczony raz od sumy netto każdej stawki (P_14_x), nigdy jako suma VAT z wierszy;
  - przy cenach brutto VAT = suma brutto stawki x stawka / (100 + stawka), netto = brutto - VAT;
  - faktura w walucie: P_14_xW = P_14_x x kurs, zaokrąglone do grosza.
Kod wyjścia: 0 - plik zapisany, 2 - dane wejściowe niepoprawne (komunikat na stderr).
"""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from xml.sax.saxutils import escape

NS = "http://crd.gov.pl/wzor/2025/06/25/13775/"
GROSZ = Decimal("0.01")

# stawka P_12 -> (numer pola P_13_x/P_14_x, procent; None = bez kwoty VAT)
STAWKI = {
    "23": ("1", Decimal(23)), "22": ("1", Decimal(22)),
    "8": ("2", Decimal(8)), "7": ("2", Decimal(7)),
    "5": ("3", Decimal(5)),
    "4": ("4", Decimal(4)), "3": ("4", Decimal(3)),
    "0 KR": ("6_1", None), "0 WDT": ("6_2", None), "0 EX": ("6_3", None),
    "zw": ("7", None), "np I": ("8", None), "np II": ("9", None), "oo": ("10", None),
}
POLA_Z_VAT = ["1", "2", "3", "4"]
POLA_BEZ_VAT = ["6_1", "6_2", "6_3", "7", "8", "9", "10"]
KODY_WALUT_BRAK_GROSZY = {"JPY", "KRW", "HUF", "ISK", "CLP", "VND", "UGX"}


class BladDanych(Exception):
    pass


def dec(wartosc, nazwa):
    try:
        return Decimal(str(wartosc).strip().replace(",", "."))
    except (InvalidOperation, AttributeError):
        raise BladDanych(f"{nazwa}: '{wartosc}' nie jest liczbą")


def gr(x):
    return x.quantize(GROSZ, ROUND_HALF_UP)


def liczba(x, miejsca=None):
    if miejsca is not None:
        x = x.quantize(Decimal(1).scaleb(-miejsca), ROUND_HALF_UP)
    s = format(x, "f")
    if "." in s and miejsca is None:
        s = s.rstrip("0").rstrip(".")
    return s


def tekst(wartosc, nazwa, maks=256):
    s = " ".join(str(wartosc).split())
    if not s:
        raise BladDanych(f"{nazwa}: pusty tekst")
    if len(s) > maks:
        raise BladDanych(f"{nazwa}: {len(s)} znaków, limit {maks}")
    return escape(s)


def nip_ok(n):
    w = [6, 5, 7, 2, 3, 4, 5, 6, 7]
    return len(n) == 10 and n.isdigit() and n[0] != "0" and sum(int(a) * b for a, b in zip(n, w)) % 11 == int(n[9])


def nrb_ok(nrb):
    n = nrb.replace(" ", "")
    if n.startswith("PL"):
        n = n[2:]
    return len(n) == 26 and n.isdigit() and int(n[2:] + "2521" + n[:2]) % 97 == 1


def el(nazwa, wartosc):
    return f"<{nazwa}>{wartosc}</{nazwa}>"


def adres(a, nazwa):
    if not a or not a.get("l1"):
        raise BladDanych(f"{nazwa}.adres.l1: brak")
    out = el("KodKraju", a.get("kraj", "PL")) + el("AdresL1", tekst(a["l1"], nazwa + ".adres.l1", 512))
    if a.get("l2"):
        out += el("AdresL2", tekst(a["l2"], nazwa + ".adres.l2", 512))
    return "<Adres>" + out + "</Adres>"


def podmiot1(p):
    nip = str(p.get("nip", "")).replace("-", "")
    if not nip_ok(nip):
        raise BladDanych(f"sprzedawca.nip: '{nip}' ma złą budowę lub sumę kontrolną")
    x = "<Podmiot1><DaneIdentyfikacyjne>" + el("NIP", nip) + el("Nazwa", tekst(p["nazwa"], "sprzedawca.nazwa", 512))
    return x + "</DaneIdentyfikacyjne>" + adres(p.get("adres"), "sprzedawca") + "</Podmiot1>", nip


def podmiot2(p):
    if p.get("nip"):
        nip = str(p["nip"]).replace("-", "")
        if not nip_ok(nip):
            raise BladDanych(f"nabywca.nip: '{nip}' ma złą budowę lub sumę kontrolną")
        id_ = el("NIP", nip)
    elif p.get("kod_ue"):
        id_ = el("KodUE", p["kod_ue"]) + el("NrVatUE", tekst(p["nr_vat_ue"], "nabywca.nr_vat_ue", 20))
    elif p.get("nr_id"):
        id_ = (el("KodKraju", p["kraj_id"]) if p.get("kraj_id") else "") + el("NrID", tekst(p["nr_id"], "nabywca.nr_id", 50))
    elif p.get("brak_id"):
        id_ = el("BrakID", 1)
    else:
        raise BladDanych("nabywca: podaj nip, kod_ue z nr_vat_ue, nr_id albo brak_id")
    x = "<Podmiot2><DaneIdentyfikacyjne>" + id_
    if p.get("nazwa"):
        x += el("Nazwa", tekst(p["nazwa"], "nabywca.nazwa", 512))
    x += "</DaneIdentyfikacyjne>"
    if p.get("adres"):
        x += adres(p["adres"], "nabywca")
    return x + el("JST", 1 if p.get("jst") else 2) + el("GV", 1 if p.get("gv") else 2) + "</Podmiot2>"


def wiersz_z_danych(i, poz):
    st = str(poz.get("stawka", "23"))
    if st not in STAWKI:
        raise BladDanych(f"pozycje[{i}].stawka: '{st}' spoza słownika ({', '.join(STAWKI)})")
    il = dec(poz.get("ilosc", 1), f"pozycje[{i}].ilosc")
    brutto = "cena_brutto" in poz
    cena = dec(poz["cena_brutto" if brutto else "cena_netto"], f"pozycje[{i}].cena")
    if il.as_tuple().exponent < -6 or cena.as_tuple().exponent < -8:
        raise BladDanych(f"pozycje[{i}]: ilość ma najwyżej 6, cena 8 miejsc po przecinku")
    if brutto and STAWKI[st][1] is None:
        raise BladDanych(f"pozycje[{i}]: cena brutto nie ma sensu przy stawce '{st}'")
    return {"nr": i + 1, "nazwa": tekst(poz["nazwa"], f"pozycje[{i}].nazwa"), "j": poz.get("jednostka"),
            "il": il, "cena": cena, "brutto": brutto, "st": st, "gtu": poz.get("gtu"),
            "pkwiu": poz.get("pkwiu"), "indeks": poz.get("indeks"), "wartosc": gr(il * cena)}


def sumy_wg_stawek(wiersze, znak=1):
    """Zwraca {stawka: (netto, vat)} liczone od sumy stawki, nie od wierszy."""
    grupy = {}
    for w in wiersze:
        grupy.setdefault(w["st"], []).append(w)
    out = {}
    for st, ws in grupy.items():
        proc = STAWKI[st][1]
        suma = sum((w["wartosc"] for w in ws), Decimal(0))
        if proc is None:
            out[st] = (suma * znak, None)
        elif ws[0]["brutto"]:
            vat = gr(suma * proc / (100 + proc))
            out[st] = ((suma - vat) * znak, vat * znak)
        else:
            out[st] = (suma * znak, gr(suma * proc / 100) * znak)
    return out


def zloz_sumy(lista_sum):
    """Łączy sumy według pól P_13_x / P_14_x; kilka stawek jednego pola (22 i 23) się dodaje."""
    pola = {}
    for sumy in lista_sum:
        for st, (netto, vat) in sumy.items():
            pole = STAWKI[st][0]
            n, v = pola.get(pole, (Decimal(0), None))
            pola[pole] = (n + netto, None if vat is None else (v or Decimal(0)) + vat)
    return pola


def vat_wiersza(w, proc):
    if w["brutto"]:
        return gr(w["wartosc"] * proc / (100 + proc))
    return gr(w["wartosc"] * proc / 100)


def raport_vat(wiersze, sumy):
    print("VAT od sumy stawki (obowiązuje) a suma VAT z wierszy (błędna metoda):", file=sys.stderr)
    for st, (netto, vat) in sumy.items():
        proc = STAWKI[st][1]
        if proc is None:
            continue
        po_wierszach = sum((vat_wiersza(w, proc) for w in wiersze if w["st"] == st), Decimal(0))
        rozn = "" if po_wierszach == vat else f"  ROZNICA {po_wierszach - vat:+}"
        print(f"  stawka {st}: netto {netto}, VAT od sumy {vat}, suma VAT z wierszy {po_wierszach}{rozn}", file=sys.stderr)


def wiersz_xml(w, przed=False, waluta_kurs=None):
    x = "<FaWiersz>" + el("NrWierszaFa", w["nr"]) + el("P_7", w["nazwa"])
    if w["indeks"]:
        x += el("Indeks", tekst(w["indeks"], "indeks"))
    if w["pkwiu"]:
        x += el("PKWiU", tekst(w["pkwiu"], "pkwiu"))
    if w["j"]:
        x += el("P_8A", tekst(w["j"], "jednostka", 256))
    x += el("P_8B", liczba(w["il"]))
    if w["brutto"]:
        x += el("P_9B", liczba(w["cena"]))
        x += el("P_11A", liczba(w["wartosc"], 2))
        proc = STAWKI[w["st"]][1]
        x += el("P_11Vat", liczba(gr(w["wartosc"] * proc / (100 + proc)), 2))
    else:
        x += el("P_9A", liczba(w["cena"]))
        x += el("P_11", liczba(w["wartosc"], 2))
    x += el("P_12", w["st"])
    if w["gtu"]:
        x += el("GTU", w["gtu"])
    if przed:
        x += el("StanPrzed", 1)
    return x + "</FaWiersz>"


def adnotacje(dane, stawki_uzyte):
    zw = "zw" in stawki_uzyte
    x = el("P_16", 1 if dane.get("metoda_kasowa") else 2) + el("P_17", 1 if dane.get("samofakturowanie") else 2)
    x += el("P_18", 1 if "oo" in stawki_uzyte else 2) + el("P_18A", 1 if dane.get("mpp") else 2)
    if zw:
        podstawa = dane.get("podstawa_zwolnienia")
        if not podstawa:
            raise BladDanych("wiersze ze stawką zw wymagają pola podstawa_zwolnienia (przepis)")
        x += "<Zwolnienie>" + el("P_19", 1) + el("P_19A", tekst(podstawa, "podstawa_zwolnienia", 256)) + "</Zwolnienie>"
    else:
        x += "<Zwolnienie>" + el("P_19N", 1) + "</Zwolnienie>"
    x += "<NoweSrodkiTransportu>" + el("P_22N", 1) + "</NoweSrodkiTransportu>" + el("P_23", 2)
    return "<Adnotacje>" + x + "<PMarzy>" + el("P_PMarzyN", 1) + "</PMarzy></Adnotacje>"


def platnosc(p):
    if not p:
        return ""
    x = ""
    if p.get("zaplacono_dnia"):
        x += el("Zaplacono", 1) + el("DataZaplaty", p["zaplacono_dnia"])
    if p.get("termin"):
        x += "<TerminPlatnosci>" + el("Termin", p["termin"]) + "</TerminPlatnosci>"
    x += el("FormaPlatnosci", int(p.get("forma", 6)))
    if p.get("rachunek"):
        nrb = p["rachunek"].replace(" ", "")
        if nrb.startswith("PL"):
            nrb = nrb[2:]
        if not nrb_ok(nrb):
            raise BladDanych(f"platnosc.rachunek: '{p['rachunek']}' ma złą sumę kontrolną")
        x += "<RachunekBankowy>" + el("NrRB", nrb)
        if p.get("bank"):
            x += el("NazwaBanku", tekst(p["bank"], "platnosc.bank", 256))
        x += "</RachunekBankowy>"
    return "<Platnosc>" + x + "</Platnosc>"


def stopka(d):
    reg, inf = d.get("rejestry"), d.get("stopka")
    if not reg and not inf:
        return ""
    x = ""
    if inf:
        x += "<Informacje>" + el("StopkaFaktury", tekst(inf, "stopka", 3500)) + "</Informacje>"
    if reg:
        x += "<Rejestry>"
        for pole, tag in (("krs", "KRS"), ("regon", "REGON"), ("bdo", "BDO")):
            if reg.get(pole):
                x += el(tag, reg[pole])
        x += "</Rejestry>"
    return "<Stopka>" + x + "</Stopka>"


def buduj(d, raport=False):
    waluta = d.get("waluta", "PLN")
    obca = waluta != "PLN"
    if obca and "kurs" not in d:
        raise BladDanych("faktura w walucie wymaga pola kurs (nbp-kursy do-faktury)")
    kurs = dec(d["kurs"], "kurs") if obca else None
    if obca and (kurs <= 0 or kurs.as_tuple().exponent < -6):
        raise BladDanych("kurs: dodatni, najwyżej 6 miejsc po przecinku (nbp-kursy do-faktury)")
    korekta = d.get("korekta")
    rodzaj = "KOR" if korekta else d.get("rodzaj", "VAT")

    p1_xml, nip_sprzedawcy = podmiot1(d["sprzedawca"])
    if korekta:
        przed = [wiersz_z_danych(i, p) for i, p in enumerate(korekta["pozycje_przed"])]
        po = [wiersz_z_danych(i, p) for i, p in enumerate(korekta["pozycje_po"])]
        s_przed, s_po = sumy_wg_stawek(przed), sumy_wg_stawek(po)
        sumy = zloz_sumy([s_po, sumy_wg_stawek(przed, -1)])
        wiersze_xml = ""
        nr = 1
        for w in przed:
            w["nr"] = nr
            wiersze_xml += wiersz_xml(w, przed=True)
            nr += 1
        for w in po:
            w["nr"] = nr
            wiersze_xml += wiersz_xml(w)
            nr += 1
        stawki_uzyte = {w["st"] for w in po}
        wiersze_dla_raportu, sumy_raport = po, s_po
    else:
        wiersze = [wiersz_z_danych(i, p) for i, p in enumerate(d["pozycje"])]
        if not wiersze:
            raise BladDanych("pozycje: brak wierszy")
        sumy_st = sumy_wg_stawek(wiersze)
        sumy = zloz_sumy([sumy_st])
        wiersze_xml = "".join(wiersz_xml(w) for w in wiersze)
        stawki_uzyte = {w["st"] for w in wiersze}
        wiersze_dla_raportu, sumy_raport = wiersze, sumy_st
    if raport:
        raport_vat(wiersze_dla_raportu, sumy_raport)

    sumy_xml, p15 = "", Decimal(0)
    for pole in POLA_Z_VAT:
        if pole in sumy:
            netto, vat = sumy[pole]
            sumy_xml += el(f"P_13_{pole}", liczba(netto, 2)) + el(f"P_14_{pole}", liczba(vat, 2))
            if obca:
                sumy_xml += el(f"P_14_{pole}W", liczba(gr(vat * kurs), 2))
            p15 += netto + vat
    for pole in POLA_BEZ_VAT:
        if pole in sumy:
            sumy_xml += el(f"P_13_{pole}", liczba(sumy[pole][0], 2))
            p15 += sumy[pole][0]

    teraz = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    x = f'<?xml version="1.0" encoding="UTF-8"?>\n<Faktura xmlns="{NS}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
    x += "<Naglowek>" + '<KodFormularza kodSystemowy="FA (3)" wersjaSchemy="1-0E">FA</KodFormularza>'
    x += el("WariantFormularza", 3) + el("DataWytworzeniaFa", d.get("data_wytworzenia", teraz))
    x += el("SystemInfo", tekst(d.get("system", "Danaco fakturowanie"), "system")) + "</Naglowek>"
    x += p1_xml + podmiot2(d["nabywca"])
    x += "<Fa>" + el("KodWaluty", waluta) + el("P_1", d["data_wystawienia"])
    if d.get("miejsce"):
        x += el("P_1M", tekst(d["miejsce"], "miejsce"))
    x += el("P_2", tekst(d["numer"], "numer"))
    if d.get("data_sprzedazy"):
        x += el("P_6", d["data_sprzedazy"])
    x += sumy_xml + el("P_15", liczba(p15, 2))
    if obca:
        x += el("KursWalutyZ", liczba(kurs))
    x += adnotacje(d, stawki_uzyte) + el("RodzajFaktury", rodzaj)
    if korekta:
        k = korekta
        if k.get("przyczyna"):
            x += el("PrzyczynaKorekty", tekst(k["przyczyna"], "korekta.przyczyna"))
        x += el("TypKorekty", int(k.get("typ", 1)))
        f = k["faktura"]
        x += "<DaneFaKorygowanej>" + el("DataWystFaKorygowanej", f["data"]) + el("NrFaKorygowanej", tekst(f["numer"], "korekta.faktura.numer"))
        x += (el("NrKSeF", 1) + el("NrKSeFFaKorygowanej", f["ksef"])) if f.get("ksef") else el("NrKSeFN", 1)
        x += "</DaneFaKorygowanej>"
    x += wiersze_xml + platnosc(d.get("platnosc")) + "</Fa>" + stopka(d) + "</Faktura>\n"
    return x


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dane")
    ap.add_argument("-o", "--wynik", help="plik wynikowy (domyślnie standardowe wyjście)")
    ap.add_argument("--raport-vat", action="store_true", help="na stderr porównaj VAT od sumy stawki z sumą VAT z wierszy")
    a = ap.parse_args()
    try:
        with open(a.dane, encoding="utf-8") as f:
            d = json.load(f)
        xml = buduj(d, a.raport_vat)
    except (BladDanych, KeyError, json.JSONDecodeError, OSError) as e:
        blad = f"brak pola {e}" if isinstance(e, KeyError) else str(e)
        print(f"blad danych: {blad}", file=sys.stderr)
        sys.exit(2)
    if a.wynik:
        with open(a.wynik, "w", encoding="utf-8") as f:
            f.write(xml)
    else:
        sys.stdout.write(xml)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ksef` · danaco-id-0102 · plik `scripts/buduj-fa3.py`
