"""Serwer MCP z jednym narzędziem i jednym zasobem (stdio). Uruchamia go klient – nie startuj ręcznie."""
from mcp.server.fastmcp import FastMCP
mcp = FastMCP("kalkulator-vat")

@mcp.tool()
def brutto(netto: float, stawka: int = 23) -> dict:
    """Przelicza kwotę netto na brutto wg polskiej stawki VAT (23, 8, 5 lub 0 %)."""
    if stawka not in (23, 8, 5, 0):
        raise ValueError(f"nieznana stawka VAT: {stawka}")
    vat = round(netto * stawka / 100, 2)
    return {"netto": netto, "vat": vat, "brutto": round(netto + vat, 2), "stawka": stawka}

@mcp.resource("stawki://vat")
def stawki() -> str:
    return "23 – podstawowa; 8 i 5 – obniżone; 0 – eksport/WDT"

if __name__ == "__main__":
    mcp.run()
