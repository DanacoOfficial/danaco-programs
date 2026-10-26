#!/usr/bin/env python3
# skill: acestep-ace-server
# danaco-id: danaco-id-0476
# program: acestep-ace-server
# plik: scripts/multipart.py
"""Rozpakowuje odpowiedź multipart/mixed z /synth serwera acestep-ace-server (audio i latent).

Użycie: python3 multipart.py ODPOWIEDZ.bin NAGLOWKI.txt KATALOG
NAGLOWKI.txt to plik z `curl -D`. Każda część trafia do KATALOG/czescN.<rozszerzenie>; skrypt wypisuje
ścieżkę, typ i rozmiar części. Część audio/mpeg albo audio/wav to nagranie, application/octet-stream
to latent VAE do kolejnych zadań (cover, repaint).
"""
import email
import os
import sys

ROZSZERZENIA = {"audio/mpeg": "mp3", "audio/wav": "wav", "audio/x-wav": "wav"}


def main():
    if len(sys.argv) != 4:
        sys.exit("Użycie: multipart.py ODPOWIEDZ.bin NAGLOWKI.txt KATALOG")
    with open(sys.argv[2], encoding="latin-1") as plik:
        typy = [w.split(":", 1)[1].strip() for w in plik.read().splitlines() if w.lower().startswith("content-type:")]
    if not typy:
        sys.exit("brak nagłówka Content-Type")
    with open(sys.argv[1], "rb") as plik:
        wiadomosc = email.message_from_bytes(b"Content-Type: " + typy[-1].encode() + b"\r\n\r\n" + plik.read())
    os.makedirs(sys.argv[3], exist_ok=True)
    for numer, czesc in enumerate(wiadomosc.walk()):
        if czesc.is_multipart():
            continue
        typ = czesc.get_content_type()
        dane = czesc.get_payload(decode=True)
        sciezka = os.path.join(sys.argv[3], f"czesc{numer}.{ROZSZERZENIA.get(typ, 'bin')}")
        with open(sciezka, "wb") as wynik:
            wynik.write(dane)
        print(sciezka, typ, len(dane))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `acestep-ace-server` · danaco-id-0476 · plik `scripts/multipart.py`
