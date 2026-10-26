# skill: sd-cpp-serwer
# danaco-id: danaco-id-0048
# program: sd-cpp-serwer
# plik: scripts/klient.py
import argparse
import base64
import json
import time
import urllib.request

p = argparse.ArgumentParser(description="Klient API sd-cpp-serwer: sdapi, openai albo zadanie asynchroniczne sdcpp.")
p.add_argument("api", choices=["sdapi", "openai", "zadanie"])
p.add_argument("opis")
p.add_argument("--port", type=int, default=1234)
p.add_argument("--rozmiar", type=int, default=256)
p.add_argument("--kroki", type=int, default=4)
p.add_argument("--cfg", type=float, default=1.0)
p.add_argument("--ziarno", type=int, default=11)
p.add_argument("-o", "--wyjscie", default="obraz.png")
a = p.parse_args()
baza = f"http://127.0.0.1:{a.port}"


def zapytanie(sciezka, dane=None):
    zadanie = urllib.request.Request(baza + sciezka, data=json.dumps(dane).encode() if dane else None,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(zadanie, timeout=900) as odp:
        return json.load(odp)


start = time.time()
if a.api == "sdapi":
    wynik = zapytanie("/sdapi/v1/txt2img", {"prompt": a.opis, "width": a.rozmiar, "height": a.rozmiar,
                                            "steps": a.kroki, "cfg_scale": a.cfg, "seed": a.ziarno})
    obraz = wynik["images"][0]
elif a.api == "openai":
    dodatki = {"sample_params": {"sample_steps": a.kroki, "guidance": {"txt_cfg": a.cfg}}, "seed": a.ziarno}
    opis = f"{a.opis} <sd_cpp_extra_args>{json.dumps(dodatki)}</sd_cpp_extra_args>"
    wynik = zapytanie("/v1/images/generations", {"prompt": opis, "n": 1, "size": f"{a.rozmiar}x{a.rozmiar}",
                                                 "output_format": "png"})
    obraz = wynik["data"][0]["b64_json"]
else:
    zgloszenie = zapytanie("/sdcpp/v1/img_gen", {"prompt": a.opis, "width": a.rozmiar, "height": a.rozmiar,
                                                 "seed": a.ziarno, "sample_params": {"sample_steps": a.kroki,
                                                 "guidance": {"txt_cfg": a.cfg}}, "output_format": "png"})
    print("zadanie:", zgloszenie["id"], zgloszenie["status"])
    while True:
        stan = zapytanie(zgloszenie["poll_url"])
        if stan["status"] in ("completed", "failed", "cancelled"):
            break
        time.sleep(2)
    if stan["status"] != "completed":
        raise SystemExit(f"zadanie zakończone stanem {stan['status']}: {stan.get('error')}")
    obraz = stan["result"]["images"][0]["b64_json"]
with open(a.wyjscie, "wb") as f:
    f.write(base64.b64decode(obraz))
print(f"{a.api}: zapisano {a.wyjscie} w {time.time() - start:.1f} s")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `sd-cpp-serwer` · danaco-id-0048 · plik `scripts/klient.py`
