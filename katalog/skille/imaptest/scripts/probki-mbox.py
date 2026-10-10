#!/usr/bin/env python3
# skill: imaptest
# danaco-id: danaco-id-1266
# program: imaptest
# plik: scripts/probki-mbox.py
"""Zapisuje plik mbox z wiadomościami testowymi (zakończenia CRLF), którego wymaga imaptest w parametrze mbox=."""
import argparse


def wiadomosc(numer, linie):
    naglowek = (
        "From nadawca@example.test Sat Oct 10 12:00:00 2026\r\n"
        "From: Nadawca <nadawca@example.test>\r\n"
        "To: Odbiorca <odbiorca@example.test>\r\n"
        f"Subject: Wiadomość próbna {numer}\r\n"
        f"Date: Sat, 10 Oct 2026 12:00:{numer % 60:02d} +0000\r\n"
        f"Message-ID: <proba{numer}@example.test>\r\n"
        "MIME-Version: 1.0\r\n"
        "Content-Type: text/plain; charset=utf-8\r\n"
        "Content-Transfer-Encoding: 8bit\r\n\r\n"
    )
    return naglowek + f"Treść wiadomości numer {numer}.\r\n" + "Linia wypełniająca.\r\n" * linie + "\r\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plik")
    parser.add_argument("--ile", type=int, default=30)
    parser.add_argument("--linie", type=int, default=20, help="długość treści wiadomości w liniach")
    argumenty = parser.parse_args()
    with open(argumenty.plik, "w", encoding="utf-8", newline="") as plik:
        for numer in range(argumenty.ile):
            plik.write(wiadomosc(numer, argumenty.linie))
    print(f"zapisano {argumenty.ile} wiadomości do {argumenty.plik}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `imaptest` · danaco-id-1266 · plik `scripts/probki-mbox.py`
