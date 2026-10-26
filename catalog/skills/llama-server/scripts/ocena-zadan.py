#!/usr/bin/env python3
# skill: llama-server
# danaco-id: danaco-id-0040
# program: llama-server
# plik: scripts/ocena-zadan.py
# Użycie: ocena-zadan.py PORT [--etykieta NAZWA] [--bez-schematu N] [--klucz PLIK]
# Uruchamia na działającym serwerze zadania z assets/zadania-ocena.json (ekstrakcja z faktury,
# klasyfikacja, streszczenie) i wypisuje JSON: trafność na zadanie, tempo odczytu promptu i generowania
# (z pola timings odpowiedzi) oraz liczbę odpowiedzi niepoprawnych jako JSON bez schematu.
import argparse, json, os, re, sys, time, urllib.request

ZADANIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "zadania-ocena.json")


def wywolaj(adres, naglowki, sciezka, cialo):
    zadanie = urllib.request.Request(adres + sciezka, json.dumps(cialo).encode(), naglowki)
    with urllib.request.urlopen(zadanie, timeout=1800) as odp:
        return json.load(odp)


def zapytaj(adres, naglowki, tresc, schemat=None, **dodatkowe):
    """Rozmowa przez /apply-template i /completion: gramatyka i schemat działają w tej drodze
    także tam, gdzie /v1/chat/completions odrzuca je błędem 400 (Bielik)."""
    wiadomosci = [{"role": "system", "content": tresc[0]}, {"role": "user", "content": tresc[1]}]
    start = time.time()
    prompt = wywolaj(adres, naglowki, "/apply-template", {"messages": wiadomosci})["prompt"]
    cialo = {"prompt": prompt, "temperature": 0, "cache_prompt": False}
    if schemat:
        cialo["json_schema"] = schemat
    cialo.update(dodatkowe)
    wynik = wywolaj(adres, naglowki, "/completion", cialo)
    wynik["_czas"] = time.time() - start
    wynik["_tekst"] = wynik["content"]
    return wynik


def liczby(wyniki, pole):
    wartosci = [w["timings"][pole] for w in wyniki if w.get("timings", {}).get(pole)]
    return round(sum(wartosci) / len(wartosci), 2) if wartosci else None


def zgodne(otrzymane, oczekiwane):
    if isinstance(oczekiwane, float):
        return isinstance(otrzymane, (int, float)) and abs(otrzymane - oczekiwane) < 0.005
    return otrzymane == oczekiwane


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument("port")
    arg.add_argument("--etykieta", default="model")
    arg.add_argument("--bez-schematu", type=int, default=2, help="ile faktur dodatkowo bez schematu")
    arg.add_argument("--klucz")
    a = arg.parse_args()
    adres = f"http://127.0.0.1:{a.port}"
    naglowki = {"Content-Type": "application/json"}
    if a.klucz:
        naglowki["Authorization"] = "Bearer " + open(a.klucz).read().strip()
    z = json.load(open(ZADANIA))
    raport = {"etykieta": a.etykieta}

    e = z["ekstrakcja"]
    trafione = pola = 0
    odp = []
    for p in e["przypadki"]:
        w = zapytaj(adres, naglowki, (e["instrukcja"], p["tekst"]), schemat=e["schemat"], n_predict=200)
        odp.append(w)
        try:
            wynik = json.loads(w["_tekst"])
        except ValueError:
            wynik = {}
        for k, v in p["oczekiwane"].items():
            pola += 1
            trafione += zgodne(wynik.get(k), v)
    raport["ekstrakcja"] = {"pola_trafione": trafione, "pola": pola, "trafnosc": round(trafione / pola, 3),
                            "tok_s_generowanie": liczby(odp, "predicted_per_second"),
                            "tok_s_prompt": liczby(odp, "prompt_per_second"),
                            "s_na_dokument": round(sum(w["_czas"] for w in odp) / len(odp), 1)}

    niepoprawne = 0
    n = min(a.bez_schematu, len(e["przypadki"]))
    for p in e["przypadki"][:n]:
        w = zapytaj(adres, naglowki, (e["instrukcja"], p["tekst"]), n_predict=200)
        try:
            json.loads(w["_tekst"])
        except ValueError:
            niepoprawne += 1
    raport["ekstrakcja_bez_schematu"] = {"proby": n, "niepoprawny_json": niepoprawne}

    k = z["klasyfikacja"]
    gramatyka = "root ::= " + " | ".join(f'"{c}"' for c in k["kategorie"])
    trafione = 0
    odp = []
    for p in k["przypadki"]:
        w = zapytaj(adres, naglowki, (k["instrukcja"], p["tekst"]), n_predict=8, grammar=gramatyka)
        odp.append(w)
        trafione += w["_tekst"].strip() == p["oczekiwane"]
    raport["klasyfikacja"] = {"trafione": trafione, "przypadki": len(k["przypadki"]),
                              "trafnosc": round(trafione / len(k["przypadki"]), 3),
                              "s_na_wiadomosc": round(sum(w["_czas"] for w in odp) / len(odp), 1)}

    s = z["streszczenie"]
    dobre = 0
    odp = []
    for p in s["przypadki"]:
        w = zapytaj(adres, naglowki, (s["instrukcja"], p["tekst"]), n_predict=110)
        odp.append(w)
        tekst = w["_tekst"]
        brak = [f for f in p["wymagane"] if not re.search(re.escape(f), tekst)]
        dobre += (not brak) and len(tekst.split()) <= s["limit_slow"]
    raport["streszczenie"] = {"dobre": dobre, "przypadki": len(s["przypadki"]),
                              "tok_s_generowanie": liczby(odp, "predicted_per_second"),
                              "slowa": [len(w["_tekst"].split()) for w in odp]}
    print(json.dumps(raport, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.exit(main())

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `llama-server` · danaco-id-0040 · plik `scripts/ocena-zadan.py`
