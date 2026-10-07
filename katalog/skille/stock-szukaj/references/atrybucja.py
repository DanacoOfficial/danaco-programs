"""Podpis (atrybucja TASL) i ocena ryzyka licencji dla wyników stock-szukaj / szukaj-zdjec (JSON).
Użycie: stock-szukaj openverse-obrazy "forest" --komercyjne | python3 atrybucja.py [--uzycie modyfikacja|bez-zmian]
        szukaj-zdjec "forest" --komercyjne 2>/dev/null | python3 atrybucja.py
        python3 atrybucja.py plik.json
TASL = Title, Author, Source, License. Sprawdzone 02.10.2026."""
import json, sys, re
UZ = "modyfikacja" if "--uzycie" in sys.argv and sys.argv[sys.argv.index("--uzycie") + 1] == "modyfikacja" else "bez-zmian"
arg = [a for a in sys.argv[1:] if not a.startswith("--") and a not in ("modyfikacja", "bez-zmian")]
dane = json.load(open(arg[0])) if arg else json.load(sys.stdin)
if isinstance(dane, dict): dane = dane.get("wyniki") or dane.get("results") or [dane]
def url_licencji(l):
    l = l.lower().strip()
    if l.startswith("cc0"): return "https://creativecommons.org/publicdomain/zero/1.0/"
    if l.startswith("pdm"): return "https://creativecommons.org/publicdomain/mark/1.0/"
    m = re.match(r"(by(?:-nc)?(?:-sa|-nd)?)\s+([0-9.]+)", l)
    return f"https://creativecommons.org/licenses/{m.group(1)}/{m.group(2)}/" if m else ""
for x in dane:
    lic = (x.get("licencja") or "").strip(); l = lic.lower().replace("cc ", "").replace("public domain", "pdm")
    uw = []
    if "nc" in l.split()[0].split("-") if l else False: uw.append("NC: zakaz użycia komercyjnego")
    if "-nd" in l: uw.append("ND: zakaz zmian — napis na zdjęciu, kolaż, filtr to utwór zależny (przycięcie — sporne)" + (" → ODRZUĆ dla modyfikacji" if UZ == "modyfikacja" else ""))
    if "-sa" in l: uw.append("SA: utwór zależny (np. przerobiona grafika) musi mieć tę samą licencję")
    if l.startswith(("cc0", "pdm")): uw.append("bez obowiązku podpisu (podpis i tak zalecany)")
    if "nasa" in l: uw.append("NASA: zwykle domena publiczna; nie używaj logo NASA ani wizerunku osób do reklamy")
    if "unsplash" in l or "pexels" in l: uw.append("licencja serwisu: użycie komercyjne bez podpisu, zakaz sprzedaży samego zdjęcia")
    if not l: uw.append("BRAK LICENCJI W WYNIKU — sprawdź stronę źródła")
    tasl = f'„{x.get("tytul") or "bez tytułu"}”, aut. {x.get("autor") or "nieznany"}, {x.get("strona") or x.get("url_strony", "")}, licencja {lic.upper() or "?"}'
    u = x.get("url_licencji") or url_licencji(l)
    print(tasl + (f" ({u})" if u else ""))
    for w in uw: print("   !", w)
