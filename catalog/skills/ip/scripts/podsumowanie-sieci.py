#!/usr/bin/env python3
# skill: ip
# danaco-id: danaco-id-1209
# program: ip
# plik: scripts/podsumowanie-sieci.py
# Podsumowanie sieci serwera z ip -j: interfejsy, adresy, MTU, liczniki błędów i odrzuceń, trasy domyślne, uwagi.
# Użycie: podsumowanie-sieci.py [--host danaco-kvm-gra2] [--bez-veth] ; kod 0 bez uwag, 1 gdy są uwagi, 2 przy błędzie wywołania ip
import argparse
import json
import subprocess
import sys


def ip_json(argumenty, host):
    polecenie = ["ip", "-j"] + argumenty
    if host:
        polecenie = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", host, " ".join(polecenie)]
    wynik = subprocess.run(polecenie, capture_output=True, text=True, timeout=30)
    if wynik.returncode != 0:
        raise RuntimeError(f"{' '.join(polecenie)}: {wynik.stderr.strip()}")
    return json.loads(wynik.stdout or "[]")


def adresy(interfejs):
    return [f"{a['local']}/{a['prefixlen']}" for a in interfejs.get("addr_info", [])
            if a.get("scope") != "link"]


def licznik(statystyki, kierunek, pole):
    return statystyki.get(kierunek, {}).get(pole, 0)


def podsumuj(host, bez_veth):
    interfejsy = ip_json(["-s", "addr", "show"], host)
    uwagi = []
    informacje = []
    print(f"{'interfejs':<18} {'stan':<8} {'mtu':>6} {'rx_err':>7} {'rx_drop':>8} {'tx_err':>7} {'tx_drop':>8}  adresy")
    for i in interfejsy:
        nazwa = i["ifname"]
        if bez_veth and nazwa.startswith("veth"):
            continue
        st = i.get("stats64", {})
        bledy = (licznik(st, "rx", "errors"), licznik(st, "rx", "dropped"),
                 licznik(st, "tx", "errors"), licznik(st, "tx", "dropped"))
        lista = adresy(i)
        print(f"{nazwa:<18} {i.get('operstate', '?'):<8} {i.get('mtu', 0):>6} {bledy[0]:>7} {bledy[1]:>8} "
              f"{bledy[2]:>7} {bledy[3]:>8}  {' '.join(lista) or '-'}")
        most = nazwa.startswith(("br-", "docker"))
        if i.get("operstate") == "DOWN" and lista:
            if most and "NO-CARRIER" in i.get("flags", []):
                informacje.append(f"{nazwa}: most bez podłączonych kontenerów (NO-CARRIER)")
            else:
                uwagi.append(f"{nazwa}: interfejs DOWN, a ma adresy {' '.join(lista)}")
        if bledy[0] or bledy[2]:
            uwagi.append(f"{nazwa}: błędy rx={bledy[0]} tx={bledy[2]} (ip -s -s link show {nazwa})")
        if bledy[1] or bledy[3]:
            tekst = f"{nazwa}: odrzucone rx={bledy[1]} tx={bledy[3]} (porównaj w odstępie czasu)"
            (informacje if most else uwagi).append(tekst)
    for rodzina in ("-4", "-6"):
        trasy = ip_json([rodzina, "route", "show", "default"], host)
        if not trasy:
            uwagi.append(f"brak trasy domyślnej IPv{rodzina[1]}")
        for t in trasy:
            print(f"trasa domyślna IPv{rodzina[1]}: przez {t.get('gateway', '-')} dev {t.get('dev')} metric {t.get('metric', 0)}")
    for u in informacje:
        print(f"informacja: {u}")
    for u in uwagi:
        print(f"uwaga: {u}")
    print(f"uwag: {len(uwagi)}")
    return 1 if uwagi else 0


def main():
    parser = argparse.ArgumentParser(description="Podsumowanie sieci serwera z ip -j")
    parser.add_argument("--host", help="serwer przez ssh, np. danaco-kvm-gra2")
    parser.add_argument("--bez-veth", action="store_true", help="pomiń interfejsy veth kontenerów")
    args = parser.parse_args()
    try:
        return podsumuj(args.host, args.bez_veth)
    except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as blad:
        print(f"błąd: {blad}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `ip` · danaco-id-1209 · plik `scripts/podsumowanie-sieci.py`
