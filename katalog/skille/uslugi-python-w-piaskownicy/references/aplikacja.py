import asyncio, time
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.concurrency import run_in_threadpool

async def zdrowie(r): return JSONResponse({"status": "ok"})
async def czekaj_async(r):            # poprawnie: oddaje pętlę zdarzeń
    await asyncio.sleep(0.2); return JSONResponse({"t": 0.2})
async def czekaj_blok(r):             # BŁĄD: blokuje całą pętlę zdarzeń
    time.sleep(0.2); return JSONResponse({"t": 0.2})
def czekaj_sync(r):                    # zwykła funkcja: Starlette uruchomi ją w puli wątków
    time.sleep(0.2); return JSONResponse({"t": 0.2})
def _licz():
    s = 0
    for i in range(2_000_000): s += i
    return s
async def cpu(r): return JSONResponse({"s": _licz()})
app = Starlette(routes=[Route("/zdrowie", zdrowie), Route("/async", czekaj_async), Route("/blok", czekaj_blok),
                        Route("/sync", czekaj_sync), Route("/cpu", cpu)])
