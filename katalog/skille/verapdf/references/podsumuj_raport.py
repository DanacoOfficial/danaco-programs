#!/usr/bin/env python3
"""Zwiezle podsumowanie raportu veraPDF (XML): profil, wynik, niezaliczone reguly z liczba wystapien.

Uzycie: verapdf [--flavour 2b] plik.pdf 2>/dev/null | python3 podsumuj_raport.py
        verapdf -r katalog/ 2>/dev/null | python3 podsumuj_raport.py      (wiele plikow)
Kod wyjscia: 0 - wszystkie zgodne, 1 - sa niezgodne, 2 - blad parsowania/szyfrowanie.
"""
import sys
import xml.etree.ElementTree as ET


def main():
    root = ET.fromstring(sys.stdin.read())
    kod = 0
    for job in root.iter("job"):
        item = job.find("item/name")
        nazwa = item.text if item is not None else "?"
        vr = job.find("validationReport")
        if vr is None:
            exc = job.find(".//taskException/exceptionMessage")
            print(f"{nazwa}: BLAD - {exc.text.strip()[:160] if exc is not None else 'brak raportu'}")
            kod = 2
            continue
        zg = vr.get("isCompliant") == "true"
        det = vr.find("details")
        print(f"{nazwa}: {'ZGODNY' if zg else 'NIEZGODNY'} z {vr.get('profileName')} "
              f"(reguly: {det.get('passedRules')} OK, {det.get('failedRules')} bledne; kontrole bledne: {det.get('failedChecks')})")
        for r in det.iter("rule"):
            if r.get("status") == "failed":
                opis = (r.findtext("description") or "").strip().replace("\n", " ")
                print(f"  - {r.get('specification')} {r.get('clause')}-{r.get('testNumber')} "
                      f"[{r.get('failedChecks')}x] {opis[:170]}")
        kod = max(kod, 0 if zg else 1)
    sys.exit(kod)


if __name__ == "__main__":
    main()
