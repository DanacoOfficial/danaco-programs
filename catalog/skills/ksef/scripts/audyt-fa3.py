#!/usr/bin/env python3
# skill: ksef
# danaco-id: danaco-id-0102
# program: ksef
# plik: scripts/audyt-fa3.py
"""Audyt merytoryczny faktury FA(3): to, czego schemat XSD nie widzi, a KSeF przyjmie.

Użycie: audyt-fa3.py faktura.xml [faktura2.xml ...]   (kody wyjścia: 0 czysto, 2 są błędy)

Każde ustalenie ma stały kod (E = błąd, U = uwaga), np. E03 oznacza sumę netto stawki różną od P_13_x.
Liczy na Decimal, więc zgłasza różnice o 1 grosz, które wynikają z zaokrągleń.
"""
import re
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

GROSZ = Decimal("0.01")
STAWKI = {
    "23": ("1", Decimal(23)), "22": ("1", Decimal(22)), "8": ("2", Decimal(8)), "7": ("2", Decimal(7)),
    "5": ("3", Decimal(5)), "4": ("4", Decimal(4)), "3": ("4", Decimal(3)),
    "0 KR": ("6_1", None), "0 WDT": ("6_2", None), "0 EX": ("6_3", None), "zw": ("7", None),
    "np I": ("8", None), "np II": ("9", None), "oo": ("10", None),
}
POLA_Z_VAT = ("1", "2", "3", "4")
POLA_BEZ_VAT = ("6_1", "6_2", "6_3", "7", "8", "9", "10")
LIMIT_BAJTOW = 1_000_000
WZORZEC_KSEF = re.compile(r"^([1-9]((\d[1-9])|([1-9]\d))\d{7}|M\d{9}|[A-Z]{3}\d{7})-20\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])-[0-9A-F]{6}-?[0-9A-F]{6}-[0-9A-F]{2}$")
PODEJRZANE_ZNAKI = re.compile("[ ​‌‍﻿\t\r\n]")
MOJIBAKE = re.compile("Ä[\u0085\u0087\u0099ąćę]|Å[\u0082\u0084\u009bº¼\u0081\u0083\u009a]|Ã[\u0093³]|Ĺ[\u0082\u0084\u009b]")


def gr(x):
    return x.quantize(GROSZ, ROUND_HALF_UP)


def lok(el):
    return el.tag.rsplit("}", 1)[-1]


def dzieci(el, nazwa):
    return [d for d in (el if el is not None else []) if lok(d) == nazwa]


def pierwszy(el, *sciezka):
    for krok in sciezka:
        if el is None:
            return None
        el = next((d for d in el if lok(d) == krok), None)
    return el


def tekst(el, *sciezka):
    e = pierwszy(el, *sciezka)
    return e.text.strip() if e is not None and e.text and e.text.strip() else None


def dec(x):
    return Decimal(x) if x not in (None, "") else Decimal(0)


def nip_ok(n):
    w = [6, 5, 7, 2, 3, 4, 5, 6, 7]
    return bool(n) and len(n) == 10 and n.isdigit() and sum(int(a) * b for a, b in zip(n, w)) % 11 == int(n[9])


def nrb_ok(nrb):
    n = nrb.replace(" ", "")
    n = n[2:] if n.startswith("PL") else n
    return len(n) == 26 and n.isdigit() and int(n[2:] + "2521" + n[:2]) % 97 == 1


