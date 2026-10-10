#!/usr/bin/env python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/kontrola-wizualna.py
#
# Pętla wzroku dla dokumentów Office: renderuje DOCX, XLSX, PPTX, ODT (albo gotowy PDF) silnikiem LibreOffice,
# zapisuje strony jako PNG i arkusz podglądu do obejrzenia, a potem mierzy to, co widać: kroje i ich zamienniki,
# strony puste, nagłówki osierocone na dole strony, tekst przy krawędzi, drobny druk, "###" w arkuszu.
# Użycie: python-dokumenty-2 kontrola-wizualna.py PLIK… [--katalog WYNIKI] [--dpi 90] [--strony-max N] [--json]
# Wynik: WYNIKI/strona-N.png, WYNIKI/arkusz.png (do narzędzia Read), WYNIKI/plik.pdf. Kod 0 brak błędów, 1 błędy.
# Kilka plików (warianty układu): każdy w WYNIKI/nazwa/, a WYNIKI/warianty.png zestawia ich pierwsze strony.
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from statistics import median

SKRYPTY = Path(__file__).resolve().parent
IGNOROWANE_KROJE = {"Courier", "Symbol", "Wingdings", "Wingdings 2", "Wingdings 3", "Webdings"}
ZAMIENNIKI_METRYCZNE = {
    "Calibri": {"Carlito"}, "Cambria": {"Caladea"}, "Arial": {"Arimo", "Liberation Sans"},
    "Times New Roman": {"Tinos", "Liberation Serif"}, "Courier New": {"Cousine", "Liberation Mono"},
}
PROGI = {
    "docx": {"min_pt": 7.5, "krawedz_pt": 28}, "odt": {"min_pt": 7.5, "krawedz_pt": 28},
    "xlsx": {"min_pt": 7.0, "krawedz_pt": 20}, "pptx": {"min_pt": 12.0, "krawedz_pt": 20},
    "pdf": {"min_pt": 7.5, "krawedz_pt": 20},
}


def uruchom(polecenie, **opcje):
    return subprocess.run(polecenie, capture_output=True, text=True, **opcje)


def kroje_zadeklarowane(sciezka):
    nazwy = set()
    with zipfile.ZipFile(sciezka) as z:
        for nazwa in z.namelist():
            if not nazwa.endswith(".xml") or not nazwa.startswith(("word/", "xl/", "ppt/")) \
                    or nazwa.startswith(("word/numbering", "word/fontTable", "word/settings")):
                continue
            tresc = z.read(nazwa).decode("utf-8", "ignore")
            nazwy.update(re.findall(r'w:ascii="([^"]+)"', tresc))
            nazwy.update(re.findall(r'<font>.*?<name val="([^"]+)"', tresc, re.S))
            nazwy.update(re.findall(r'<name val="([^"]+)"', tresc))
            nazwy.update(re.findall(r'<a:latin typeface="([^"]+)"', tresc))
        motyw = [n for n in z.namelist() if "theme/theme" in n and n.endswith(".xml")]
        uzywa_motywu = any(
            "asciiTheme" in z.read(n).decode("utf-8", "ignore") for n in z.namelist() if n == "word/styles.xml")
        if motyw and (uzywa_motywu or sciezka.endswith((".xlsx", ".pptx"))):
            tresc = z.read(motyw[0]).decode("utf-8", "ignore")
            nazwy.update(re.findall(r"<a:(?:major|minor)Font>\s*<a:latin typeface=\"([^\"]+)\"", tresc))
    return {n for n in nazwy if n and not n.startswith("+") and n not in IGNOROWANE_KROJE}


def zainstalowane():
    wynik = uruchom(["fc-list", ":", "family"])
    rodziny = set()
    for wiersz in wynik.stdout.splitlines():
        for czesc in wiersz.split(","):
            rodziny.add(czesc.strip())
    return rodziny


