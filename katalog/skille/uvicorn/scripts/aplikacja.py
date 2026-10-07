# skill: uvicorn
# danaco-id: danaco-id-0359
# program: uvicorn
# plik: scripts/aplikacja.py
import asyncio
import time

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse
from starlette.routing import Route

OPOZNIENIE_S = 0.2
ZAKRES_PETLI_CPU = 2_000_000


async def zdrowie(zadanie):
    return JSONResponse({"status": "ok"})


async def czekaj_asynchronicznie(zadanie):
    await asyncio.sleep(OPOZNIENIE_S)
    return JSONResponse({"t": OPOZNIENIE_S})


async def czekaj_blokujaco(zadanie):
    time.sleep(OPOZNIENIE_S)
    return JSONResponse({"t": OPOZNIENIE_S})


def czekaj_w_puli_watkow(zadanie):
    time.sleep(OPOZNIENIE_S)
    return JSONResponse({"t": OPOZNIENIE_S})


def policz_sume():
    suma = 0
    for liczba in range(ZAKRES_PETLI_CPU):
        suma += liczba
    return suma


async def obliczenia_cpu(zadanie):
    return JSONResponse({"s": policz_sume()})


async def obliczenia_w_puli_watkow(zadanie):
    return JSONResponse({"s": await run_in_threadpool(policz_sume)})


app = Starlette(
    routes=[
        Route("/zdrowie", zdrowie),
        Route("/async", czekaj_asynchronicznie),
        Route("/blok", czekaj_blokujaco),
        Route("/sync", czekaj_w_puli_watkow),
        Route("/cpu", obliczenia_cpu),
        Route("/cpu-pula", obliczenia_w_puli_watkow),
    ]
)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `uvicorn` · danaco-id-0359 · plik `scripts/aplikacja.py`
