# skill: httpx
# danaco-id: danaco-id-0282
# program: httpx
# plik: scripts/pobierz-wiele.py
"""Pobiera wiele adresów równolegle (httpx.AsyncClient) z limitem jednoczesnych połączeń i ponowieniami.

Użycie: python-wiedza pobierz-wiele.py LISTA_ADRESÓW KATALOG [--rownolegle N] [--limit S]
Wypisuje wiersz TSV na adres: kod, bajty, czas, adres; błędy sieci jako kod 0 z nazwą wyjątku.
Kod wyjścia 1, gdy choć jeden adres nie dał 2xx.
"""

import argparse
import asyncio
import hashlib
import pathlib
import sys
import time

import httpx

parser = argparse.ArgumentParser()
parser.add_argument("lista")
parser.add_argument("katalog")
parser.add_argument("--rownolegle", type=int, default=4)
parser.add_argument("--limit", type=float, default=15)
arg = parser.parse_args()
adresy = [w.strip() for w in open(arg.lista, encoding="utf-8") if w.strip() and not w.startswith("#")]
katalog = pathlib.Path(arg.katalog)
katalog.mkdir(parents=True, exist_ok=True)


async def pobierz(klient, semafor, adres):
    async with semafor:
        start = time.monotonic()
        try:
            odp = await klient.get(adres)
        except httpx.HTTPError as blad:
            return 0, 0, time.monotonic() - start, adres, type(blad).__name__
        nazwa = hashlib.sha1(adres.encode()).hexdigest()[:12]
        (katalog / nazwa).write_bytes(odp.content)
        return odp.status_code, len(odp.content), time.monotonic() - start, adres, nazwa


async def main():
    semafor = asyncio.Semaphore(arg.rownolegle)
    transport = httpx.AsyncHTTPTransport(retries=2)
    async with httpx.AsyncClient(transport=transport, timeout=arg.limit, follow_redirects=True) as klient:
        wyniki = await asyncio.gather(*(pobierz(klient, semafor, a) for a in adresy))
    bledy = 0
    for kod, bajty, czas, adres, plik in wyniki:
        print(f"{kod}\t{bajty}\t{czas:.2f}\t{adres}\t{plik}")
        bledy += not 200 <= kod < 300
    return 1 if bledy else 0


sys.exit(asyncio.run(main()))
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `httpx` · danaco-id-0282 · plik `scripts/pobierz-wiele.py`
