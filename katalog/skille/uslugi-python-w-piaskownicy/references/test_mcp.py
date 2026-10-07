"""Test serwera MCP przez prawdziwego klienta stdio: lista narzędzi, wywołanie, błąd, zasób."""
import asyncio, sys, json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main(skrypt):
    p = StdioServerParameters(command=sys.executable, args=[skrypt])
    async with stdio_client(p) as (r, w):
        async with ClientSession(r, w) as s:
            info = await s.initialize()
            print("serwer:", info.serverInfo.name)
            narz = await s.list_tools()
            for t in narz.tools:
                print("narzędzie:", t.name, "| opis:", t.description, "| schemat:", json.dumps(t.inputSchema["properties"], ensure_ascii=False))
            w1 = await s.call_tool("brutto", {"netto": 100})
            print("wynik:", w1.content[0].text, "isError:", w1.isError)
            w2 = await s.call_tool("brutto", {"netto": 100, "stawka": 7})
            print("błąd:", w2.content[0].text, "isError:", w2.isError)
            z = await s.read_resource("stawki://vat")
            print("zasób:", z.contents[0].text)

asyncio.run(main(sys.argv[1]))
