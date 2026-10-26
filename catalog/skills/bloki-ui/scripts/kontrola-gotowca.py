#!/usr/bin/env python3
# skill: bloki-ui
# danaco-id: danaco-id-1063
# program: bloki-ui
# plik: scripts/kontrola-gotowca.py
"""Statyczna kontrola gotowego bloku (HTML, TSX, Vue, Svelte, Astro) przed i po przeróbce na markę.

Użycie: kontrola-gotowca.py PLIK... [--json] [--tylko-bledy]
Kod wyjścia: 0 brak błędów, 1 są błędy (ostrzeżenia nie zmieniają kodu), 2 błąd użycia.

Wykrywa to, czego model zwykle nie zauważa w cudzym kodzie: tekst zastępczy i angielski, narzędzia z Tailwinda 3, które
w wersji 4 nie dają stylu, zewnętrzne zależności, znaki szablonu generatora AI, kolory spoza tokenów, rozjazd promieni
i cieni oraz podstawowe braki dostępności. Pomiar wyglądu robi podglad-bloku.sh; ten skrypt czyta kod.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

NARZEDZIA_USUNIETE = re.compile(
    r"(?<![\w-])(bg-opacity-\d+|text-opacity-\d+|border-opacity-\d+|divide-opacity-\d+|ring-opacity-\d+|placeholder-opacity-\d+|"
    r"flex-shrink(?:-\d+)?|flex-grow(?:-\d+)?|overflow-ellipsis|decoration-slice|decoration-clone|bg-gradient-to-(?:t|tr|r|br|b|bl|l|tl))(?![\w-])"
)
GRADIENT_FIOLET = re.compile(r"(?<![\w-])(?:from|via|to)-(?:indigo|violet|purple|fuchsia|pink)-\d{2,3}(?![\w-])")
PALETA = re.compile(
    r"(?<![\w-])((?:[a-z0-9\[\]&:>*()-]+:)*)(bg|text|border|ring|divide|outline|fill|stroke|from|via|to|decoration|accent|caret|placeholder)-"
    r"(slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-(\d{2,3})(?:/\d+)?(?![\w-])"
)
SLABY_TEKST = re.compile(r"(?<![\w-])(?:[a-z0-9\[\]&:>*()-]+:)*text-(?:slate|gray|zinc|neutral|stone)-(?:300|400)(?![\w-])")
PROMIEN = re.compile(r"(?<![\w-])rounded(?:-(?:t|b|l|r|s|e|tl|tr|bl|br|ss|se|es|ee))?(?:-(?:none|xs|sm|md|lg|xl|2xl|3xl|4xl|full|\[[^\]]+\]))?(?![\w-])")
CIEN = re.compile(r"(?<![\w-])shadow(?:-(?:2xs|xs|sm|md|lg|xl|2xl|none|inner|\[[^\]]+\]))?(?![\w-])")
EMOJI = re.compile("[\U0001F300-\U0001FAFF⭐✅❌✨⚡❤☀☁☎✈✉✊✋✌✏⌚]")
LOREM = re.compile(r"lorem ipsum|dolor sit amet|consectetur adipiscing|adipisicing elit|hipster|vegan|artisan\b", re.I)
ZASTEPCZE = re.compile(r"\b(Your Company|Company Name|Brand name|Brand Name|John Doe|Jane Doe|Acme(?: Inc)?|logoipsum|example\.com|your@email|Sample (?:Text|Title)|Heading goes here)\b", re.I)
ANGIELSKIE = set("the and with your you for get started our are is to of in on from this that it we can all more learn sign up log pricing plan plans features free trial book demo contact about home".split())
POLSKIE_LITERY = re.compile("[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")


def wiersz(tekst, pozycja):
    return tekst.count("\n", 0, pozycja) + 1


def tekst_widoczny(zrodlo):
    bez = re.sub(r"<(script|style)\b.*?</\1>", " ", zrodlo, flags=re.S | re.I)
    bez = re.sub(r"\{[^{}]*\}", " ", bez)
    bez = re.sub(r"<[^>]+>", " ", bez)
    bez = re.sub(r"^\s*(import|export)\b.*$", " ", bez, flags=re.M)
    return re.sub(r"&nbsp;|&[a-z]+;", " ", bez)


def sprawdz(sciezka):
    z = Path(sciezka).read_text(encoding="utf-8", errors="replace")
    wynik = []

    def dodaj(poziom, kod, poz, opis):
        wynik.append({"poziom": poziom, "kod": kod, "wiersz": wiersz(z, poz), "opis": opis})

    for m in LOREM.finditer(z):
        dodaj("BŁĄD", "tekst-zastepczy", m.start(), f"tekst zastępczy „{m.group(0)}”; napisz treść klienta")
    for m in ZASTEPCZE.finditer(z):
        dodaj("OSTRZEŻENIE", "nazwa-zastepcza", m.start(), f"nazwa zastępcza „{m.group(0)}”")
    if re.search(r"<html[^>]*\blang=[\"']en", z, re.I):
        dodaj("BŁĄD", "lang-en", z.lower().index("<html"), 'lang="en" przy stronie polskiej; ustaw lang="pl"')

    tekst = tekst_widoczny(z)
    slowa = re.findall(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+", tekst)
    if len(slowa) >= 25:
        angielskie = sum(1 for s in slowa if s.lower() in ANGIELSKIE)
        if angielskie / len(slowa) >= 0.12 and len(POLSKIE_LITERY.findall(tekst)) < 3:
            dodaj("BŁĄD", "tekst-angielski", 0, f"tekst wygląda na angielski ({angielskie} z {len(slowa)} słów to wyrazy funkcyjne); przepisz po polsku")

    for m in NARZEDZIA_USUNIETE.finditer(z):
        dodaj("BŁĄD", "tailwind-3", m.start(), f"„{m.group(1)}” nie istnieje w Tailwind 4 (blok nie dostanie tego stylu); zamiennik: opacity w kolorze (/50), shrink-*, grow-*, text-ellipsis, bg-linear-to-*")
    for m in re.finditer(r"(?<![\w-])outline-none(?![\w-])", z):
        dodaj("OSTRZEŻENIE", "outline-none", m.start(), "w Tailwind 4 outline-none zabiera też obrys w trybie wysokiego kontrastu; użyj outline-hidden z własnym focus-visible")
    if re.search(r"cdn\.tailwindcss\.com|tailwind\.config", z):
        dodaj("BŁĄD", "tailwind-cdn", 0, "skrypt CDN albo tailwind.config z wersji 3; arkusz buduje tailwindcss z tokenów @theme")

    for m in re.finditer(r"""<(script|link)\b[^>]*(?:src|href)=["'](https?:)?//[^"']+""", z, re.I):
        dodaj("OSTRZEŻENIE", "zasob-zewnetrzny", m.start(), "zasób z zewnętrznego hosta; zastąp lokalnym (kroje: WOFF2, skrypty: plik w projekcie)")
    for m in re.finditer(r"""<img\b[^>]*\bsrc=["'](https?:)?//[^"']+""", z, re.I):
        dodaj("OSTRZEŻENIE", "obraz-zewnetrzny", m.start(), "obraz z zewnętrznego hosta; podmień na plik klienta albo własną ilustrację")

    for m in GRADIENT_FIOLET.finditer(z):
        dodaj("OSTRZEŻENIE", "gradient-szablonu", m.start(), f"„{m.group(0)}”: fioletowo-różowy gradient to znak szablonu generatora; płaskie tło z tokenu marki")
        break
    em = EMOJI.findall(tekst)
    if em:
        dodaj("OSTRZEŻENIE", "emoji", 0, f"emoji w treści ({len(em)}): wygląd zależy od systemu i zdradza szablon; użyj ikony liniowej SVG albo usuń")
    for m in SLABY_TEKST.finditer(z):
        dodaj("OSTRZEŻENIE", "slaby-kontrast", m.start(), f"„{m.group(0).split(':')[-1]}” ma kontrast poniżej progu tekstu (Lc < 75); użyj tonu tekstu pomocniczego z tokenów")

    palety = PALETA.findall(z)
    if palety:
        licz = Counter(f"{p[1]}-{p[2]}" for p in palety)
        przyklad = ", ".join(f"{k} ×{v}" for k, v in licz.most_common(4))
        dodaj("INFO", "kolory-spoza-tokenow", 0, f"{len(palety)} klas z domyślnej palety ({przyklad}); zamień na role marki: zamien-na-tokeny.py")
    surowe = re.findall(r"\[(?:#[0-9a-fA-F]{3,8}|rgb[a]?\([^)]*\)|oklch\([^)]*\)|hsl[a]?\([^)]*\))\]", z)
    if surowe:
        dodaj("OSTRZEŻENIE", "kolor-wpisany-wprost", 0, f"{len(surowe)} kolorów wpisanych wprost w klasach (np. {surowe[0]}); przenieś do @theme")

    promienie = Counter(m.group(0) for m in PROMIEN.finditer(z) if m.group(0) not in ("rounded-none",))
    ksztalty = {k.split("-", 1)[1] if "-" in k else "domyślny" for k in promienie if re.fullmatch(r"rounded(?:-(?:xs|sm|md|lg|xl|2xl|3xl|4xl|\[[^\]]+\]))?", k)}
    if len(ksztalty) > 4:
        dodaj("OSTRZEŻENIE", "rozjazd-promieni", 0, f"{len(ksztalty)} różnych promieni ({', '.join(sorted(ksztalty))}); zostaw 3: pole i przycisk, karta, okno")
    cienie = {m.group(0) for m in CIEN.finditer(z)} - {"shadow-none"}
    if len(cienie) > 2:
        dodaj("OSTRZEŻENIE", "rozjazd-cieni", 0, f"{len(cienie)} różnych cieni ({', '.join(sorted(cienie))}); cień tylko dla warstw unoszących się")
    if len(re.findall(r"rounded-2xl[^\"']*shadow-(?:lg|xl)|shadow-(?:lg|xl)[^\"']*rounded-2xl", z)) >= 3:
        dodaj("OSTRZEŻENIE", "jednakowa-karta", 0, "trzy i więcej kart z rounded-2xl i dużym cieniem: jednakowy promień i cień wszędzie to znak szablonu")
    if re.search(r"grid-cols-3|md:grid-cols-3|lg:grid-cols-3", z) and len(re.findall(r"<(?:div|article|li)[^>]*class(?:Name)?=[\"'][^\"']*(?:rounded|border)[^\"']*[\"']", z)) >= 3:
        dodaj("INFO", "trzy-rowne-karty", 0, "trzy równe karty w siatce: uzasadnione dla planów cenowych (wyróżnij jeden), w sekcji funkcji zastąp listą, układem 4/8 albo jedną dużą pozycją")

    for m in re.finditer(r"<img\b(?![^>]*\balt=)[^>]*>", z, re.I):
        dodaj("BŁĄD", "img-bez-alt", m.start(), "obraz bez atrybutu alt (pusty alt dla dekoracji)")
    for m in re.finditer(r"<(button|a)\b[^>]*>\s*(?:<svg\b.*?</svg>|<(?:i|span)\b[^>]*>\s*</(?:i|span)>)\s*</\1>", z, re.I | re.S):
        if "aria-label" not in m.group(0) and "sr-only" not in m.group(0):
            dodaj("OSTRZEŻENIE", "kontrolka-bez-nazwy", m.start(), "przycisk albo link tylko z ikoną bez aria-label")
    for m in re.finditer(r"<input\b(?![^>]*type=[\"'](?:hidden|submit|button|checkbox|radio)[\"'])[^>]*>", z, re.I):
        znacznik = m.group(0)
        idm = re.search(r"\bid=[\"']([^\"']+)", znacznik)
        ma_etykiete = "aria-label" in znacznik or (idm and re.search(rf"for=[\"']{re.escape(idm.group(1))}[\"']", z))
        if not ma_etykiete:
            dodaj("OSTRZEŻENIE", "pole-bez-etykiety", m.start(), "pole formularza bez etykiety (label for albo aria-label); sam placeholder nie wystarcza")
    if len(re.findall(r"<h1\b", z, re.I)) > 1:
        dodaj("OSTRZEŻENIE", "wiele-h1", 0, "więcej niż jeden h1 na stronie")
    if re.search(r"\$\s?\d|\d\s?\$", tekst) and not re.search(r"zł|PLN", tekst):
        dodaj("OSTRZEŻENIE", "waluta-dolar", 0, "ceny w dolarach; dla klienta z Polski: 199 zł z twardą spacją (&nbsp;)")
    if re.search(r"\d\s?zł", tekst) and re.search(r"\d zł", z) and "&nbsp;" not in z and " " not in z:
        dodaj("INFO", "twarda-spacja", 0, "kwota z zwykłą spacją przed „zł”: użyj &nbsp;, żeby cena nie łamała się w wierszu")

    importy = sorted({m.group(1) for m in re.finditer(r"""^\s*import\b[^'"]*from\s+['"]([^'".@][^'"]*|@[^'"/]+/[^'"]+)['"]""", z, re.M)})
    if importy:
        dodaj("INFO", "zaleznosci", 0, "importy pakietów: " + ", ".join(importy[:8]) + "; pełny wykaz i polecenia instalacji: zaleznosci-bloku.py")
    return wynik


def main():
    argumenty = sys.argv[1:]
    json_wyjscie = "--json" in argumenty
    tylko_bledy = "--tylko-bledy" in argumenty
    pliki = [a for a in argumenty if not a.startswith("--")]
    if not pliki:
        print(__doc__, file=sys.stderr)
        return 2
    wszystko = {}
    for p in pliki:
        if not Path(p).is_file():
            print(f"brak pliku: {p}", file=sys.stderr)
            return 2
        wszystko[p] = sprawdz(p)
    bledy = sum(1 for w in wszystko.values() for x in w if x["poziom"] == "BŁĄD")
    if json_wyjscie:
        print(json.dumps({"bledy": bledy, "pliki": wszystko}, ensure_ascii=False, indent=1))
    else:
        for p, lista in wszystko.items():
            for x in sorted(lista, key=lambda y: ({"BŁĄD": 0, "OSTRZEŻENIE": 1, "INFO": 2}[y["poziom"]], y["wiersz"])):
                if tylko_bledy and x["poziom"] != "BŁĄD":
                    continue
                print(f"{x['poziom']:<11} {Path(p).name}:{x['wiersz']} [{x['kod']}] {x['opis']}")
        liczby = Counter(x["poziom"] for w in wszystko.values() for x in w)
        print(f"Razem: {liczby['BŁĄD']} błędów, {liczby['OSTRZEŻENIE']} ostrzeżeń, {liczby['INFO']} informacji")
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
#
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `bloki-ui` · danaco-id-1063 · plik `scripts/kontrola-gotowca.py`
