#!/usr/bin/env python3
# skill: shadcn
# danaco-id: danaco-id-1102
# program: shadcn
# plik: scripts/kontrola-kodu-ui.py
# Kontrola statyczna ekranów zbudowanych z komponentów shadcn/ui: wykrywa typowe błędy agenta, zanim
# powstanie zrzut. Pomija src/components/ui (kod rejestru) i dostawcę motywu.
# Użycie: kontrola-kodu-ui.py [KATALOG_SRC] [--maks-wariantow 4] [--maks-kart 3]
# Kod wyjścia: 0 brak błędów (ostrzeżenia nie zmieniają kodu), 1 są błędy, 2 błąd odczytu.
import re
import sys
from collections import defaultdict
from pathlib import Path

PALETA = "red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose|slate|gray|zinc|neutral|stone"
WZORCE_KOLORU = [
    (re.compile(rf"\b(?:bg|text|border|ring|fill|stroke|from|via|to|outline|divide|shadow|accent|caret|decoration)-(?:{PALETA})-\d{{2,3}}\b"), "klasa z palety Tailwind zamiast tokenu"),
    (re.compile(r"(?:\[|[\"'`(\s:])#[0-9a-fA-F]{3,8}\b"), "kolor szesnastkowy w kodzie ekranu"),
    (re.compile(r"\b(?:bg|text|border)-\[(?:#|oklch|rgb|hsl)"), "kolor w wartości dowolnej"),
]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆✅❌]")
ZASTEPCZY = re.compile(r"lorem ipsum|\bTODO\b|tekst tutaj|przykładowy tytuł|john doe|example\.com", re.I)
METRYKA = re.compile(r"[+-]\d{1,3}%\s*(?:od|vs|względem)\b")


def znajdz_tagi(tekst, nazwa):
    """Zwraca (wiersz, treść tagu otwierającego) dla każdego <Nazwa ...>, także wieloliniowego."""
    wyniki = []
    for m in re.finditer(rf"<{nazwa}(?=[\s/>])", tekst):
        poziom, i, w_lancuchu = 0, m.end(), None
        while i < len(tekst):
            c = tekst[i]
            if w_lancuchu:
                if c == w_lancuchu:
                    w_lancuchu = None
            elif c in "\"'`":
                w_lancuchu = c
            elif c == "{":
                poziom += 1
            elif c == "}":
                poziom -= 1
            elif c == ">" and poziom == 0:
                break
            i += 1
        wyniki.append((tekst.count("\n", 0, m.start()) + 1, tekst[m.start():i + 1]))
    return wyniki


