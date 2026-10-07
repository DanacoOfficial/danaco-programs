#!/usr/bin/env python3
"""Kontrola dokumentu wygenerowanego przez carbone-render (PDF/DOCX/ODT/XLSX).

Uzycie: python3 kontrola_wyniku.py wynik.pdf dane.json
Sprawdza:
  - pozostale znaczniki szablonu ({d. ... }, {c. ...}, {#...}, {t(...)}) - zly zapis znacznika w szablonie,
  - slady pustych danych: undefined, null, NaN, [object Object],
  - liczby w formacie anglosaskim (1,234.56) - zly jezyk renderowania,
  - pokrycie danych: kazda wartosc tekstowa/liczbowa z JSON powinna wystapic w dokumencie
    (brak = znacznik pominiety, pusty wiersz petli, literowka w nazwie pola),
  - etykiety bez wartosci ("Termin:" i nic dalej),
  - PDF: czcionki osadzone (pdffonts), liczba stron.
Kod wyjscia: 0 - OK, 1 - ostrzezenia (brak pokrycia), 2 - bledy.
"""
import json
import re
import subprocess
import sys


def tekst(plik):
    if plik.endswith(".pdf"):   # bez -layout: tekst komorki tabeli zostaje razem
        return subprocess.run(["pdftotext", plik, "-"], capture_output=True, text=True).stdout
    if plik.endswith((".docx", ".odt")):
        return subprocess.run(["pandoc", plik, "-t", "plain", "--wrap=none"], capture_output=True, text=True).stdout
    if plik.endswith(".xlsx"):
        import zipfile
        z = zipfile.ZipFile(plik)
        return " ".join(z.read(n).decode("utf-8", "replace") for n in z.namelist() if n.startswith("xl/") and n.endswith(".xml"))
    sys.exit(f"nieobslugiwany format: {plik}")


def liscie(o, sciezka="d"):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from liscie(v, f"{sciezka}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from liscie(v, f"{sciezka}[{i}]")
    elif o not in (None, "", True, False):
        yield sciezka, o


def warianty(w):
    if isinstance(w, (int, float)):
        calk = f"{w:,.2f}".replace(",", " ").replace(".", ",")      # 4 000,00
        yield calk
        yield calk.replace(" ", " ")
        yield str(w)
        yield str(w).replace(".", ",")
        yield f"{int(w):,}".replace(",", " ") if float(w).is_integer() else str(w)
    else:
        yield str(w)
        yield str(w).split("T")[0]


def main():
    wynik, dane = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
    t = tekst(wynik)
    bez_spacji = re.sub(r"\s+", "", t)
    bledy, uwagi = [], []
    for m in sorted(set(re.findall(r"\{[dct#][^}]{0,60}\}?", t))):
        bledy.append(f"pozostaly znacznik: {m}")
    for s in ("undefined", "NaN", "[object Object]", "null"):
        if re.search(r"\b" + re.escape(s) + r"\b", t):
            bledy.append(f"slad pustych danych: {s}")
    for linia in t.splitlines():
        if re.fullmatch(r"\s*[^\W\d][\w .()/-]{1,40}:\s*", linia):
            uwagi.append(f"etykieta bez wartosci: {linia.strip()!r} (brak pola w danych albo literowka w znaczniku)")
    ang = re.findall(r"\b\d{1,3}(?:,\d{3})+\.\d{2}\b", t)
    if ang:
        bledy.append(f"liczby w formacie anglosaskim: {ang[:3]} (lang renderowania)")
    for sciezka, w in liscie(dane):
        if isinstance(w, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}.*", w):
            continue  # daty sa formatowane - sprawdz wzrokowo
        if not any(v and re.sub(r"\s+", "", v) in bez_spacji for v in warianty(w)):
            uwagi.append(f"nie znaleziono w dokumencie: {sciezka} = {w!r}")
    if wynik.endswith(".pdf"):
        f = subprocess.run(["pdffonts", wynik], capture_output=True, text=True).stdout.splitlines()[2:]
        nieosadz = [l.split()[0] for l in f if len(l.split()) > 4 and l.split()[-5] == "no"]
        if nieosadz:
            bledy.append(f"czcionki nieosadzone: {nieosadz}")
        strony = re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", wynik], capture_output=True, text=True).stdout)
        print(f"stron: {strony.group(1) if strony else '?'}")
    for b in bledy:
        print("BLAD:", b)
    for u in uwagi:
        print("UWAGA:", u)
    print("OK" if not bledy and not uwagi else "")
    sys.exit(2 if bledy else 1 if uwagi else 0)


if __name__ == "__main__":
    main()
