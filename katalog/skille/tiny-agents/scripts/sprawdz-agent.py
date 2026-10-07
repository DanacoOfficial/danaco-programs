# skill: tiny-agents
# danaco-id: danaco-id-0049
# program: tiny-agents
# plik: scripts/sprawdz-agent.py
import argparse
import json
import sys

TYPY_SERWEROW = ("stdio", "http", "sse")


def blad_serwera(numer, serwer):
    if not isinstance(serwer, dict):
        return [f"serwer {numer}: wpis nie jest obiektem"]
    bledy = []
    typ = serwer.get("type")
    if typ not in TYPY_SERWEROW:
        bledy.append(f"serwer {numer}: pole type musi mieć wartość {', '.join(TYPY_SERWEROW)}")
    elif typ == "stdio":
        if not serwer.get("command"):
            bledy.append(f"serwer {numer}: typ stdio wymaga pola command")
        if not isinstance(serwer.get("args", []), list):
            bledy.append(f"serwer {numer}: pole args musi być listą")
    elif not serwer.get("url"):
        bledy.append(f"serwer {numer}: typ {typ} wymaga pola url")
    return bledy


def znajdz_bledy(agent):
    if not isinstance(agent, dict):
        return ["plik nie zawiera obiektu JSON"]
    bledy = []
    if not agent.get("model"):
        bledy.append("brak pola model")
    if not (agent.get("provider") or agent.get("endpointUrl")):
        bledy.append("brak pola provider albo endpointUrl")
    serwery = agent.get("servers")
    if not isinstance(serwery, list):
        bledy.append("brak pola servers (lista, może być pusta)")
    else:
        for numer, serwer in enumerate(serwery):
            bledy.extend(blad_serwera(numer, serwer))
    return bledy


def main():
    parser = argparse.ArgumentParser(description="Sprawdza strukturę pliku agent.json dla tiny-agents")
    parser.add_argument("plik", help="ścieżka pliku agent.json")
    sciezka = parser.parse_args().plik
    try:
        with open(sciezka, encoding="utf-8") as plik:
            agent = json.load(plik)
    except (OSError, json.JSONDecodeError) as przyczyna:
        sys.exit(f"BŁĄD: nie można wczytać {sciezka}: {przyczyna}")
    bledy = znajdz_bledy(agent)
    if bledy:
        sys.exit("BŁĄD: " + "; ".join(bledy))
    print("agent.json poprawny")
    print("model:", agent["model"])
    print("serwery:", len(agent["servers"]))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tiny-agents` · danaco-id-0049 · plik `scripts/sprawdz-agent.py`
