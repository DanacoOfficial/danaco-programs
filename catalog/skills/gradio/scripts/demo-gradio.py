# skill: gradio
# danaco-id: danaco-id-0036
# program: gradio
# plik: scripts/demo-gradio.py
"""Kalkulator VAT w Gradio: Interface z dwoma polami, listą stawek i czytelnym błędem.
Uruchamianie: interpreter środowiska gradio, np. python demo-gradio.py --port 14120"""
import argparse

import gradio as gr


def oblicz_brutto(netto: float, stawka: int) -> str:
    if netto is None or netto < 0:
        raise gr.Error("Kwota netto musi być liczbą nieujemną.")
    vat = round(netto * stawka / 100, 2)
    return f"VAT {vat:.2f} zł, brutto {netto + vat:.2f} zł"


def zbuduj_demo(nazwa_api):
    parametry = {}
    if nazwa_api:
        parametry["api_name"] = nazwa_api
    return gr.Interface(
        fn=oblicz_brutto,
        inputs=[
            gr.Number(label="Netto [zł]", value=100),
            gr.Dropdown([23, 8, 5, 0], value=23, label="Stawka VAT [%]"),
        ],
        outputs=gr.Textbox(label="Wynik"),
        title="Kalkulator VAT",
        examples=[[100, 23], [250, 8]],
        flagging_mode="never",
        **parametry,
    )


def main():
    parser = argparse.ArgumentParser(description="Demo Gradio: kalkulator VAT")
    parser.add_argument("--port", type=int, default=14120)
    parser.add_argument("--nazwa-api", default=None, help="stała nazwa endpointu zamiast nazwy funkcji")
    argumenty = parser.parse_args()
    demo = zbuduj_demo(argumenty.nazwa_api)
    demo.launch(server_name="127.0.0.1", server_port=argumenty.port, share=False, inbrowser=False)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `gradio` · danaco-id-0036 · plik `scripts/demo-gradio.py`