def analiza_krojow(sciezka_zrodla, pdf, raport):
    pdffonts = uruchom(["pdffonts", str(pdf)]).stdout.splitlines()[2:]
    nieosadzone = [w.split()[0] for w in pdffonts if w.split()[-5:-4] == ["no"]]
    if nieosadzone:
        raport("BŁĄD", "kroje-nieosadzone", "kroje bez osadzenia w PDF: " + ", ".join(nieosadzone))
    uzyte = sorted({re.sub(r"^[A-Z]{6}\+", "", w.split()[0]) for w in pdffonts})
    raport("INFO", "kroje-w-pdf", ", ".join(uzyte) or "brak")
    if sciezka_zrodla.suffix.lower() == ".pdf":
        return
    rodziny = zainstalowane()
    for nazwa in sorted(kroje_zadeklarowane(str(sciezka_zrodla))):
        if nazwa in rodziny:
            continue
        zamiennik = uruchom(["fc-match", nazwa, "-f", "%{family}"]).stdout.split(",")[0]
        if zamiennik in ZAMIENNIKI_METRYCZNE.get(nazwa, set()):
            raport("INFO", "krój-zamiennik", f"{nazwa} -> {zamiennik} (zamiennik o tych samych wymiarach liter)")
        else:
            raport("UWAGA", "kroj-bez-zamiennika", f"krój {nazwa} nie istnieje na serwerze; w PDF użyto: "
                                                    f"{', '.join(uzyte)}: łamanie wierszy i liczba stron różnią się "
                                                    f"od edytora odbiorcy")


def analiza_stron(pdf, rodzaj, raport, strony_max):
    import pdfplumber
    progi = PROGI[rodzaj]
    with pdfplumber.open(str(pdf)) as dokument:
        liczba = len(dokument.pages)
        raport("INFO", "strony", f"{liczba} stron, {dokument.pages[0].width:.0f} x {dokument.pages[0].height:.0f} pt")
        if strony_max and liczba > strony_max:
            raport("BŁĄD", "za-dlugi", f"{liczba} stron przy limicie {strony_max}")
        for numer, strona in enumerate(dokument.pages, 1):
            znaki = [z for z in strona.chars if z["text"].strip()]
            if not znaki:
                raport("BŁĄD" if rodzaj != "xlsx" else "UWAGA", "strona-pusta", f"strona {numer} bez tekstu")
                continue
            szer, wys = strona.width, strona.height
            lewo, prawo = min(z["x0"] for z in znaki), max(z["x1"] for z in znaki)
            gora = min(z["top"] for z in znaki)
            if lewo < 10 or prawo > szer - 10 or gora < 10:
                raport("BŁĄD", "tekst-przy-krawedzi", f"strona {numer}: tekst {lewo:.0f}..{prawo:.0f} pt na stronie "
                                                       f"szerokiej {szer:.0f} pt (obcięcie przy druku)")
            elif lewo < progi["krawedz_pt"] and rodzaj in ("docx", "odt"):
                raport("UWAGA", "waski-margines", f"strona {numer}: lewy margines {lewo / 72 * 25.4:.0f} mm")
            rozmiary = [z["size"] for z in znaki]
            maly = [s for s in rozmiary if s < progi["min_pt"]]
            if maly and len(maly) > 0.02 * len(rozmiary):
                raport("UWAGA", "drobny-druk", f"strona {numer}: {len(maly)} znaków poniżej {progi['min_pt']} pt "
                                               f"(najmniejszy {min(maly):.1f} pt)")
            tekst = "".join(z["text"] for z in znaki)
            if "###" in tekst:
                raport("BŁĄD", "kratki-w-komorce", f"strona {numer}: ### w komórce, kolumna za wąska")
            if rodzaj == "pptx":
                slowa = len(strona.extract_words())
                if slowa > 90:
                    raport("UWAGA", "gesty-slajd", f"slajd {numer}: {slowa} słów")
                dol = max([z["bottom"] for z in znaki if not (z["x0"] > szer * 0.8 and z["bottom"] > wys * 0.9)] or [0])
                if dol > wys * 0.93:
                    raport("UWAGA", "tekst-nisko", f"slajd {numer}: tekst schodzi do {dol / wys * 100:.0f}% wysokości")
            if rodzaj in ("docx", "odt") and numer < liczba:
                wiersze = strona.extract_text_lines()
                if wiersze:
                    wzorcowy = median(z["size"] for z in znaki)
                    ostatni = wiersze[-1]
                    zn = ostatni["chars"]
                    if zn and median(c["size"] for c in zn) >= wzorcowy * 1.15 and "Bold" in zn[0]["fontname"] \
                            and len(ostatni["text"]) < 90 and ostatni["bottom"] < wys - 40:
                        raport("BŁĄD", "naglowek-na-dole", f"strona {numer}: nagłówek {ostatni['text'][:40]!r} "
                                                           f"jest ostatnim wierszem strony")
            if rodzaj in ("docx", "odt") and numer == liczba and liczba > 1:
                if len(strona.extract_text_lines()) <= 3:
                    raport("UWAGA", "krotka-ostatnia-strona", f"ostatnia strona ma {len(strona.extract_text_lines())} "
                                                              f"wierszy: skróć albo zmień łamanie")


