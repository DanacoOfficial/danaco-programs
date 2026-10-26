#!/bin/bash
# skill: radicale
# danaco-id: danaco-id-0330
# program: radicale
# plik: scripts/ksiazka-adresowa.sh
# Użycie: bash ksiazka-adresowa.sh URL UZYTKOWNIK HASLO [NAZWA_KOLEKCJI]
# Zakłada książkę adresową (MKCOL z zasobem addressbook) w przestrzeni użytkownika i zapisuje w niej jeden kontakt vCard.
# Wypisuje kody odpowiedzi: mkcol=201 put=201 oraz pierwszy wiersz FN odczytanego kontaktu.
set -eu

adres="${1:?podaj adres serwera, na przyklad http://127.0.0.1:PORT}"
uzytkownik="${2:?podaj uzytkownika}"
haslo="${3:?podaj haslo}"
kolekcja="${4:-kontakty}"
sciezka="$adres/$uzytkownik/$kolekcja/"

tworzenie='<?xml version="1.0" encoding="UTF-8" ?>
<create xmlns="DAV:" xmlns:CR="urn:ietf:params:xml:ns:carddav">
  <set><prop>
    <resourcetype><collection /><CR:addressbook /></resourcetype>
    <displayname>Kontakty</displayname>
  </prop></set>
</create>'

kod_mkcol="$(curl -sS -u "$uzytkownik:$haslo" -X MKCOL -H 'Content-Type: application/xml' --data "$tworzenie" \
    -o /dev/null -w '%{http_code}' "$sciezka")"
echo "mkcol=$kod_mkcol"

kontakt="$(printf '%s\r\n' BEGIN:VCARD VERSION:3.0 UID:kontakt-1@danaco 'FN:Jan Kowalski' 'N:Kowalski;Jan;;;' \
    EMAIL:jan@przyklad.pl END:VCARD)"
kod_put="$(curl -sS -u "$uzytkownik:$haslo" -X PUT -H 'Content-Type: text/vcard' --data-binary "$kontakt" \
    -o /dev/null -w '%{http_code}' "${sciezka}kontakt-1.vcf")"
echo "put=$kod_put"

curl -sS -u "$uzytkownik:$haslo" "${sciezka}kontakt-1.vcf" | grep -m 1 '^FN:'

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `radicale` · danaco-id-0330 · plik `scripts/ksiazka-adresowa.sh`
