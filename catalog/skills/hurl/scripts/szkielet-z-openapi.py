#!/usr/bin/env python3
# skill: hurl
# danaco-id: danaco-id-1023
# program: hurl
# plik: scripts/szkielet-z-openapi.py
"""Generuje szkielet testów .hurl ze specyfikacji OpenAPI 3 (YAML/JSON).

Dla każdej operacji: żądanie z {{baza}}, nagłówek Authorization (gdy operacja wymaga bezpieczeństwa),
parametry query z `example`, ciało JSON zbudowane z przykładów schematu, oczekiwany pierwszy status 2xx,
asercje Content-Type, obecności pól `required` i ich typów (isString/isInteger/isBoolean/isCollection,
isIsoDate dla format: date-time). Parametry ścieżki → zmienne {{nazwa}} (uzupełnij przez [Captures]
albo --variable). To SZKIELET: reguły biznesowe (wartości, błędy 4xx, przepływy) dopisuje człowiek.

Użycie: szkielet-z-openapi.py openapi.yaml [--wyjscie szkielet.hurl] [--token-zmienna token]
"""
import argparse, json, re, sys

try:
    import yaml
except ImportError:
    yaml = None


def wczytaj(sciezka):
    tekst = open(sciezka, encoding="utf-8").read()
    if sciezka.endswith((".yaml", ".yml")):
        if not yaml:
            sys.exit("brak PyYAML – podaj specyfikację JSON")
        return yaml.safe_load(tekst)
    return json.loads(tekst)


def rozwin(spec, s, glebokosc=0):
    if not isinstance(s, dict) or glebokosc > 8:
        return s or {}
    if "$ref" in s:
        cel = spec
        for k in s["$ref"].lstrip("#/").split("/"):
            cel = cel[k]
        return rozwin(spec, cel, glebokosc + 1)
    return s


def przyklad(spec, s, glebokosc=0):
    s = rozwin(spec, s)
    if "example" in s:
        return s["example"]
    t = s.get("type")
    if t == "object" or "properties" in s:
        return {k: przyklad(spec, v, glebokosc + 1) for k, v in s.get("properties", {}).items()
                if k in s.get("required", s.get("properties", {}).keys())}
    if t == "array":
        return [przyklad(spec, s.get("items", {}), glebokosc + 1)]
    return {"integer": 1, "number": 1.5, "boolean": True}.get(t, "tekst")


PREDYKAT = {"string": "isString", "integer": "isInteger", "number": "isNumber",
            "boolean": "isBoolean", "array": "isCollection", "object": "isCollection"}


def asercje(spec, schemat):
    s = rozwin(spec, schemat)
    wynik = []
    for pole in s.get("required", []):
        p = rozwin(spec, s.get("properties", {}).get(pole, {}))
        sciezka = f'$.{pole}' if re.match(r"^[A-Za-z_]\w*$", pole) else f"$['{pole}']"
        if p.get("format") == "date-time":
            wynik.append(f'jsonpath "{sciezka}" isIsoDate')
        elif p.get("type") in PREDYKAT:
            wynik.append(f'jsonpath "{sciezka}" {PREDYKAT[p["type"]]}')
        else:
            wynik.append(f'jsonpath "{sciezka}" exists')
    return wynik


def main():
    a = argparse.ArgumentParser()
    a.add_argument("spec"); a.add_argument("--wyjscie"); a.add_argument("--token-zmienna", default="token")
    o = a.parse_args()
    spec = wczytaj(o.spec)
    glob_sec = spec.get("security", [])
    linie = [f"# Szkielet wygenerowany z {o.spec} ({spec.get('info', {}).get('title', '')} "
             f"{spec.get('info', {}).get('version', '')}). Uzupełnij reguły biznesowe i przypadki błędów.",
             f"# Zmienne: baza, {o.token_zmienna} (+ parametry ścieżki). Uruchom: hurl --test --variables-file env plik.hurl", ""]
    liczba = 0
    for sciezka, metody in spec.get("paths", {}).items():
        for metoda, op in metody.items():
            if metoda not in ("get", "post", "put", "patch", "delete", "head"):
                continue
            liczba += 1
            url = re.sub(r"\{(\w+)\}", r"{{\1}}", sciezka)
            linie.append(f"# {metoda.upper()} {sciezka} – {op.get('summary', op.get('operationId', ''))}".rstrip(" –"))
            linie.append(f"{metoda.upper()} {{{{baza}}}}{url}")
            if op.get("security", glob_sec):
                linie.append(f"Authorization: Bearer {{{{{o.token_zmienna}}}}}")
            query = [p for p in op.get("parameters", []) if p.get("in") == "query"]
            if query:
                linie.append("[Query]")
                for p in query:
                    ex = p.get("example", rozwin(spec, p.get("schema", {})).get("example", ""))
                    linie.append(f"{p['name']}: {ex}")
            cialo = op.get("requestBody", {}).get("content", {}).get("application/json", {}).get("schema")
            if cialo:
                linie.append(json.dumps(przyklad(spec, cialo), ensure_ascii=False, indent=2))
            statusy = sorted(op.get("responses", {}).keys())
            ok = next((s for s in statusy if s.startswith("2")), statusy[0] if statusy else "200")
            linie.append(f"HTTP {ok}")
            odp = op.get("responses", {}).get(ok, {}).get("content", {})
            if "application/json" in odp:
                linie.append("[Asserts]")
                linie.append('header "Content-Type" startsWith "application/json"')
                linie += asercje(spec, odp["application/json"].get("schema", {}))
            inne = [s for s in statusy if s != ok]
            if inne:
                linie.append(f"# DO UZUPEŁNIENIA: przypadki {', '.join(inne)} (osobne wpisy z danymi, które je wywołują)")
            linie.append("")
    tekst = "\n".join(linie)
    if o.wyjscie:
        open(o.wyjscie, "w", encoding="utf-8").write(tekst)
        print(f"zapisano {o.wyjscie}: {liczba} operacji", file=sys.stderr)
    else:
        print(tekst)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `hurl` · danaco-id-1023 · plik `scripts/szkielet-z-openapi.py`