def analiza_obrazow(pdf, raport):
    wynik = uruchom(["pdfimages", "-list", str(pdf)]).stdout.splitlines()[2:]
    niskie = []
    for wiersz in wynik:
        kolumny = wiersz.split()
        try:
            ppi = int(kolumny[12])
        except (IndexError, ValueError):
            continue
        if ppi < 120:
            niskie.append(ppi)
    if niskie:
        raport("UWAGA", "obraz-niska-rozdzielczosc", f"{len(niskie)} obrazów poniżej 120 ppi (najniższy {min(niskie)}): "
                                                       f"rozmyte na wydruku")


def arkusz_podgladu(katalog, liczba, rodzaj):
    from PIL import Image, ImageDraw
    obrazy = [Image.open(katalog / f"strona-{i}.png") for i in range(1, min(liczba, 12) + 1)]
    kolumny = 2 if rodzaj == "pptx" else 4
    szer_miniatury = 520 if rodzaj == "pptx" else 340
    miniatury = []
    for obraz in obrazy:
        wysokosc = int(obraz.height * szer_miniatury / obraz.width)
        miniatury.append(obraz.resize((szer_miniatury, wysokosc), Image.LANCZOS))
    wiersze = (len(miniatury) + kolumny - 1) // kolumny
    wys_komorki = max(m.height for m in miniatury) + 12
    arkusz = Image.new("RGB", (kolumny * (szer_miniatury + 12) + 12, wiersze * wys_komorki + 12), "#8A939B")
    rysunek = ImageDraw.Draw(arkusz)
    for i, miniatura in enumerate(miniatury):
        x, y = 12 + (i % kolumny) * (szer_miniatury + 12), 12 + (i // kolumny) * wys_komorki
        arkusz.paste(miniatura, (x, y))
        rysunek.rectangle([x, y, x + 34, y + 20], fill="#17283B")
        rysunek.text((x + 8, y + 4), str(i + 1), fill="white")
    arkusz.save(katalog / "arkusz.png")


def dlugosc_wiersza(pdf, raport):
    import pdfplumber
    with pdfplumber.open(str(pdf)) as dokument:
        dlugosci = []
        for strona in dokument.pages[:6]:
            for wiersz in strona.extract_text_lines():
                if len(wiersz["text"]) >= 40:
                    dlugosci.append(len(wiersz["text"]))
    if len(dlugosci) < 8:
        return
    dlugosci.sort()
    typowa = dlugosci[int(len(dlugosci) * 0.75)]
    if typowa > 100:
        raport("UWAGA", "dlugi-wiersz", f"typowy wiersz ma {typowa} znaków (czytelnie 45-90): zwęź blok tekstu "
                                        f"marginesami albo powiększ krój")
    else:
        raport("INFO", "dlugosc-wiersza", f"typowy wiersz {typowa} znaków")


def kontroluj(zrodlo, katalog, opcje):
    katalog.mkdir(parents=True, exist_ok=True)
    rodzaj = zrodlo.suffix.lower().lstrip(".")
    if rodzaj not in PROGI:
        sys.exit("obsługiwane: docx, odt, xlsx, pptx, pdf")
    pozycje = []

    def raport(poziom, kod, opis):
        pozycje.append({"poziom": poziom, "kod": kod, "opis": opis})

    if rodzaj == "pdf":
        pdf = zrodlo
    else:
        wynik = uruchom(["bash", str(SKRYPTY / "konwertuj.sh"), "pdf", str(katalog), str(zrodlo)])
        pdf = katalog / (zrodlo.stem + ".pdf")
        if wynik.returncode or not pdf.exists():
            print("konwersja do PDF nie powiodła się:", wynik.stderr or wynik.stdout, file=sys.stderr)
            sys.exit(1)
    dpi = int(opcje.get("--dpi", "110" if rodzaj != "pptx" else "80"))
    uruchom(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(katalog / "strona")], check=True)
    for plik in katalog.glob("strona-*.png"):
        numer = int(plik.stem.split("-")[-1])
        docelowa = katalog / f"strona-{numer}.png"
        if plik != docelowa:
            plik.replace(docelowa)
    liczba = len(list(katalog.glob("strona-*.png")))
    analiza_krojow(zrodlo, pdf, raport)
    analiza_stron(pdf, "docx" if rodzaj == "odt" else rodzaj, raport, int(opcje.get("--strony-max", "0")))
    if rodzaj in ("docx", "odt"):
        dlugosc_wiersza(pdf, raport)
    analiza_obrazow(pdf, raport)
    arkusz_podgladu(katalog, liczba, rodzaj)
    return pozycje, liczba


