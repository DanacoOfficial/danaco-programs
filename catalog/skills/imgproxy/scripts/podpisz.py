# skill: imgproxy
# danaco-id: danaco-id-0971
# program: imgproxy
# plik: scripts/podpisz.py
import argparse
import base64
import hashlib
import hmac

parser = argparse.ArgumentParser(
    description="Podpis adresu imgproxy: HMAC-SHA256(klucz, sól + ścieżka), zapis base64url bez dopełnienia. "
    "Wynik to ścieżka do doklejenia po adresie serwera, np. http://127.0.0.1:PORT$(podpisz.py ...).")
parser.add_argument("klucz", help="IMGPROXY_KEY w zapisie szesnastkowym")
parser.add_argument("sol", help="IMGPROXY_SALT w zapisie szesnastkowym")
parser.add_argument("sciezka", help="opcje i źródło od ukośnika, np. /rs:fit:800:0/plain/local:///foto.jpg@webp")
args = parser.parse_args()
if not args.sciezka.startswith("/"):
    parser.error("ścieżka musi zaczynać się od ukośnika")
try:
    klucz, sol = bytes.fromhex(args.klucz), bytes.fromhex(args.sol)
except ValueError:
    parser.error("klucz i sól muszą być zapisane szesnastkowo (openssl rand -hex 32)")
podpis = hmac.new(klucz, sol + args.sciezka.encode(), hashlib.sha256).digest()
print("/" + base64.urlsafe_b64encode(podpis).rstrip(b"=").decode() + args.sciezka)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `imgproxy` · danaco-id-0971 · plik `scripts/podpisz.py`
