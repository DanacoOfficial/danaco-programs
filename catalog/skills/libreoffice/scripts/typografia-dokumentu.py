#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/typografia-dokumentu.py
#
# Stosuje polską typografię (program typografia-pl) do tekstu w DOCX i PPTX bez zmiany formatowania:
# poprawka trafia do tych samych przebiegów (w:t, a:t), więc pogrubienia, kolory, style i odsyłacze zostają.
# Użycie: python-dokumenty-2 typografia-dokumentu.py WE.docx|WE.pptx [WY] [--sprawdz] [--bez-tysiecy]
#   --sprawdz  nic nie zapisuje; wypisuje liczbę akapitów do poprawy i przykłady; kod 1, gdy są uwagi.
#   --bez-tysiecy  wyłącza grupowanie cyfr; domyślnie ciągi od ośmiu cyfr (KRS, REGON, rachunki) są chronione.
# Bez WY zapisuje obok pliku wejściowego z przyrostkiem -typografia.
import difflib
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from lxml import etree

ZNAK_WIERSZA = "\u2028"
IDENTYFIKATOR = re.compile(r"(?<![\d,.])\d{8,}(?!\d)")
PRZESTRZENIE = {
    ".docx": ("http://schemas.openxmlformats.org/wordprocessingml/2006/main",
              ("word/document.xml", "word/header", "word/footer", "word/footnotes", "word/endnotes")),
    ".pptx": ("http://schemas.openxmlformats.org/drawingml/2006/main",
              ("ppt/slides/slide", "ppt/notesSlides/notesSlide")),
}
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def chron_identyfikatory(tekst, schowek):
    def zastap(dopasowanie):
        schowek.append(dopasowanie.group(0))
        return f"ZZID{len(schowek) - 1}ZZ"
    return IDENTYFIKATOR.sub(zastap, tekst)


def przywroc_identyfikatory(tekst, schowek):
    return re.sub(r"ZZID(\d+)ZZ", lambda m: schowek[int(m.group(1))], tekst)


def popraw_teksty(teksty, grupuj_tysiace):
    schowek = []
    rdzenie = [chron_identyfikatory(t.strip(" "), schowek) for t in teksty]
    with tempfile.TemporaryDirectory() as katalog:
        we = Path(katalog) / "we.txt"
        we.write_text("\n".join(r.replace("\n", ZNAK_WIERSZA) for r in rdzenie) + "\n", encoding="utf-8")
        polecenie = ["typografia-pl", str(we)] + ([] if grupuj_tysiace else ["--bez", "tysiace"])
        wynik = subprocess.run(polecenie, capture_output=True, text=True, check=True)
    linie = wynik.stdout.split("\n")
    if linie and linie[-1] == "":
        linie.pop()
    if len(linie) != len(teksty):
        raise RuntimeError(f"typografia-pl zmieniła liczbę wierszy: {len(teksty)} -> {len(linie)}")
    odpowiedz = []
    for stary, nowy in zip(teksty, linie):
        poczatek = stary[:len(stary) - len(stary.lstrip(" "))]
        koniec = stary[len(stary.rstrip(" ")):]
        odpowiedz.append(poczatek + przywroc_identyfikatory(nowy.replace(ZNAK_WIERSZA, "\n"), schowek) + koniec)
    return odpowiedz


def zastosuj_do_wezlow(wezly, stary, nowy):
    granice, poczatek = [], 0
    for wezel in wezly:
        granice.append((poczatek, poczatek + len(wezel.text or "")))
        poczatek += len(wezel.text or "")
    teksty = [list(w.text or "") for w in wezly]
    operacje = difflib.SequenceMatcher(None, stary, nowy, autojunk=False).get_opcodes()
    for rodzaj, i1, i2, j1, j2 in reversed(operacje):
        if rodzaj == "equal":
            continue
        nalezace = [k for k, (a, b) in enumerate(granice) if a < i2 and b > i1] or [
            k for k, (a, b) in enumerate(granice) if a <= i1 <= b][:1]
        if not nalezace:
            continue
        pierwszy = nalezace[0]
        for k in nalezace:
            a, b = granice[k]
            od, do = max(i1, a) - a, min(i2, b) - a
            if k == pierwszy:
                teksty[k][od:do] = list(nowy[j1:j2])
            else:
                del teksty[k][od:do]
    for wezel, znaki in zip(wezly, teksty):
        tekst = "".join(znaki)
        if tekst != (wezel.text or ""):
            wezel.text = tekst
            wezel.set(XML_SPACE, "preserve")


def akapity_czesci(korzen, przestrzen):
    for akapit in korzen.iter(f"{{{przestrzen}}}p"):
        wezly = [w for w in akapit.iter(f"{{{przestrzen}}}t")
                 if not any(p.tag.endswith("}instrText") for p in w.iterancestors())]
        if wezly and "".join(w.text or "" for w in wezly).strip():
            yield wezly


def main():
    argumenty = [a for a in sys.argv[1:] if not a.startswith("--")]
    sprawdz = "--sprawdz" in sys.argv
    if not argumenty:
        sys.exit(__doc__)
    we = Path(argumenty[0])
    wy = Path(argumenty[1]) if len(argumenty) > 1 else we.with_name(we.stem + "-typografia" + we.suffix)
    if we.suffix.lower() not in PRZESTRZENIE:
        sys.exit("obsługiwane formaty: DOCX i PPTX")
    przestrzen, czesci = PRZESTRZENIE[we.suffix.lower()]
    with zipfile.ZipFile(we) as zrodlo:
        pozycje = zrodlo.infolist()
        dane = {p.filename: zrodlo.read(p.filename) for p in pozycje}
    drzewa = {n: etree.fromstring(d) for n, d in dane.items() if n.endswith(".xml") and n.startswith(czesci)}
    wszystkie = [w for korzen in drzewa.values() for w in akapity_czesci(korzen, przestrzen)]
    stare = ["".join(w.text or "" for w in wezly) for wezly in wszystkie]
    nowe = popraw_teksty(stare, "--bez-tysiecy" not in sys.argv) if stare else []
    zmienione = 0
    for wezly, stary, nowy in zip(wszystkie, stare, nowe):
        if stary == nowy:
            continue
        zmienione += 1
        if sprawdz:
            if zmienione <= 5:
                print(f"- {stary[:90]!r}\n  -> {nowy[:90]!r}")
            continue
        zastosuj_do_wezlow(wezly, stary, nowy)
    print(f"akapitów sprawdzonych: {len(stare)}, do poprawy: {zmienione}")
    if sprawdz:
        sys.exit(1 if zmienione else 0)
    with zipfile.ZipFile(wy, "w") as cel:
        for pozycja in pozycje:
            tresc = dane[pozycja.filename]
            if pozycja.filename in drzewa:
                tresc = etree.tostring(drzewa[pozycja.filename], xml_declaration=True, encoding="UTF-8",
                                       standalone=True)
            cel.writestr(pozycja, tresc, compress_type=pozycja.compress_type)
    print(f"zapisano {wy}")


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/typografia-dokumentu.py`
