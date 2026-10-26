#!/usr/bin/env python3
# skill: lighthouse
# danaco-id: danaco-id-1034
# program: lighthouse
# plik: scripts/przyczyny.py
"""Z raportu JSON Lighthouse wypisuje kolejność napraw wydajności: metryki z liczbą punktów do
zdobycia (waga x brakujący wynik) oraz konkretnych sprawców: element LCP i brakujące
wskazówki ładowania, elementy powodujące przesunięcia układu, najdłuższe zadania, zasoby
blokujące renderowanie, największe obrazy. Poprawiaj od największej liczby punktów.
Użycie: przyczyny.py RAPORT.json"""
import json
import sys


def selektor(wezel):
    return (wezel or {}).get("selector") or (wezel or {}).get("snippet", "?")[:80]


def elementy(raport, id_audytu):
    szczegoly = raport["audits"].get(id_audytu, {}).get("details") or {}
    return szczegoly.get("items") or []


def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    punkty = []
    for r in d["categories"]["performance"]["auditRefs"]:
        if r.get("weight", 0) > 0:
            wynik = d["audits"][r["id"]]["score"] or 0
            punkty.append((r["weight"] * (1 - wynik), r["id"], r["weight"], wynik, d["audits"][r["id"]].get("displayValue", "")))
    print("DO ZDOBYCIA (punkty = waga x brakujący wynik):")
    for p, i, w, s, v in sorted(punkty, reverse=True):
        if p > 0.5:
            print(f"  {p:5.1f} pkt  {i} (waga {w}, wynik {s:.2f}) {v}")
    for porcja in elementy(d, "lcp-discovery-insight"):
        if porcja.get("type") == "checklist":
            braki = [e["label"] for e in porcja["items"].values() if e["label"].startswith("fetchpriority") and not e["value"]]
            braki += [e["label"] for k, e in porcja["items"].items() if k == "requestDiscoverable" and not e["value"]]
            if braki:
                print("LCP, brak wskazówek:", "; ".join(braki))
        if porcja.get("type") == "node":
            print("ELEMENT LCP:", selektor(porcja))
    for el in elementy(d, "image-delivery-insight")[:3]:
        print(f"OBRAZ: {selektor(el.get('node'))} {el.get('totalBytes', 0) // 1024} KiB, do oszczędzenia {el.get('wastedBytes', 0) // 1024} KiB")
    for el in elementy(d, "layout-shifts")[:3]:
        print(f"PRZESUNIĘCIE {el.get('score', 0):.3f}: {selektor(el.get('node'))}")
    for el in elementy(d, "unsized-images")[:5]:
        print("OBRAZ BEZ WYMIARÓW:", selektor(el.get("node")))
    zadania = sorted(elementy(d, "long-tasks"), key=lambda e: -e.get("duration", 0))[:3]
    for z in zadania:
        print(f"DŁUGIE ZADANIE {z['duration']:.0f} ms od {z['startTime']:.0f} ms: {z['url'].rsplit('/', 1)[-1]}")
    for el in elementy(d, "render-blocking-insight")[:5]:
        print("BLOKUJE RENDEROWANIE:", el.get("url", "?"))


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `lighthouse` · danaco-id-1034 · plik `scripts/przyczyny.py`
