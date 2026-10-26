# skill: mcp
# danaco-id: danaco-id-0041
# program: mcp
# plik: scripts/test-mcp.py
"""Test serwera MCP prawdziwym klientem stdio: initialize, lista narzędzi, wywołanie poprawne,
wywołanie błędne i odczyt zasobu. Użycie: python test-mcp.py SCIEZKA_DO_SERWERA.py"""
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def sprawdz_serwer(skrypt):
    parametry = StdioServerParameters(command=sys.executable, args=[skrypt])
    async with stdio_client(parametry) as (odczyt, zapis):
        async with ClientSession(odczyt, zapis) as sesja:
            informacje = await sesja.initialize()
            print("serwer:", informacje.serverInfo.name)

            narzedzia = await sesja.list_tools()
            for narzedzie in narzedzia.tools:
                schemat = json.dumps(narzedzie.inputSchema["properties"], ensure_ascii=False)
                print("narzędzie:", narzedzie.name, "| opis:", narzedzie.description, "| schemat:", schemat)

            poprawne = await sesja.call_tool("brutto", {"netto": 100})
            print("wynik:", poprawne.content[0].text, "isError:", poprawne.isError)

            odwrotne = await sesja.call_tool("netto_z_brutto", {"brutto_kwota": 123})
            print("odwrotnie:", odwrotne.content[0].text, "isError:", odwrotne.isError)

            bledne = await sesja.call_tool("brutto", {"netto": 100, "stawka": 7})
            print("błąd:", bledne.content[0].text, "isError:", bledne.isError)

            zasob = await sesja.read_resource("stawki://vat")
            print("zasób:", zasob.contents[0].text)


if len(sys.argv) != 2:
    sys.exit("użycie: test-mcp.py SCIEZKA_DO_SERWERA.py")
asyncio.run(sprawdz_serwer(sys.argv[1]))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mcp` · danaco-id-0041 · plik `scripts/test-mcp.py`
