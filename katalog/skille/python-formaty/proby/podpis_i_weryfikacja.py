import datetime
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from signxml import XMLSigner, XMLVerifier
import lxml.etree as etree

# klucz + samopodpisany certyfikat X.509
klucz = rsa.generate_private_key(public_exponent=65537, key_size=2048)
nazwa = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, u"danaco-test")])
cert = (x509.CertificateBuilder()
        .subject_name(nazwa).issuer_name(nazwa)
        .public_key(klucz.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
        .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1))
        .sign(klucz, hashes.SHA256()))

klucz_pem = klucz.private_bytes(serialization.Encoding.PEM,
                                  serialization.PrivateFormat.PKCS8,
                                  serialization.NoEncryption())
cert_pem = cert.public_bytes(serialization.Encoding.PEM)

dane = etree.fromstring("<danaco><wartosc>123</wartosc></danaco>")
podpisany = XMLSigner().sign(dane, key=klucz_pem, cert=cert_pem)
print("Podpisano, ma KeyInfo:", b"X509Certificate" in etree.tostring(podpisany))

# weryfikacja przeciwko temu samemu certyfikatowi (self-signed, wiec ca_pem_file = sam cert)
wynik = XMLVerifier().verify(podpisany, x509_cert=cert_pem)
print("Zweryfikowano OK, typ wyniku:", type(wynik).__name__)
print("Podpisane dane (fragment):", etree.tostring(wynik.signed_xml)[:60])

# manipulacja - test negatywny
zepsuty = etree.fromstring(etree.tostring(podpisany).replace(b"123", b"999"))
try:
    XMLVerifier().verify(zepsuty, x509_cert=cert_pem)
    print("BLAD: manipulacja nie zostala wykryta!")
except Exception as e:
    print("Manipulacja poprawnie wykryta:", type(e).__name__)
