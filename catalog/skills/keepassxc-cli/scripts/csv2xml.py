# skill: keepassxc-cli
# danaco-id: danaco-id-0069
# program: keepassxc-cli
# plik: scripts/csv2xml.py
#
# Konwersja CSV (kolumny: grupa,tytul,login,haslo,url,notatki; UTF-8) do XML KeePass 2
# dla `keepassxc-cli import`.
# Użycie: python3 csv2xml.py dane.csv wynik.xml  (albo - w potoku: XML z hasłami nie trafia na dysk).
import base64
import csv
import sys
import uuid
from xml.sax.saxutils import escape


def nowy_identyfikator():
    return base64.b64encode(uuid.uuid4().bytes).decode()


def pole(klucz, wartosc, chronione=False):
    atrybut = ' ProtectInMemory="True"' if chronione else ""
    return "<String><Key>%s</Key><Value%s>%s</Value></String>" % (klucz, atrybut, escape(wartosc))


def wpis(wiersz):
    return (
        "<Entry><UUID>%s</UUID>" % nowy_identyfikator()
        + pole("Title", wiersz["tytul"])
        + pole("UserName", wiersz["login"])
        + pole("Password", wiersz["haslo"], True)
        + pole("URL", wiersz["url"])
        + pole("Notes", wiersz["notatki"])
        + "</Entry>"
    )


def wczytaj_grupy(sciezka):
    grupy = {}
    with open(sciezka, encoding="utf-8", newline="") as plik:
        for wiersz in csv.DictReader(plik):
            grupy.setdefault(wiersz["grupa"], []).append(wiersz)
    return grupy


def zbuduj_xml(grupy):
    linie = [
        '<?xml version="1.0" encoding="utf-8" standalone="yes"?>',
        "<KeePassFile><Meta><Generator>csv2xml</Generator></Meta><Root>",
        "<Group><UUID>%s</UUID><Name>Hasła</Name>" % nowy_identyfikator(),
    ]
    for nazwa, wpisy in grupy.items():
        linie.append("<Group><UUID>%s</UUID><Name>%s</Name>" % (nowy_identyfikator(), escape(nazwa)))
        linie.extend(wpis(wiersz) for wiersz in wpisy)
        linie.append("</Group>")
    linie.append("</Group></Root></KeePassFile>")
    return "\n".join(linie)


def main():
    if len(sys.argv) != 3:
        sys.exit("użycie: csv2xml.py dane.csv wynik.xml")
    xml = zbuduj_xml(wczytaj_grupy(sys.argv[1]))
    if sys.argv[2] == "-":
        sys.stdout.write(xml)
        return
    with open(sys.argv[2], "w", encoding="utf-8") as plik:
        plik.write(xml)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `keepassxc-cli` · danaco-id-0069 · plik `scripts/csv2xml.py`
