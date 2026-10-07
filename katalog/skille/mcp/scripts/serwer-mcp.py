# skill: mcp
# danaco-id: danaco-id-0041
# program: mcp
# plik: scripts/serwer-mcp.py
import logging
import sys

from mcp.server.fastmcp import FastMCP

logging.basicConfig(stream=sys.stderr, level=logging.WARNING)

STAWKI_VAT = (23, 8, 5, 0)

serwer = FastMCP("kalkulator-vat")


def sprawdz_stawke(stawka):
    if stawka not in STAWKI_VAT:
        raise ValueError(f"nieznana stawka VAT: {stawka}")


@serwer.tool(description="Przelicza kwotę netto na brutto według polskiej stawki VAT (23, 8, 5 lub 0 procent).")
def brutto(netto: float, stawka: int = 23) -> dict:
    sprawdz_stawke(stawka)
    vat = round(netto * stawka / 100, 2)
    return {"netto": netto, "vat": vat, "brutto": round(netto + vat, 2), "stawka": stawka}


@serwer.tool(description="Wyznacza kwotę netto z kwoty brutto dla polskiej stawki VAT (23, 8, 5 lub 0 procent).")
def netto_z_brutto(brutto_kwota: float, stawka: int = 23) -> dict:
    sprawdz_stawke(stawka)
    netto = round(brutto_kwota / (1 + stawka / 100), 2)
    return {"brutto": brutto_kwota, "vat": round(brutto_kwota - netto, 2), "netto": netto, "stawka": stawka}


@serwer.resource("stawki://vat")
def stawki() -> str:
    return "23 – podstawowa; 8 i 5 – obniżone; 0 – eksport/WDT"


if __name__ == "__main__":
    serwer.run()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mcp` · danaco-id-0041 · plik `scripts/serwer-mcp.py`