def main():
    argumenty = [a for a in sys.argv[1:]]
    maks_wariantow = int(argumenty[argumenty.index("--maks-wariantow") + 1]) if "--maks-wariantow" in argumenty else 4
    maks_kart = int(argumenty[argumenty.index("--maks-kart") + 1]) if "--maks-kart" in argumenty else 3
    pozycyjne = [a for i, a in enumerate(argumenty) if not a.startswith("--") and (i == 0 or not argumenty[i - 1].startswith("--"))]
    korzen = Path(pozycyjne[0] if pozycyjne else "src")
    if not korzen.is_dir():
        print(f"Brak katalogu {korzen}", file=sys.stderr)
        return 2
    pliki = [p for p in sorted(korzen.rglob("*.tsx")) if "components/ui" not in p.as_posix() and p.name != "theme-provider.tsx"]
    bledy, ostrzezenia = [], []
    warianty = defaultdict(set)

    for plik in pliki:
        tekst = plik.read_text(encoding="utf-8")
        wiersze = tekst.splitlines()

        def zglos(lista, nr, kod, opis):
            lista.append(f"{plik}:{nr}: [{kod}] {opis}")

        for nr, wiersz in enumerate(wiersze, 1):
            if wiersz.lstrip().startswith(("import ", "//")):
                continue
            for wzor, opis in WZORCE_KOLORU:
                if wzor.search(wiersz):
                    zglos(bledy, nr, "kolor-poza-tokenami", opis)
                    break
            if EMOJI.search(wiersz):
                zglos(bledy, nr, "emoji-w-interfejsie", "emoji jako ikona lub tekst; użyj ikony z lucide-react")
            if ZASTEPCZY.search(wiersz):
                zglos(bledy, nr, "tekst-zastepczy", "tekst zastępczy w interfejsie")
            if METRYKA.search(wiersz):
                zglos(ostrzezenia, nr, "wymyslona-metryka", "wskaźnik zmiany bez danych źródłowych")
            if "style={{" in wiersz:
                zglos(ostrzezenia, nr, "styl-w-linii", "styl w atrybucie zamiast klas i tokenów")
            if len(re.findall(r"\bdark:", wiersz)) >= 2:
                zglos(ostrzezenia, nr, "dark-w-ekranie", "kilka wariantów dark: w ekranie; ciemny motyw należy do tokenów")

        for nr, tag in znajdz_tagi(tekst, "Button"):
            m = re.search(r'variant="(\w+)"', tag)
            warianty[str(plik)].add(m.group(1) if m else "default")
            if re.search(r'size="icon[\w-]*"', tag) and not re.search(r"aria-label|aria-labelledby", tag):
                zglos(bledy, nr, "przycisk-ikona-bez-nazwy", "przycisk z samą ikoną nie ma aria-label")
        for etykieta in ("Input", "Textarea", "InputGroupInput", "SelectTrigger", "Checkbox", "Switch"):
            for nr, tag in znajdz_tagi(tekst, etykieta):
                if not re.search(r"aria-label|aria-labelledby|\bid=", tag):
                    zglos(bledy, nr, "pole-bez-etykiety", f"{etykieta} bez id (dla Label htmlFor) i bez aria-label")

        for okno, tytul, opis in (("DialogContent", "DialogTitle", "DialogDescription"), ("AlertDialogContent", "AlertDialogTitle", "AlertDialogDescription"), ("SheetContent", "SheetTitle", "SheetDescription")):
            if re.search(rf"<{okno}[\s>]", tekst):
                nr = tekst.count("\n", 0, re.search(rf"<{okno}[\s>]", tekst).start()) + 1
                if f"<{tytul}" not in tekst:
                    zglos(bledy, nr, "okno-bez-tytulu", f"{okno} bez {tytul}: brak nazwy dostępnej, Radix zgłasza błąd w konsoli")
                if f"<{opis}" not in tekst:
                    zglos(ostrzezenia, nr, "okno-bez-opisu", f"{okno} bez {opis}")

        if re.search(r"<img(?![^>]*\balt=)", tekst):
            zglos(bledy, tekst.count("\n", 0, re.search(r"<img(?![^>]*\balt=)", tekst).start()) + 1, "obraz-bez-alt", "obraz bez atrybutu alt")

        karty = len(znajdz_tagi(tekst, "Card"))
        if karty > maks_kart:
            zglos(ostrzezenia, 1, "za-duzo-kart", f"{karty} kart w jednym pliku (limit {maks_kart}); układ buduj odstępami i liniami")
        if re.search(r"<Card[\s>](?:(?!</Card>).)*<Card[\s>]", tekst, re.S):
            zglos(bledy, 1, "karta-w-karcie", "Card zagnieżdżona w Card")

    for plik, zbior in warianty.items():
        if len(zbior) > maks_wariantow:
            ostrzezenia.append(f"{plik}:1: [za-wiele-wariantow-przyciskow] {len(zbior)} wariantów przycisku w jednym ekranie ({', '.join(sorted(zbior))}); limit {maks_wariantow}")

    wszystkie_warianty = set().union(*warianty.values()) if warianty else set()
    for linia in bledy:
        print(f"BŁĄD {linia}")
    for linia in ostrzezenia:
        print(f"ostrzeżenie {linia}")
    print(f"Pliki: {len(pliki)}, warianty przycisków w projekcie: {len(wszystkie_warianty)} ({', '.join(sorted(wszystkie_warianty)) or 'brak'})")
    print(f"Razem błędów: {len(bledy)}, ostrzeżeń: {len(ostrzezenia)}")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())

# ---
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `shadcn` · danaco-id-1102 · plik `scripts/kontrola-kodu-ui.py`
