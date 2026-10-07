# skill: mitmdump · danaco-id: danaco-id-0071 · program: mitmdump · plik: scripts/awarie.py
import asyncio

from mitmproxy import ctx, http


def load(loader):
    loader.add_option(
        name="awaria_prefiks",
        typespec=str,
        default="/awaria",
        help="Ścieżki zaczynające się od tego prefiksu dostają odpowiedź 503 bez kontaktu z celem",
    )
    loader.add_option(
        name="wolno_prefiks",
        typespec=str,
        default="/wolno",
        help="Ścieżki zaczynające się od tego prefiksu są opóźniane",
    )
    loader.add_option(
        name="opoznienie_s",
        typespec=int,
        default=2,
        help="Opóźnienie w sekundach dla ścieżek z prefiksem wolno_prefiks",
    )


async def request(flow: http.HTTPFlow):
    sciezka = flow.request.path
    if sciezka.startswith(ctx.options.wolno_prefiks):
        await asyncio.sleep(ctx.options.opoznienie_s)
    if sciezka.startswith(ctx.options.awaria_prefiks):
        flow.response = http.Response.make(
            503,
            b'{"blad":"symulowana awaria"}',
            {"Content-Type": "application/json", "Retry-After": "5"},
        )

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mitmdump` · danaco-id-0071 · plik `scripts/awarie.py`
