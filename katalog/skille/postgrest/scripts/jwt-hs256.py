# skill: postgrest
# danaco-id: danaco-id-0192
# program: postgrest
# plik: scripts/jwt-hs256.py
import base64
import hashlib
import hmac
import json
import sys
import time


def b64(dane):
    return base64.urlsafe_b64encode(dane).rstrip(b"=").decode()


def token(sekret, sub, rola, ttl):
    naglowek = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    tresc = b64(json.dumps({"role": rola, "sub": sub, "exp": int(time.time()) + ttl}).encode())
    podpis = hmac.new(sekret.encode(), f"{naglowek}.{tresc}".encode(), hashlib.sha256).digest()
    return f"{naglowek}.{tresc}.{b64(podpis)}"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("użycie: jwt-hs256.py PLIK_SEKRETU SUB [ROLA] [SEKUNDY]; ujemne SEKUNDY dają token wygasły")
    with open(sys.argv[1], encoding="utf-8") as plik:
        sekret = plik.read().strip()
    rola = sys.argv[3] if len(sys.argv) > 3 else "klient"
    ttl = int(sys.argv[4]) if len(sys.argv) > 4 else 3600
    print(token(sekret, sys.argv[2], rola, ttl))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `postgrest` · danaco-id-0192 · plik `scripts/jwt-hs256.py`
