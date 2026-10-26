# skill: imgproxy
# danaco-id: danaco-id-0971
# program: imgproxy
# plik: scripts/znak-wodny.py
import argparse
import struct
import zlib

parser = argparse.ArgumentParser(description="Próbny znak wodny: jednolity, półprzezroczysty prostokąt PNG RGBA.")
parser.add_argument("wyjscie", nargs="?", default="znak.png", help="plik PNG do zapisania")
parser.add_argument("--szer", type=int, default=120, help="szerokość w pikselach")
parser.add_argument("--wys", type=int, default=40, help="wysokość w pikselach")
parser.add_argument("--alfa", type=int, default=160, help="krycie 0-255")
args = parser.parse_args()

piksel = bytes((255, 255, 255, max(0, min(255, args.alfa))))
dane = b"".join(b"\x00" + piksel * args.szer for _ in range(args.wys))


def blok(typ, tresc):
    return struct.pack(">I", len(tresc)) + typ + tresc + struct.pack(">I", zlib.crc32(typ + tresc) & 0xFFFFFFFF)


naglowek = struct.pack(">IIBBBBB", args.szer, args.wys, 8, 6, 0, 0, 0)
with open(args.wyjscie, "wb") as plik:
    plik.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", naglowek) + blok(b"IDAT", zlib.compress(dane)) + blok(b"IEND", b""))
print(args.wyjscie)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `imgproxy` · danaco-id-0971 · plik `scripts/znak-wodny.py`
