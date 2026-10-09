#!/usr/bin/env python3
"""Klient ComfyUI do pracy wsadowej: start serwera z limitem wątków, wysłanie grafu z podmianą
parametrów, czekanie, lista wyników i czasy – bez przeglądarki.

Użycie:
  comfy.py start KATALOG [--port 19070] [--watki 8]          # serwer w tle (PID w KATALOG/server.pid)
  comfy.py uruchom GRAF.json [--port 19070] [--ustaw 5.text="…"] [--ustaw 8.seed=7] [--ziarna 1,2,3]
                                [--wejscie plik.png] [--limit 1800]
  comfy.py stop KATALOG
  comfy.py modele [--port 19070] [TYP]                        # np. unet_gguf, clip_gguf, vae, rmbg
  comfy.py wezel KLASA [--port 19070]                         # wejścia węzła (object_info)

--ustaw ID.pole=wartość  – podmiana wejścia węzła (liczby rozpoznawane automatycznie); można wiele razy.
--ziarna 1,2,3           – ta sama praca dla kilku ziaren (pole `seed` pierwszego KSampler); każdy wynik osobno.
--wejscie plik           – kopiuje plik do KATALOG/input serwera i ustawia go w węzłach LoadImage.
Wyjście: dla każdego zadania „status, czas, pliki” + czas na krok z logu serwera, jeśli dostępny.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

PROGRAM = "/danaco-nexus/danaco-programs/obraz/comfyui/program"


def api(port, sciezka, dane=None, czas=30):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{sciezka}",
                                 data=json.dumps(dane).encode() if dane is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=czas) as r:
        return json.loads(r.read() or b"{}")


def start(a):
    k = os.path.abspath(a.katalog)
    for d in ("output", "temp", "input", "user"):
        os.makedirs(os.path.join(k, d), exist_ok=True)
    env = dict(os.environ)
    # torch na CPU bierze wszystkie rdzenie – na serwerze współdzielonym limit wątków
    for z in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        env[z] = str(a.watki)
    log = open(os.path.join(k, "server.log"), "w")
    # nakładka bin/comfyui: --cpu, --listen 127.0.0.1, katalogi output/temp/input/user i baza SQLite
    # (--database-url) w COMFYUI_KATALOG – nic nie trafia do instalacji (root, tylko do odczytu)
    env["COMFYUI_KATALOG"] = k
    p = subprocess.Popen(["nice", "-n", "19", "ionice", "-c3", "/danaco-nexus/danaco-programs/bin/comfyui",
                          "--port", str(a.port)],
                         cwd=k, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    open(os.path.join(k, "server.pid"), "w").write(str(p.pid))
    json.dump({"port": a.port, "katalog": k}, open(os.path.join(k, "serwer.json"), "w"))
    t0 = time.time()
    while time.time() - t0 < 240:
        try:
            s = api(a.port, "/system_stats", czas=3)
            print(f"gotowy po {time.time() - t0:.0f} s, PID {p.pid}, ComfyUI {s['system']['comfyui_version']}, "
                  f"wątki {a.watki}, RAM wolny {s['system']['ram_free'] / 2**30:.0f} GB")
            return
        except Exception:
            if p.poll() is not None:
                sys.exit(f"serwer zakończył się – log: {k}/server.log")
            time.sleep(2)
    sys.exit("serwer nie odpowiedział w 240 s")


def stop(a):
    pid = int(open(os.path.join(a.katalog, "server.pid")).read())
    try:
        os.killpg(pid, 15)
    except ProcessLookupError:
        pass
    print(f"zatrzymano PID {pid}")


def wartosc(v):
    for t in (int, float):
        try:
            return t(v)
        except ValueError:
            pass
    return v


def uruchom(a):
    graf = json.load(open(a.graf))
    graf = graf.get("prompt", graf)
    for u in a.ustaw or []:
        klucz, _, v = u.partition("=")
        wid, _, pole = klucz.partition(".")
        graf[wid]["inputs"][pole] = wartosc(v)
    if a.wejscie:
        info = api(a.port, "/system_stats")  # serwer musi żyć
        k = None
        for kat in [os.path.dirname(os.path.abspath(a.graf))] + [os.getcwd()]:
            if os.path.exists(os.path.join(kat, "serwer.json")):
                k = json.load(open(os.path.join(kat, "serwer.json")))["katalog"]
        k = k or a.katalog_serwera
        if not k:
            sys.exit("podaj --katalog-serwera (katalog z input/) dla --wejscie")
        nazwa = os.path.basename(a.wejscie)
        shutil.copy(a.wejscie, os.path.join(k, "input", nazwa))
        for w in graf.values():
            if w["class_type"] == "LoadImage":
                w["inputs"]["image"] = nazwa
    ksampler = next((i for i, w in graf.items() if w["class_type"].startswith("KSampler")), None)
    ziarna = [int(z) for z in a.ziarna.split(",")] if a.ziarna else [None]
    for z in ziarna:
        if z is not None and ksampler:
            graf[ksampler]["inputs"]["seed"] = z
            for w in graf.values():
                if w["class_type"] == "SaveImage" and z is not None:
                    w["inputs"]["filename_prefix"] = re.sub(r"_s\d+$", "", w["inputs"]["filename_prefix"]) + f"_s{z}"
        t0 = time.time()
        odp = api(a.port, "/prompt", {"prompt": graf})
        if odp.get("node_errors"):
            sys.exit("node_errors: " + json.dumps(odp["node_errors"], ensure_ascii=False)[:800])
        pid = odp["prompt_id"]
        while True:
            h = api(a.port, f"/history/{pid}")
            st = h.get(pid, {}).get("status", {}).get("status_str")
            if st:
                break
            if time.time() - t0 > a.limit:
                sys.exit(f"przekroczony limit {a.limit} s (zadanie {pid} nadal w kolejce/renderze)")
            time.sleep(3)
        pliki = [i["filename"] for o in h[pid].get("outputs", {}).values() for i in o.get("images", [])]
        print(f"{'ziarno ' + str(z) + ': ' if z is not None else ''}status {st}, {time.time() - t0:.0f} s, pliki: {pliki}")
        if st != "success":
            for m in h[pid]["status"].get("messages", []):
                if m[0] == "execution_error":
                    print("  błąd:", m[1].get("exception_message", "")[:300])
            sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("start"); s.add_argument("katalog"); s.add_argument("--port", type=int, default=19070); s.add_argument("--watki", type=int, default=8)
    s = sp.add_parser("stop"); s.add_argument("katalog")
    s = sp.add_parser("uruchom"); s.add_argument("graf"); s.add_argument("--port", type=int, default=19070)
    s.add_argument("--ustaw", action="append"); s.add_argument("--ziarna"); s.add_argument("--wejscie")
    s.add_argument("--katalog-serwera"); s.add_argument("--limit", type=int, default=1800)
    s = sp.add_parser("modele"); s.add_argument("typ", nargs="?"); s.add_argument("--port", type=int, default=19070)
    s = sp.add_parser("wezel"); s.add_argument("klasa"); s.add_argument("--port", type=int, default=19070)
    a = ap.parse_args()
    if a.cmd == "start":
        start(a)
    elif a.cmd == "stop":
        stop(a)
    elif a.cmd == "uruchom":
        uruchom(a)
    elif a.cmd == "modele":
        print(json.dumps(api(a.port, f"/models/{a.typ}" if a.typ else "/models"), ensure_ascii=False))
    elif a.cmd == "wezel":
        d = api(a.port, f"/object_info/{a.klasa}")[a.klasa]["input"]
        for grupa in ("required", "optional"):
            for k, v in d.get(grupa, {}).items():
                typ = v[0] if isinstance(v[0], str) else f"wybór({len(v[0])}): {v[0][:6]}"
                print(f"{grupa[:3]} {k:22s} {typ} {json.dumps(v[1], ensure_ascii=False)[:80] if len(v) > 1 else ''}")


main()
