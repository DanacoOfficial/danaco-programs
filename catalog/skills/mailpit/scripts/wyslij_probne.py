#!/usr/bin/env python3
# skill: mailpit
# danaco-id: danaco-id-0301
# program: mailpit
# plik: scripts/wyslij_probne.py
"""Wysyła na wskazany port SMTP dwie wiadomości wzorcowe: dobrą (tekst i HTML, nagłówki, lang, alt,
List-Unsubscribe z One-Click) i słabą (tylko HTML z display:flex, bez Date i lang).
Użycie: wyslij_probne.py PORT_SMTP [dobra|slaba|obie]"""
import smtplib
import sys
from email.message import EmailMessage
from email.utils import formatdate, make_msgid

HTML_DOBRY = ('<!doctype html><html lang="pl"><body><table width="600"><tr><td>'
              '<h1>Dziękujemy za zamówienie nr 1024</h1><p>Suma: 499,99&nbsp;zł</p>'
              '<img src="https://example.com/logo.png" alt="Logo sklepu" width="120">'
              '</td></tr></table></body></html>')
HTML_SLABY = ('<html><body><div style="display:flex;position:absolute">'
              '<img src="https://example.com/baner.png"><video src="https://example.com/a.mp4"></video>'
              '<p>Promocja</p></div></body></html>')


def dobra():
    m = EmailMessage()
    m["From"] = "Sklep Danaco <sklep@example.com>"
    m["To"] = "jan@example.com"
    m["Subject"] = "Potwierdzenie zamówienia nr 1024"
    m["Date"] = formatdate(localtime=True)
    m["Message-ID"] = make_msgid(domain="example.com")
    m["List-Unsubscribe"] = "<mailto:wypisz@example.com>, <https://example.com/wypisz>"
    m["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
    m.set_content("Dziękujemy za zamówienie nr 1024.\nSuma: 499,99 zł")
    m.add_alternative(HTML_DOBRY, subtype="html")
    return m


def slaba():
    m = EmailMessage()
    m["From"] = "promocje@example.com"
    m["To"] = "jan@example.com"
    m["Subject"] = "Newsletter promocja"
    m.set_content(HTML_SLABY, subtype="html")
    return m


def main():
    port = int(sys.argv[1])
    wybor = sys.argv[2] if len(sys.argv) > 2 else "obie"
    wiadomosci = {"dobra": [dobra()], "slaba": [slaba()], "obie": [dobra(), slaba()]}[wybor]
    with smtplib.SMTP("127.0.0.1", port, timeout=30) as s:
        for m in wiadomosci:
            s.send_message(m)
    print(f"wyslano: {len(wiadomosci)}")


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mailpit` · danaco-id-0301 · plik `scripts/wyslij_probne.py`