def audytuj(plik):
    bledy, uwagi = [], []

    def E(kod, msg):
        bledy.append(f"{kod} {msg}")

    def U(kod, msg):
        uwagi.append(f"{kod} {msg}")

    surowe = open(plik, "rb").read()
    if len(surowe) > LIMIT_BAJTOW:
        E("E12", f"plik ma {len(surowe)} B, limit faktury w KSeF to 1 MB (bez załącznika)")
    if surowe.startswith(b"\xef\xbb\xbf"):
        U("U01", "znacznik BOM na początku pliku; usuń go, część parserów się na nim potyka")
    napis = surowe.decode("utf-8", errors="replace")
    if "�" in napis:
        E("E13", "plik nie jest poprawnym UTF-8 (znaki zastępcze); zapisz jako UTF-8 bez konwersji przez ISO-8859-2 lub cp1250")
    if MOJIBAKE.search(napis):
        E("E13", "ślad podwójnego kodowania polskich liter (Å‚, Ä…, Ã³); popraw źródło, nie XML")
    root = ET.fromstring(surowe)
    fa = pierwszy(root, "Fa")
    if fa is None:
        E("E00", "brak elementu Fa")
        return bledy, uwagi

    for el in root.iter():
        if el.text and el.text.strip():
            t = el.text
            if PODEJRZANE_ZNAKI.search(t):
                U("U02", f"{lok(el)}: twarda spacja, znak zerowej szerokości, tabulator lub nowy wiersz w treści")
            elif t != t.strip() or "  " in t:
                U("U03", f"{lok(el)}: spacje na brzegach lub podwójne ('{t[:40]}'); schemat je zwija, system księgowy nabywcy nie musi")

    for podm in ("Podmiot1", "Podmiot2"):
        nip = tekst(root, podm, "DaneIdentyfikacyjne", "NIP")
        if nip and not nip_ok(nip):
            E("E01", f"{podm}: NIP {nip} ma złą sumę kontrolną")
    if tekst(root, "Podmiot1", "DaneIdentyfikacyjne", "NIP") and tekst(root, "Podmiot1", "DaneIdentyfikacyjne", "NIP") == tekst(root, "Podmiot2", "DaneIdentyfikacyjne", "NIP"):
        U("U04", "sprzedawca i nabywca mają ten sam NIP")

    wytw = tekst(root, "Naglowek", "DataWytworzeniaFa")
    if wytw:
        try:
            dt = datetime.fromisoformat(wytw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            if dt > datetime.now(timezone.utc):
                E("E14", f"DataWytworzeniaFa {wytw} jest z przyszłości")
            if dt < datetime(2025, 9, 1, tzinfo=timezone.utc):
                E("E14", f"DataWytworzeniaFa {wytw} jest przed 2025-09-01, najwcześniejszą datą dopuszczoną przez schemat")
        except ValueError:
            E("E14", f"DataWytworzeniaFa {wytw} nie jest datą ISO")

    waluta = tekst(fa, "KodWaluty")
    obca = waluta not in (None, "PLN")
    rodzaj = tekst(fa, "RodzajFaktury")
    kor = rodzaj in ("KOR", "KOR_ZAL", "KOR_ROZ")

    wiersze = dzieci(fa, "FaWiersz")
    numery = [tekst(w, "NrWierszaFa") for w in wiersze]
    if numery != [str(i + 1) for i in range(len(numery))]:
        E("E16", f"numery wierszy {numery} nie są ciągiem 1..{len(numery)}")

    netto, brutto_st = {1: {}, -1: {}}, {1: {}, -1: {}}
    for w in wiersze:
        nr = tekst(w, "NrWierszaFa")
        st = tekst(w, "P_12")
        znak = -1 if (kor and tekst(w, "StanPrzed") == "1") else 1
        if st not in STAWKI:
            E("E02", f"wiersz {nr}: stawka P_12={st} spoza słownika")
            continue
        il, cena_n, cena_b = tekst(w, "P_8B"), tekst(w, "P_9A"), tekst(w, "P_9B")
        p11, p11a = tekst(w, "P_11"), tekst(w, "P_11A")
        if p11 and il and cena_n:
            oczek = gr(dec(il) * dec(cena_n))
            if oczek != dec(p11):
                E("E05", f"wiersz {nr}: {il} x {cena_n} = {oczek}, a P_11={p11}")
            netto[znak][st] = netto[znak].get(st, Decimal(0)) + dec(p11)
        elif p11a:
            if il and cena_b and gr(dec(il) * dec(cena_b)) != dec(p11a):
                E("E05", f"wiersz {nr}: {il} x {cena_b} = {gr(dec(il) * dec(cena_b))}, a P_11A={p11a}")
            brutto_st[znak][st] = brutto_st[znak].get(st, Decimal(0)) + dec(p11a)
        elif p11:
            netto[znak][st] = netto[znak].get(st, Decimal(0)) + dec(p11)

    # sumy według pól P_13_x / P_14_x
    oczekiwane_n, oczekiwane_v = {}, {}
    for z in (1, -1):
        for st, kw in netto[z].items():
            pole, proc = STAWKI[st]
            oczekiwane_n[pole] = oczekiwane_n.get(pole, Decimal(0)) + z * kw
            if proc is not None:
                oczekiwane_v[pole] = oczekiwane_v.get(pole, Decimal(0)) + z * gr(kw * proc / 100)
        for st, kw in brutto_st[z].items():
            pole, proc = STAWKI[st]
            if proc is None:
                E("E02", f"stawka {st} nie występuje z cenami brutto")
                continue
            vat = gr(kw * proc / (100 + proc))
            oczekiwane_n[pole] = oczekiwane_n.get(pole, Decimal(0)) + z * (kw - vat)
            oczekiwane_v[pole] = oczekiwane_v.get(pole, Decimal(0)) + z * vat

    suma = Decimal(0)
    for pole in POLA_Z_VAT + POLA_BEZ_VAT + ("5", "11"):
        n_xml = tekst(fa, f"P_13_{pole}")
        if n_xml is None and pole not in oczekiwane_n:
            continue
        n_xml = dec(n_xml)
        n_ocz = oczekiwane_n.get(pole, Decimal(0))
        if n_xml != n_ocz:
            E("E03", f"P_13_{pole}={n_xml}, a wiersze tej stawki dają {n_ocz}")
        suma += n_xml
        if pole in POLA_Z_VAT:
            v_xml = dec(tekst(fa, f"P_14_{pole}"))
            v_ocz = oczekiwane_v.get(pole, Decimal(0))
            if v_xml != v_ocz:
                srodek = " (korekta: VAT wierszy po minus VAT wierszy przed, każdy od sumy swojej stawki)" if kor else ""
                if pole in oczekiwane_v and not kor:
                    po_wierszach = sum((gr(dec(tekst(w, "P_11")) * STAWKI[tekst(w, "P_12")][1] / 100) for w in wiersze
                                        if tekst(w, "P_12") in STAWKI and STAWKI[tekst(w, "P_12")][0] == pole and tekst(w, "P_11")), Decimal(0))
                    if po_wierszach == v_xml:
                        srodek = " (to suma VAT z wierszy; VAT liczy się raz od sumy netto stawki)"
                E("E04", f"P_14_{pole}={v_xml}, a VAT od sumy netto {n_ocz} to {v_ocz}{srodek}")
            suma += v_xml
            w_xml = tekst(fa, f"P_14_{pole}W")
            if obca and v_xml:
                kurs = tekst(fa, "KursWalutyZ")
                if w_xml is None:
                    E("E06", f"faktura w {waluta} bez P_14_{pole}W (VAT w złotych)")
                elif kurs and gr(v_xml * dec(kurs)) != dec(w_xml):
                    E("E06", f"P_14_{pole}W={w_xml}, a {v_xml} x kurs {kurs} = {gr(v_xml * dec(kurs))}")
            if not obca and w_xml is not None:
                E("E06", f"P_14_{pole}W w fakturze w PLN")
    if obca and tekst(fa, "KursWalutyZ") is None:
        U("U05", "faktura w walucie bez KursWalutyZ; podaj kurs użyty do P_14_xW (nbp-kursy do-faktury)")
    p15 = dec(tekst(fa, "P_15"))
    if p15 != suma:
        E("E07", f"P_15={p15}, a suma P_13_x i P_14_x to {suma}")

    # adnotacje
    st_uzyte = {tekst(w, "P_12") for w in wiersze if not (kor and tekst(w, "StanPrzed") == "1")}
    adn = pierwszy(fa, "Adnotacje")
    if "zw" in st_uzyte and tekst(adn, "Zwolnienie", "P_19") != "1":
        E("E08", "wiersze ze stawką zw, a Adnotacje/Zwolnienie/P_19 nie jest 1 (podaj też podstawę P_19A)")
    if "zw" not in st_uzyte and tekst(adn, "Zwolnienie", "P_19") == "1":
        U("U06", "Zwolnienie P_19=1, ale żaden wiersz nie ma stawki zw")
    if "oo" in st_uzyte and tekst(adn, "P_18") != "1":
        E("E08", "wiersze ze stawką oo, a Adnotacje/P_18 nie jest 1 (odwrotne obciążenie)")
    razem_pln = p15 * (dec(tekst(fa, "KursWalutyZ")) if obca and tekst(fa, "KursWalutyZ") else 1)
    if razem_pln > 15000 and tekst(adn, "P_18A") == "2" and any(STAWKI.get(s, ("", None))[1] for s in st_uzyte):
        U("U07", f"kwota ogółem {razem_pln} przekracza 15 000 zł: sprawdź, czy towar lub usługa jest w załączniku 15 (mechanizm podzielonej płatności, P_18A)")

    # daty
    p1, p6 = tekst(fa, "P_1"), tekst(fa, "P_6")
    try:
        if p1 and date.fromisoformat(p1) > date.today():
            U("U08", f"data wystawienia P_1={p1} jest z przyszłości; dopuszczalne tylko przy wystawieniu z wyprzedzeniem")
        if p6 and p1 and date.fromisoformat(p6) > date.fromisoformat(p1) + __import__("datetime").timedelta(days=60):
            U("U09", f"P_6={p6} późniejsze o ponad 60 dni od P_1={p1}")
    except ValueError:
        E("E09", "data w formacie innym niż RRRR-MM-DD")
    for t in fa.iter():
        if lok(t) == "Termin" and t.text and p1 and t.text.strip() < p1:
            E("E09", f"termin płatności {t.text.strip()} przed datą wystawienia {p1}")
        if lok(t) == "NrRB" and t.text and not nrb_ok(t.text.strip()):
            E("E10", f"rachunek {t.text.strip()} ma złą sumę kontrolną lub długość")

    # korekta
    if kor:
        dfk = pierwszy(fa, "DaneFaKorygowanej")
        if dfk is None:
            E("E11", "faktura korygująca bez DaneFaKorygowanej")
        else:
            ksef = tekst(dfk, "NrKSeFFaKorygowanej")
            if ksef and not WZORZEC_KSEF.match(ksef):
                E("E11", f"numer KSeF faktury korygowanej '{ksef}' ma zły wzorzec")
            if tekst(dfk, "NrKSeFN") == "1":
                U("U10", "korekta oznaczona jako faktury wystawionej poza KSeF (NrKSeFN); dla faktury z KSeF podaj jej numer KSeF")
        if not tekst(fa, "PrzyczynaKorekty"):
            U("U11", "korekta bez PrzyczynaKorekty; pole opcjonalne, ale nabywca i księgowość jej oczekują")
        if not any(tekst(w, "StanPrzed") == "1" for w in wiersze):
            U("U12", "korekta bez wierszy StanPrzed; sumy P_13_x i P_14_x oznaczają różnicę, więc wiersze 'przed' są potrzebne")
    return bledy, uwagi


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    kod = 0
    for plik in sys.argv[1:]:
        try:
            bledy, uwagi = audytuj(plik)
        except (ET.ParseError, OSError) as e:
            print(f"BLAD\t{plik}\n  E00 {type(e).__name__}: {e}")
            kod = 2
            continue
        print(f"{'BLAD' if bledy else 'OK'}\t{plik}")
        for b in bledy:
            print(f"  {b}")
        for u in uwagi:
            print(f"  {u}")
        kod = 2 if bledy else kod
    sys.exit(kod)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ksef` · danaco-id-0102 · plik `scripts/audyt-fa3.py`
