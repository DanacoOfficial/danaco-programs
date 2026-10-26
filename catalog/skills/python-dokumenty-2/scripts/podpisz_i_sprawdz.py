#!/usr/bin/env python3
# skill: python-dokumenty-2
# danaco-id: danaco-id-0438
# program: python-dokumenty-2
# plik: scripts/podpisz_i_sprawdz.py
"""Podpis PAdES pliku PDF biblioteką pyHanko i natychmiastowa walidacja wyniku.

Użycie: python-dokumenty-2 podpisz_i_sprawdz.py we.pdf wy.pdf podpis.p12 haslo.txt cert-zaufany.pem
        [--pole Podpis1] [--powod "Akceptacja"]
Hasło PKCS#12 czyta z pliku (prawa 600). Wypisuje wynik walidacji i zakres podpisu;
kod 1, gdy podpis nie jest ważny albo nie obejmuje całego pliku.
"""
import argparse
import sys

from pyhanko.keys import load_cert_from_pemder
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko.sign import signers
from pyhanko.sign.validation import validate_pdf_signature
from pyhanko_certvalidator import ValidationContext


def main():
    parser = argparse.ArgumentParser(description="Podpis PAdES i walidacja.")
    for nazwa in ("wejscie", "wyjscie", "p12", "haslo", "zaufany"):
        parser.add_argument(nazwa)
    parser.add_argument("--pole", default="Podpis1")
    parser.add_argument("--powod")
    arg = parser.parse_args()

    with open(arg.haslo, "rb") as plik:
        haslo = plik.read().strip()
    podpisujacy = signers.SimpleSigner.load_pkcs12(arg.p12, passphrase=haslo)
    meta = signers.PdfSignatureMetadata(field_name=arg.pole, reason=arg.powod, subfilter=None)
    with open(arg.wejscie, "rb") as we, open(arg.wyjscie, "wb") as wy:
        signers.sign_pdf(IncrementalPdfFileWriter(we), meta, signer=podpisujacy, output=wy)

    kontekst = ValidationContext(trust_roots=[load_cert_from_pemder(arg.zaufany)])
    with open(arg.wyjscie, "rb") as plik:
        podpis = PdfFileReader(plik).embedded_signatures[-1]
        stan = validate_pdf_signature(podpis, kontekst)
    pelny = stan.coverage.name == "ENTIRE_FILE"
    print(f"{arg.wyjscie}: pole {arg.pole}, ważny: {stan.bottom_line}, zakres: {stan.coverage.name}")
    sys.exit(0 if stan.bottom_line and pelny else 1)


if __name__ == "__main__":
    main()

# ---
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dokumenty-2` · danaco-id-0438 · plik `scripts/podpisz_i_sprawdz.py`
