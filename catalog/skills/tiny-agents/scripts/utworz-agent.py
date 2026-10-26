# skill: tiny-agents
# danaco-id: danaco-id-0049
# program: tiny-agents
# plik: scripts/utworz-agent.py
import argparse
import json

MODEL_DOMYSLNY_HF = "meta-llama/Llama-3.2-1B-Instruct"
PROVIDER_DOMYSLNY = "hf-inference"


def odczytaj_argumenty():
    parser = argparse.ArgumentParser(description="Tworzy plik agent.json dla tiny-agents")
    parser.add_argument("--tryb", choices=("hf", "lokalny"), default="hf",
                        help="hf: Inference Providers, lokalny: endpoint zgodny z OpenAI (llama-server)")
    parser.add_argument("--model", default=None, help="nazwa modelu; dla trybu lokalnego wymagana")
    parser.add_argument("--provider", default=PROVIDER_DOMYSLNY, help="dostawca w trybie hf")
    parser.add_argument("--port", type=int, default=14110, help="port llama-server w trybie lokalnym")
    parser.add_argument("--serwer-polecenie", default=None, help="polecenie serwera MCP typu stdio")
    parser.add_argument("--serwer-arg", action="append", default=[], help="argument polecenia serwera MCP")
    parser.add_argument("--wyjscie", default="agent.json")
    argumenty = parser.parse_args()
    if argumenty.tryb == "lokalny" and not argumenty.model:
        parser.error("tryb lokalny wymaga opcji --model")
    return argumenty


def zbuduj_agent(argumenty):
    agent = {"model": argumenty.model or MODEL_DOMYSLNY_HF}
    if argumenty.tryb == "lokalny":
        agent["endpointUrl"] = f"http://127.0.0.1:{argumenty.port}/v1"
    else:
        agent["provider"] = argumenty.provider
    serwery = []
    if argumenty.serwer_polecenie:
        serwery.append({"type": "stdio", "command": argumenty.serwer_polecenie, "args": argumenty.serwer_arg})
    agent["servers"] = serwery
    return agent


def main():
    argumenty = odczytaj_argumenty()
    agent = zbuduj_agent(argumenty)
    with open(argumenty.wyjscie, "w", encoding="utf-8") as plik:
        json.dump(agent, plik, indent=2, ensure_ascii=False)
        plik.write("\n")
    print("zapisano", argumenty.wyjscie)


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `tiny-agents` · danaco-id-0049 · plik `scripts/utworz-agent.py`
