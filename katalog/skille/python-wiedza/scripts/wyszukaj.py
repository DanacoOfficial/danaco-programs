# skill: python-wiedza
# danaco-id: danaco-id-0046
# program: python-wiedza
# plik: scripts/wyszukaj.py
"""Wyszukiwanie semantyczne po polsku: osadzenia MMLW, baza Qdrant w pamięci, opcjonalny filtr kategorii.

Użycie: python-wiedza wyszukaj.py DOKUMENTY ZAPYTANIE [-k N] [--kategoria NAZWA]
DOKUMENTY: plik UTF-8, wiersz „kategoria|tekst” (bez „|” kategoria = „ogólne”).
Wypisuje wiersze „podobieństwo<TAB>kategoria<TAB>tekst” od najlepszego oraz „wyników: N”.
"""
import argparse
import os
import sys

os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, FieldCondition, Filter, MatchValue, PointStruct, VectorParams
from sentence_transformers import SentenceTransformer

MODEL = "/danaco-nexus/danaco-programs/modele/tekst/mmlw-retrieval-roberta-large"
PRZEDROSTEK_ZAPYTANIA = "zapytanie: "


def wczytaj(sciezka):
    wpisy = []
    for wiersz in open(sciezka, encoding="utf-8"):
        wiersz = wiersz.strip()
        if not wiersz:
            continue
        kategoria, _, tekst = wiersz.rpartition("|")
        wpisy.append((kategoria.strip() or "ogólne", tekst.strip()))
    if not wpisy:
        sys.exit("plik dokumentów jest pusty")
    return wpisy


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dokumenty")
    ap.add_argument("zapytanie")
    ap.add_argument("-k", type=int, default=3)
    ap.add_argument("--kategoria")
    a = ap.parse_args()

    wpisy = wczytaj(a.dokumenty)
    model = SentenceTransformer(MODEL, device="cpu")
    wektory = model.encode([t for _, t in wpisy], normalize_embeddings=True)
    baza = QdrantClient(":memory:")
    baza.create_collection("dok", vectors_config=VectorParams(size=wektory.shape[1], distance=Distance.COSINE))
    baza.upsert("dok", points=[PointStruct(id=i, vector=w.tolist(), payload={"kategoria": k, "tekst": t})
                               for i, (w, (k, t)) in enumerate(zip(wektory, wpisy))])
    filtr = None
    if a.kategoria:
        filtr = Filter(must=[FieldCondition(key="kategoria", match=MatchValue(value=a.kategoria))])
    q = model.encode(PRZEDROSTEK_ZAPYTANIA + a.zapytanie, normalize_embeddings=True)
    wyniki = baza.query_points("dok", query=q.tolist(), limit=a.k, query_filter=filtr).points
    for p in wyniki:
        print(f"{p.score:.3f}\t{p.payload['kategoria']}\t{p.payload['tekst']}")
    print(f"wyników: {len(wyniki)}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-wiedza` · danaco-id-0046 · plik `scripts/wyszukaj.py`
