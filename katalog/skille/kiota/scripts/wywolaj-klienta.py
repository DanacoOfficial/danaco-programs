#!/usr/bin/env python3
# skill: kiota
# danaco-id: danaco-id-0764
# program: kiota
# plik: scripts/wywolaj-klienta.py
"""Wywołuje GET /produkty/{id} klientem Pythona wygenerowanym przez kiota (klasa SklepKlient, przestrzeń klient).

Użycie: uv run --no-project --with microsoft-kiota-bundle python wywolaj-klienta.py ADRES ID
Uruchamiaj z PYTHONPATH wskazującym katalog, w którym leży wygenerowany pakiet klient/.
"""
import asyncio
import sys

from kiota_abstractions.authentication.anonymous_authentication_provider import AnonymousAuthenticationProvider
from kiota_http.httpx_request_adapter import HttpxRequestAdapter

from klient.sklep_klient import SklepKlient


async def main():
    adapter = HttpxRequestAdapter(AnonymousAuthenticationProvider())
    adapter.base_url = sys.argv[1]
    produkt = await SklepKlient(adapter).produkty.by_id(int(sys.argv[2])).get()
    print(type(produkt).__name__, produkt.id, produkt.nazwa)


if __name__ == "__main__":
    asyncio.run(main())
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `kiota` · danaco-id-0764 · plik `scripts/wywolaj-klienta.py`
