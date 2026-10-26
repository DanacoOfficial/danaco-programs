#!/usr/bin/env python3
# skill: gpt-oss
# danaco-id: danaco-id-1280
# program: gpt-oss
# plik: scripts/porownaj-zadania.py
"""Zestaw siedmiu zadań po polsku przez serwer HTTP llama.cpp: porownaj-zadania.py --port 17601 --nazwa MODEL --zadania zadania-polskie.json --wynik wynik.json [--pola JSON] [--tylko id1,id2]

Wysyła każde zadanie do /v1/chat/completions (temperatura 0,3), zapisuje odpowiedzi i tempo generowania z pola timings
do pliku wynikowego i wypisuje wiersz na zadanie: identyfikator, czas, liczba tokenów, tokeny na sekundę.
Pole --pola dokłada pola do żądania, np. '{"chat_template_kwargs":{"enable_thinking":false}}'; klucz _zapas zwiększa max_tokens.
"""
import argparse
import json
import time
import urllib.request


def wyslij(port, zadanie, pola):
    cialo = {"messages": [{"role": "user", "content": zadanie["q"]}], "temperature": 0.3, "top_p": 0.9,
             "max_tokens": zadanie["max"] + pola.get("_zapas", 0)}
    cialo.update({k: v for k, v in pola.items() if k != "_zapas"})
    zadanie_http = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", json.dumps(cialo).encode(),
                                          {"Content-Type": "application/json"})
    start = time.time()
    odpowiedz = json.load(urllib.request.urlopen(zadanie_http, timeout=3000))
    wiadomosc = odpowiedz["choices"][0]["message"]
    return {"id": zadanie["id"], "czas_s": round(time.time() - start, 1), "tokeny": odpowiedz["usage"]["completion_tokens"],
            "tokeny_na_s": round(odpowiedz["timings"]["predicted_per_second"], 2), "odpowiedz": wiadomosc.get("content"),
            "rozumowanie": (wiadomosc.get("reasoning_content") or "")[:3000]}


def main():
    opis = argparse.ArgumentParser()
    opis.add_argument("--port", required=True)
    opis.add_argument("--nazwa", required=True)
    opis.add_argument("--zadania", required=True)
    opis.add_argument("--wynik", required=True)
    opis.add_argument("--pola", default="{}")
    opis.add_argument("--tylko", default="")
    arg = opis.parse_args()
    zadania = json.load(open(arg.zadania))["zadania"]
    if arg.tylko:
        wybrane = set(arg.tylko.split(","))
        zadania = [z for z in zadania if z["id"] in wybrane]
    pola = json.loads(arg.pola)
    wyniki = []
    for zadanie in zadania:
        wyniki.append(wyslij(arg.port, zadanie, pola))
        w = wyniki[-1]
        print(f'{w["id"]} {w["czas_s"]} s {w["tokeny"]} tok {w["tokeny_na_s"]} tok/s', flush=True)
    json.dump({"model": arg.nazwa, "wyniki": wyniki}, open(arg.wynik, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gpt-oss` · danaco-id-1280 · plik `scripts/porownaj-zadania.py`
