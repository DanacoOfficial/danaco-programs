#!/usr/bin/env python3
# skill: python-formaty
# danaco-id: danaco-id-0439
# program: python-formaty
# plik: scripts/podpis_xml.py
"""Podpis i weryfikacja XML (XML-DSig enveloped albo XAdES-BES) biblioteką signxml.

Użycie (interpreter python-formaty):
  podpis_xml.py cert KLUCZ.pem CERT.pem                 certyfikat testowy RSA 2048, klucz z prawami 600
  podpis_xml.py podpisz WE.xml WY.xml KLUCZ.pem CERT.pem [--xades]
  podpis_xml.py weryfikuj PLIK.xml CERT.pem [--xades]   kod 0 = podpis zgodny, 2 = niezgodny
Podpisany plik zapisuje bajty bez przeformatowania: każda zmiana po podpisie unieważnia podpis.
"""
import datetime
import os
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID
from lxml import etree
from signxml import XMLSigner, XMLVerifier, methods
from signxml.exceptions import InvalidCertificate, InvalidInput, InvalidSignature
from signxml.xades import XAdESDataObjectFormat, XAdESSigner, XAdESVerifier


def certyfikat(sciezka_klucza, sciezka_cert):
    klucz = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    nazwa = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Danaco Test"),
                       x509.NameAttribute(NameOID.COUNTRY_NAME, "PL")])
    teraz = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(nazwa).issuer_name(nazwa)
            .public_key(klucz.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(teraz).not_valid_after(teraz + datetime.timedelta(days=30))
            .sign(klucz, hashes.SHA256()))
    deskryptor = os.open(sciezka_klucza, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(deskryptor, "wb") as plik:
        plik.write(klucz.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                       serialization.NoEncryption()))
    with open(sciezka_cert, "wb") as plik:
        plik.write(cert.public_bytes(serialization.Encoding.PEM))
    print(f"certyfikat testowy: {sciezka_cert}, klucz: {sciezka_klucza} (600)")


def podpisz(we, wy, sciezka_klucza, sciezka_cert, xades):
    klucz, cert = open(sciezka_klucza, "rb").read(), open(sciezka_cert, "rb").read()
    dokument = etree.parse(we).getroot()
    if xades:
        podpisujacy = XAdESSigner(claimed_roles=["Wystawca"],
                                  data_object_format=XAdESDataObjectFormat(Description="Dokument",
                                                                           MimeType="text/xml"))
    else:
        podpisujacy = XMLSigner(method=methods.enveloped, signature_algorithm="rsa-sha256",
                                digest_algorithm="sha256")
    podpisany = podpisujacy.sign(dokument, key=klucz, cert=cert)
    with open(wy, "wb") as plik:
        plik.write(etree.tostring(podpisany, xml_declaration=True, encoding="UTF-8"))
    print(f"podpisano: {wy} ({'XAdES-BES' if xades else 'XML-DSig enveloped'})")


def weryfikuj(sciezka, sciezka_cert, xades):
    cert = open(sciezka_cert, "rb").read()
    try:
        if xades:
            wyniki = XAdESVerifier().verify(etree.parse(sciezka), x509_cert=cert, expect_references=3)
            podpisane = wyniki[0].signed_xml
        else:
            podpisane = XMLVerifier().verify(etree.parse(sciezka), x509_cert=cert).signed_xml
    except (InvalidSignature, InvalidCertificate, InvalidInput) as blad:
        print(f"podpis NIEZGODNY: {type(blad).__name__}: {blad}")
        return 2
    print(f"podpis zgodny; podpisany element: {etree.QName(podpisane).localname}")
    return 0


def main():
    argumenty = [a for a in sys.argv[1:] if a != "--xades"]
    xades = "--xades" in sys.argv
    if argumenty[:1] == ["cert"] and len(argumenty) == 3:
        certyfikat(argumenty[1], argumenty[2])
    elif argumenty[:1] == ["podpisz"] and len(argumenty) == 5:
        podpisz(*argumenty[1:], xades)
    elif argumenty[:1] == ["weryfikuj"] and len(argumenty) == 3:
        sys.exit(weryfikuj(argumenty[1], argumenty[2], xades))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-formaty` · danaco-id-0439 · plik `scripts/podpis_xml.py`
