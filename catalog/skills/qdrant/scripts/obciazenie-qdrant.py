# skill: qdrant
# danaco-id: danaco-id-0202
# program: qdrant
# plik: scripts/obciazenie-qdrant.py
import argparse
import json
import random
import time
import urllib.request

NAZWA_KOLEKCJI = "obciazenie"
LICZBA_SRODKOW = 50
WIELKOSC_PARTII = 500


def zapytaj(port, metoda, sciezka, tresc=None):
    dane = json.dumps(tresc).encode("utf-8") if tresc is not None else None
    zadanie = urllib.request.Request(
        f"http://127.0.0.1:{port}{sciezka}", data=dane, method=metoda, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(zadanie, timeout=120) as odpowiedz:
        return json.load(odpowiedz)


def losowy_wektor(rng, srodek, szum):
    return [wartosc + rng.gauss(0, szum) for wartosc in srodek]


def zaimportuj(port, rng, srodki, liczba, wymiar):
    zapytaj(port, "PUT", f"/collections/{NAZWA_KOLEKCJI}", {"vectors": {"size": wymiar, "distance": "Cosine"}})
    poczatek = time.monotonic()
    for start in range(0, liczba, WIELKOSC_PARTII):
        punkty = [
            {"id": numer, "vector": losowy_wektor(rng, rng.choice(srodki), 0.3), "payload": {"klient": numer % 100}}
            for numer in range(start, min(start + WIELKOSC_PARTII, liczba))
        ]
        zapytaj(port, "PUT", f"/collections/{NAZWA_KOLEKCJI}/points?wait=true", {"points": punkty})
    return time.monotonic() - poczatek


def zmierz_zapytania(port, rng, srodki, zapytania, k):
    czasy, trafienia = [], 0
    for _ in range(zapytania):
        wektor = losowy_wektor(rng, rng.choice(srodki), 0.3)
        poczatek = time.monotonic()
        wynik = zapytaj(port, "POST", f"/collections/{NAZWA_KOLEKCJI}/points/search", {"vector": wektor, "limit": k})
        czasy.append((time.monotonic() - poczatek) * 1000)
        wzorzec = zapytaj(
            port, "POST", f"/collections/{NAZWA_KOLEKCJI}/points/search",
            {"vector": wektor, "limit": k, "params": {"exact": True}},
        )
        znalezione = {punkt["id"] for punkt in wynik["result"]}
        trafienia += len(znalezione & {punkt["id"] for punkt in wzorzec["result"]})
    return sum(czasy) / len(czasy), trafienia / (zapytania * k)


def main():
    parser = argparse.ArgumentParser(description="Import wektorów losowych i pomiar zapytań w Qdrant")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--punkty", type=int, default=2000)
    parser.add_argument("--wymiar", type=int, default=32)
    parser.add_argument("--zapytania", type=int, default=20)
    parser.add_argument("--k", type=int, default=10)
    argumenty = parser.parse_args()
    rng = random.Random(7)
    srodki = [[rng.gauss(0, 1) for _ in range(argumenty.wymiar)] for _ in range(LICZBA_SRODKOW)]
    czas_importu = zaimportuj(argumenty.port, rng, srodki, argumenty.punkty, argumenty.wymiar)
    print(f"zaimportowano: {argumenty.punkty} punktów w {czas_importu:.1f} s")
    kolekcja = zapytaj(argumenty.port, "GET", f"/collections/{NAZWA_KOLEKCJI}")["result"]
    print(f"punkty w kolekcji: {kolekcja['points_count']}, zaindeksowane wektory: {kolekcja['indexed_vectors_count']}")
    sredni_czas, recall = zmierz_zapytania(argumenty.port, rng, srodki, argumenty.zapytania, argumenty.k)
    print(f"średni czas zapytania: {sredni_czas:.1f} ms")
    print(f"recall@{argumenty.k}: {recall:.3f}")


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `qdrant` · danaco-id-0202 · plik `scripts/obciazenie-qdrant.py`
