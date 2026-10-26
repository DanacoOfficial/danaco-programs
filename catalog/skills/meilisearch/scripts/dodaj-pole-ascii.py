# skill: meilisearch
# danaco-id: danaco-id-0150
# program: meilisearch
# plik: scripts/dodaj-pole-ascii.py
import argparse
import json

ZAMIANA = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")


def argumenty():
    parser = argparse.ArgumentParser(
        description="Dodaje do dokumentów pole bez polskich znaków (ł zamienione na l) do wyszukiwania."
    )
    parser.add_argument("wejscie", help="plik JSON z listą dokumentów")
    parser.add_argument("wyjscie", help="plik JSON z dodanym polem")
    parser.add_argument("pola", nargs="+", help="pola tekstowe łączone w nowe pole")
    parser.add_argument("--nazwa", default="szukaj_ascii", help="nazwa nowego pola (domyślnie szukaj_ascii)")
    return parser.parse_args()


def main():
    args = argumenty()
    with open(args.wejscie, encoding="utf-8") as plik:
        dokumenty = json.load(plik)
    for dokument in dokumenty:
        tekst = " ".join(str(dokument.get(pole, "")) for pole in args.pola)
        dokument[args.nazwa] = tekst.translate(ZAMIANA)
    with open(args.wyjscie, "w", encoding="utf-8") as plik:
        json.dump(dokumenty, plik, ensure_ascii=False)
    print(f"dodano pole {args.nazwa} w {len(dokumenty)} dokumentach")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `meilisearch` · danaco-id-0150 · plik `scripts/dodaj-pole-ascii.py`
