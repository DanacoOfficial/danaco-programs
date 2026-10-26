#!/usr/bin/env python3
# skill: bloki-ui
# danaco-id: danaco-id-1063
# program: bloki-ui
# plik: scripts/zaleznosci-bloku.py
"""Wypisuje, czego blok React, Vue albo Svelte potrzebuje w projekcie: komponenty UI, pakiety npm, pliki projektu.

Użycie: zaleznosci-bloku.py PLIK... [--json]
Dla każdego importu klasyfikuje: komponent z aliasu (@/components/ui/button -> shadcn add button), pakiet npm
(lucide-react, motion, recharts), plik względny i moduły frameworka (next/image, next/link wymagają zastępników poza Next.js).
Po tym wiesz, ile pracy kosztuje przeniesienie bloku do projektu, zanim go skopiujesz. Kod wyjścia 0; 2 przy błędzie użycia.
"""
import json
import re
import sys
from pathlib import Path

IMPORT = re.compile(r"""^\s*import\s+(?:[^'"]*?\s+from\s+)?['"]([^'"]+)['"]""", re.M)
WBUDOWANE = {"react", "react-dom", "react/jsx-runtime"}
FRAMEWORKOWE = {
    "next/image": "obraz: zwykły <img> z width, height i alt",
    "next/link": "link: zwykły <a href>",
    "next/navigation": "router: zastąp własnym albo usuń (usePathname, useRouter)",
    "next/font/google": "krój: własny plik WOFF2 z @font-face",
    "next/dynamic": "leniwe ładowanie: React.lazy",
    "next-themes": "motyw: klasa .dark ustawiana własnym przełącznikiem",
}


def klasyfikuj(sciezka_importu):
    if sciezka_importu in WBUDOWANE:
        return None
    if sciezka_importu in FRAMEWORKOWE:
        return ("framework", sciezka_importu, FRAMEWORKOWE[sciezka_importu])
    m = re.match(r"@/(?:components|registry/bases/\w+)/ui/([\w-]+)", sciezka_importu)
    if m:
        return ("komponent-ui", m.group(1), f"shadcn add {m.group(1)}")
    if sciezka_importu.startswith(("@/", "~/")):
        return ("plik-projektu", sciezka_importu, "skopiuj plik z biblioteki albo zastąp własnym")
    if sciezka_importu.startswith("."):
        return ("plik-wzgledny", sciezka_importu, "plik leży obok bloku w bibliotece")
    pakiet = "/".join(sciezka_importu.split("/")[:2]) if sciezka_importu.startswith("@") else sciezka_importu.split("/")[0]
    return ("pakiet", pakiet, f"npm install {pakiet}")


def main():
    arg = sys.argv[1:]
    pliki = [a for a in arg if not a.startswith("--")]
    if not pliki:
        print(__doc__, file=sys.stderr)
        return 2
    wynik = {}
    for p in pliki:
        sciezka = Path(p)
        if not sciezka.is_file():
            print(f"brak pliku: {p}", file=sys.stderr)
            return 2
        zrodlo = sciezka.read_text(encoding="utf-8", errors="replace")
        wpisy = {}
        for m in IMPORT.finditer(zrodlo):
            k = klasyfikuj(m.group(1))
            if k:
                wpisy[(k[0], k[1])] = k[2]
        wynik[p] = [{"rodzaj": r, "nazwa": n, "dzialanie": d} for (r, n), d in sorted(wpisy.items())]
    if "--json" in arg:
        print(json.dumps(wynik, ensure_ascii=False, indent=1))
        return 0
    for p, lista in wynik.items():
        print(f"{Path(p).name}: {len(lista)} zależności")
        for x in lista:
            print(f"  {x['rodzaj']:<14} {x['nazwa']:<28} {x['dzialanie']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bloki-ui` · danaco-id-1063 · plik `scripts/zaleznosci-bloku.py`