def arkusz_wariantow(katalogi, nazwy, wynik):
    from PIL import Image, ImageDraw
    obrazy = [Image.open(k / "strona-1.png") for k in katalogi]
    szer = 420
    miniatury = [o.resize((szer, int(o.height * szer / o.width)), Image.LANCZOS) for o in obrazy]
    wys = max(m.height for m in miniatury)
    plansza = Image.new("RGB", (len(miniatury) * (szer + 12) + 12, wys + 48), "#8A939B")
    rysunek = ImageDraw.Draw(plansza)
    for i, (m, nazwa) in enumerate(zip(miniatury, nazwy)):
        x = 12 + i * (szer + 12)
        plansza.paste(m, (x, 36))
        rysunek.text((x, 12), nazwa[:60], fill="white")
    plansza.save(wynik)


def main():
    argumenty = sys.argv[1:]
    opcje_z_wartoscia = ("--katalog", "--dpi", "--strony-max")
    pliki = [a for i, a in enumerate(argumenty)
             if not a.startswith("--") and (i == 0 or argumenty[i - 1] not in opcje_z_wartoscia)]
    if not pliki:
        sys.exit(__doc__)
    opcje = {o: argumenty[argumenty.index(o) + 1] for o in opcje_z_wartoscia if o in argumenty}
    baza = Path(opcje.get("--katalog", "kontrola-wizualna")).resolve()
    wszystkie, katalogi = {}, []
    for plik in pliki:
        zrodlo = Path(plik).resolve()
        katalog = baza if len(pliki) == 1 else baza / zrodlo.stem
        wszystkie[zrodlo.name], _ = kontroluj(zrodlo, katalog, opcje)
        katalogi.append(katalog)
    if len(pliki) > 1:
        arkusz_wariantow(katalogi, list(wszystkie), baza / "warianty.png")
    bledy = 0
    for nazwa, pozycje in wszystkie.items():
        if "--json" in argumenty:
            print(json.dumps({nazwa: pozycje}, ensure_ascii=False, indent=2))
        else:
            if len(pliki) > 1:
                print(f"== {nazwa}")
            for p in pozycje:
                print(f"{p['poziom']:6s} {p['kod']}: {p['opis']}")
        bledy += sum(1 for p in pozycje if p["poziom"] == "BŁĄD")
        if "--json" not in argumenty:
            uwagi = sum(1 for p in pozycje if p["poziom"] == "UWAGA")
            print(f"podsumowanie: błędów {sum(1 for p in pozycje if p['poziom'] == 'BŁĄD')}, uwag {uwagi}")
    if "--json" not in argumenty:
        podglad = baza / ("warianty.png" if len(pliki) > 1 else "arkusz.png")
        print(f"obejrzyj {podglad}")
    sys.exit(1 if bledy else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/kontrola-wizualna.py`
