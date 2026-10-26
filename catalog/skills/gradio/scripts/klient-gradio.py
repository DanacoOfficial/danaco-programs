# skill: gradio
# danaco-id: danaco-id-0036
# program: gradio
# plik: scripts/klient-gradio.py
"""Klient programowy aplikacji Gradio: wypisuje nazwane endpointy i wywołuje jeden z nich.
Uruchamianie: interpreter środowiska gradio, np. python klient-gradio.py --port 14120"""
import argparse

from gradio_client import Client


def main():
    parser = argparse.ArgumentParser(description="Test aplikacji Gradio przez gradio_client")
    parser.add_argument("--port", type=int, default=14120)
    parser.add_argument("--endpoint", default="/oblicz_brutto")
    parser.add_argument("--netto", type=float, default=250)
    parser.add_argument("--stawka", type=int, default=8)
    argumenty = parser.parse_args()

    klient = Client(f"http://127.0.0.1:{argumenty.port}", verbose=False)
    opis = klient.view_api(print_info=False, return_format="dict")
    print("endpointy:", list(opis["named_endpoints"]))
    try:
        wynik = klient.predict(argumenty.netto, argumenty.stawka, api_name=argumenty.endpoint)
    except Exception as blad:
        print("błąd klienta:", type(blad).__name__, blad)
        return
    print("wynik:", wynik)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gradio` · danaco-id-0036 · plik `scripts/klient-gradio.py`
