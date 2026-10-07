# skill: python-brand-yml
# danaco-id: danaco-id-0599
# program: python-brand-yml
# plik: scripts/brand-na-dtcg.py
# Użycie: python-brand-yml brand-na-dtcg.py _brand.yml tokeny.json
import json
import sys

from brand_yml import Brand
from ruamel.yaml import YAML

TYPY_CZCIONKI = (
    ("family", "fontFamily"),
    ("size", "dimension"),
    ("weight", "fontWeight"),
)


def token(typ, wartosc):
    return {"$type": typ, "$value": wartosc}


def odczytaj_palete(marka):
    if not marka.color or not marka.color.palette:
        return {}
    return {nazwa: str(wartosc) for nazwa, wartosc in marka.color.palette.items()}


def odczytaj_role(plik, paleta):
    with open(plik, encoding="utf-8") as strumien:
        surowe = YAML(typ="safe").load(strumien)
    role = {}
    for rola, wartosc in (surowe.get("color") or {}).items():
        if rola == "palette":
            continue
        tekst = str(wartosc)
        role[rola] = "{color.palette.%s}" % tekst if tekst in paleta else tekst
    return role


def odczytaj_czcionki(marka):
    wynik = {}
    if not marka.typography:
        return wynik
    for nazwa in ("base", "headings", "monospace"):
        opis = getattr(marka.typography, nazwa, None)
        if opis is None:
            continue
        dane = opis.model_dump(exclude_none=True, by_alias=True)
        grupa = {}
        for klucz, typ in TYPY_CZCIONKI:
            if klucz in dane:
                grupa[klucz] = token(typ, str(dane[klucz]) if klucz == "size" else dane[klucz])
        interlinia = dane.get("line-height", dane.get("line_height"))
        if interlinia is not None:
            grupa["lineHeight"] = token("number", interlinia)
        wynik[nazwa] = grupa
    return wynik


def main():
    if len(sys.argv) != 3:
        sys.exit("Użycie: python-brand-yml brand-na-dtcg.py _brand.yml tokeny.json")
    plik_wejsciowy, plik_wyjsciowy = sys.argv[1], sys.argv[2]
    marka = Brand.from_yaml(plik_wejsciowy)
    paleta = odczytaj_palete(marka)
    role = odczytaj_role(plik_wejsciowy, paleta)
    tokeny = {
        "color": {
            "palette": {nazwa: token("color", wartosc) for nazwa, wartosc in paleta.items()},
            "role": {rola: token("color", wartosc) for rola, wartosc in role.items()},
        }
    }
    czcionki = odczytaj_czcionki(marka)
    if czcionki:
        tokeny["font"] = czcionki
    with open(plik_wyjsciowy, "w", encoding="utf-8") as strumien:
        json.dump(tokeny, strumien, ensure_ascii=False, indent=2)
    print("%s: %d kolorów palety, %d ról" % (plik_wyjsciowy, len(paleta), len(role)))


main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-brand-yml` · danaco-id-0599 · plik `scripts/brand-na-dtcg.py`
