#!/usr/bin/env python3
# skill: shadcn
# danaco-id: danaco-id-1102
# program: shadcn
# plik: scripts/kontrola-rejestru.py
# Kontrola jakości rejestru komponentów (registry.json) przed shadcn build: kompletność wpisów,
# zależności zgodne z importami, kolory wyłącznie z tokenów, motyw z obydwoma trybami, nazwy bez
# przyrostków wersji. Działa offline.
# Użycie: kontrola-rejestru.py KATALOG_REJESTRU
# Kod wyjścia: 0 brak błędów, 1 są błędy, 2 błąd odczytu.
import json
import re
import sys
from pathlib import Path

TYPY_ELEMENTU = {"registry:ui", "registry:component", "registry:block", "registry:lib", "registry:hook", "registry:page", "registry:file", "registry:theme", "registry:style", "registry:item", "registry:base", "registry:font"}
NAZWA = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PRZYROSTKI = re.compile(r"(?:^|-)(?:v\d+|new|old|final|fixed|copy|temp|backup|enhanced|improved|better|simple)(?:-|$)")
PALETA = "red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose|slate|gray|zinc|neutral|stone"
KOLOR_W_KODZIE = re.compile(rf"\b(?:bg|text|border|ring|fill|stroke)-(?:{PALETA})-\d{{2,3}}\b|#[0-9a-fA-F]{{6}}\b")
IMPORT = re.compile(r"""from\s+["']([^"']+)["']""")
STANDARDOWE = {"button", "input", "label", "textarea", "select", "checkbox", "switch", "dialog", "alert-dialog", "sheet", "dropdown-menu", "table", "tabs", "badge", "skeleton", "separator", "avatar", "tooltip", "sonner", "sidebar", "field", "empty", "spinner", "alert", "popover", "command", "pagination", "breadcrumb", "input-group", "radio-group", "toggle-group", "toggle", "item", "scroll-area", "collapsible", "progress", "card", "form", "calendar", "chart", "accordion", "drawer", "carousel", "slider", "hover-card", "menubar", "navigation-menu", "resizable", "context-menu", "aspect-ratio", "kbd", "button-group"}
WBUDOWANE = {"react", "react-dom"}


def pakiet(sciezka):
    czesci = sciezka.split("/")
    return "/".join(czesci[:2]) if sciezka.startswith("@") else czesci[0]


def main():
    if len(sys.argv) != 2:
        print("Użycie: kontrola-rejestru.py KATALOG_REJESTRU", file=sys.stderr)
        return 2
    korzen = Path(sys.argv[1])
    try:
        rejestr = json.loads((korzen / "registry.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as blad:
        print(f"Nie można odczytać registry.json: {blad}", file=sys.stderr)
        return 2
    bledy, ostrzezenia = [], []
    for pole in ("name", "homepage", "items"):
        if not rejestr.get(pole):
            bledy.append(f"registry.json: brak pola {pole}")
    elementy = rejestr.get("items", [])
    nazwy = {e.get("name") for e in elementy}
    if len(nazwy) != len(elementy):
        bledy.append("registry.json: powtórzona nazwa elementu")

    for e in elementy:
        n = e.get("name", "?")
        if not NAZWA.fullmatch(n):
            bledy.append(f"{n}: nazwa musi być małymi literami z myślnikami")
        if PRZYROSTKI.search(n):
            bledy.append(f"{n}: nazwa z przyrostkiem wersji lub kopii; zmień istniejący element")
        if e.get("type") not in TYPY_ELEMENTU:
            bledy.append(f"{n}: nieznany typ {e.get('type')}")
        if not e.get("title"):
            bledy.append(f"{n}: brak title")
        opis = e.get("description", "")
        if len(opis) < 30:
            bledy.append(f"{n}: description krótszy niż 30 znaków; opisz, co element robi i kiedy go użyć")
        for zaleznosc in e.get("registryDependencies", []):
            if zaleznosc not in STANDARDOWE and zaleznosc not in nazwy and not re.match(r"^(?:@[\w-]+/|https?://|\./)", zaleznosc):
                bledy.append(f"{n}: registryDependencies zawiera nieznany element {zaleznosc}")
        if e.get("type") == "registry:theme":
            zmienne = e.get("cssVars", {})
            jasny, ciemny = set(zmienne.get("light", {})), set(zmienne.get("dark", {}))
            if not jasny or not ciemny:
                bledy.append(f"{n}: motyw bez cssVars.light albo cssVars.dark")
            roznica = (jasny - ciemny) - {"radius"}
            if roznica:
                bledy.append(f"{n}: zmienne bez odpowiednika w trybie ciemnym: {', '.join(sorted(roznica))}")
            continue
        pliki = e.get("files", [])
        if not pliki:
            bledy.append(f"{n}: brak files")
        zadeklarowane = set(e.get("dependencies", []))
        zalezne = set(e.get("registryDependencies", []))
        for plik in pliki:
            sciezka = korzen / plik.get("path", "")
            if not sciezka.is_file():
                bledy.append(f"{n}: brak pliku {plik.get('path')}")
                continue
            kod = sciezka.read_text(encoding="utf-8")
            for i, wiersz in enumerate(kod.splitlines(), 1):
                if KOLOR_W_KODZIE.search(wiersz) and not wiersz.lstrip().startswith("//"):
                    bledy.append(f"{plik['path']}:{i}: kolor spoza tokenów motywu")
                if re.search(r"console\.(?:log|debug)|\bTODO\b", wiersz):
                    bledy.append(f"{plik['path']}:{i}: kod diagnostyczny albo zaślepka")
            for import_ in IMPORT.findall(kod):
                if import_.startswith("@/components/ui/"):
                    wymagany = import_.rsplit("/", 1)[1]
                    if wymagany not in zalezne:
                        bledy.append(f"{plik['path']}: import ui/{wymagany} bez wpisu w registryDependencies")
                elif import_.startswith(("@/", ".")):
                    continue
                elif pakiet(import_) not in WBUDOWANE and pakiet(import_) not in zadeklarowane:
                    bledy.append(f"{plik['path']}: pakiet {pakiet(import_)} nie jest w dependencies")
            if re.search(r"<(?:Input|Textarea|SelectTrigger)\b(?![^>]*(?:aria-label|id=))", kod):
                ostrzezenia.append(f"{plik['path']}: pole bez id i aria-label")
    for linia in bledy:
        print(f"BŁĄD {linia}")
    for linia in ostrzezenia:
        print(f"ostrzeżenie {linia}")
    print(f"Elementów: {len(elementy)}, błędów: {len(bledy)}, ostrzeżeń: {len(ostrzezenia)}")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shadcn` · danaco-id-1102 · plik `scripts/kontrola-rejestru.py`
