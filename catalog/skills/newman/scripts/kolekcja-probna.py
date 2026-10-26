#!/usr/bin/env python3
# skill: newman
# danaco-id: danaco-id-1040
# program: newman
# plik: scripts/kolekcja-probna.py
# Zapisuje w bieżącym katalogu kolekcję Postmana (kolekcja.json) i środowisko (srodowisko.json) dla serwer-probny.py.
# Użycie: kolekcja-probna.py PORT
import json
import sys

port = sys.argv[1]


def test(*wiersze):
    return [{"listen": "test", "script": {"type": "text/javascript", "exec": list(wiersze)}}]


kolekcja = {
    "info": {"name": "Sklep API", "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "variable": [{"key": "baseUrl", "value": f"http://127.0.0.1:{port}"}],
    "item": [
        {"name": "Produkty", "item": [{
            "name": "Lista produktów",
            "request": {"method": "GET", "url": "{{baseUrl}}/api/produkty"},
            "event": test(
                "pm.test('status 200', () => pm.response.to.have.status(200));",
                "pm.test('20 produktów', () => pm.expect(pm.response.json()).to.have.length(20));",
                "pm.environment.set('pierwszyId', pm.response.json()[0].id);",
            ),
        }]},
        {"name": "Koszyk", "item": [{
            "name": "Dodaj do koszyka",
            "request": {
                "method": "POST", "url": "{{baseUrl}}/api/koszyk",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {"mode": "raw", "raw": "{\"id\": {{pierwszyId}}, \"ilosc\": {{ilosc}}}"},
            },
            "event": test("pm.test('status 201', () => pm.response.to.have.status(201));"),
        }]},
    ],
}
srodowisko = {"name": "lokalne", "values": [
    {"key": "ilosc", "value": "2", "enabled": True},
    {"key": "pierwszyId", "value": "0", "enabled": True},
]}
json.dump(kolekcja, open("kolekcja.json", "w"), ensure_ascii=False, indent=1)
json.dump(srodowisko, open("srodowisko.json", "w"), ensure_ascii=False, indent=1)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `newman` · danaco-id-1040 · plik `scripts/kolekcja-probna.py`
