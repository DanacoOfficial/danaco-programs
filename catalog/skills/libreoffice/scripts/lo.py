#!/usr/bin/python3
# skill: libreoffice
# danaco-id: danaco-id-0413
# program: libreoffice
# plik: scripts/lo.py
#
# Edycja plików Office bez okna przez UNO: własny, tymczasowy LibreOffice na wolnym porcie, operacje
# na otwartym dokumencie i bezpieczne zamknięcie (bez zombie oosplash, bez wspólnego profilu).
# Uruchamiaj systemowym interpreterem, który ma moduł uno: /usr/bin/python3 -I lo.py PODPOLECENIE …
#
#   info        PLIK                                  strony, słowa, style, kroje, tabele, obrazy, zmiany śledzone
#   zamien      WE WY WZORZEC ZAMIENNIK [--regex] [--wielkosc]   spacja we wzorcu zwykłym pasuje też do twardej
#   zamien      WE WY --mapa mapa.json [--regex]      słownik {"wzorzec": "zamiennik"}
#   aktualizuj  WE WY                                 pola, odsyłacze i spisy treści (numery stron)
#   spis        WE WY [--poziomy 2] [--tytul "Spis treści"]   spis treści przed pierwszym nagłówkiem 1
#   zmiany      WE WY akceptuj|odrzuc                 wszystkie zmiany śledzone
#   lista-zmian PLIK [--json]                         typ, autor i tekst każdej zmiany śledzonej
#   porownaj    STARY NOWY WYNIK                      wynik = NOWY ze zmianami śledzonymi względem STAREGO
#   polacz      WYNIK PLIK… [--bez-podzialu]          kolejne pliki Writera po pierwszym, każdy od nowej strony
#   przelicz    WE WY                                 Calc: pełne przeliczenie i zapis z wartościami w komórkach
#   eksport     WE WY.pdf [--pdfa 1|2|3] [--tagi] [--ua] [--strony 1-3]
#   wykonaj     SKRYPT.py WE [WY]                     własny skrypt; dostaje: uno, doc, ctx, desk, pv, polecenie
# Kod wyjścia: 0 sukces, 1 błąd operacji, 2 błędne użycie.
import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time

import uno
from com.sun.star.beans import PropertyValue

FILTRY_ZAPISU = {
    ".docx": "MS Word 2007 XML", ".doc": "MS Word 97", ".odt": "writer8", ".rtf": "Rich Text Format",
    ".xlsx": "Calc MS Excel 2007 XML", ".xls": "MS Excel 97", ".ods": "calc8", ".csv": "Text - txt - csv (StarCalc)",
    ".pptx": "Impress MS PowerPoint 2007 XML", ".ppt": "MS PowerPoint 97", ".odp": "impress8",
}
FILTRY_PDF = {"writer": "writer_pdf_Export", "calc": "calc_pdf_Export", "impress": "impress_pdf_Export",
              "draw": "draw_pdf_Export"}


def pv(nazwa, wartosc):
    p = PropertyValue()
    p.Name = nazwa
    p.Value = wartosc
    return p


def adres(sciezka):
    return uno.systemPathToFileUrl(os.path.abspath(sciezka))


def wolny_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


class Sesja:
    """Własny LibreOffice nasłuchujący na gnieździe; zamykany z dobiciem procesów potomnych."""

    def __init__(self, limit_startu=90):
        self.port = wolny_port()
        self.profil = tempfile.mkdtemp(prefix="lo-profil-", dir=os.environ.get("TMPDIR"))
        self.proces = subprocess.Popen(
            ["soffice", "--headless", "--norestore", "--invisible", "--nologo",
             "-env:UserInstallation=file://" + self.profil,
             f"--accept=socket,host=127.0.0.1,port={self.port};urp;"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        lokalny = uno.getComponentContext()
        rozwiazywacz = lokalny.ServiceManager.createInstanceWithContext(
            "com.sun.star.bridge.UnoUrlResolver", lokalny)
        start = time.time()
        while True:
            try:
                self.ctx = rozwiazywacz.resolve(
                    f"uno:socket,host=127.0.0.1,port={self.port};urp;StarOffice.ComponentContext")
                break
            except Exception:
                if time.time() - start > limit_startu or self.proces.poll() is not None:
                    self.zamknij()
                    raise RuntimeError("LibreOffice nie wystartował")
                time.sleep(0.3)
        self.otwarte = []
        self.smgr = self.ctx.ServiceManager
        self.desk = self.smgr.createInstanceWithContext("com.sun.star.frame.Desktop", self.ctx)

    def otworz(self, sciezka, tylko_odczyt=True):
        if not os.path.exists(sciezka):
            raise FileNotFoundError(sciezka)
        self.otwarte.append(os.path.abspath(sciezka))
        doc = self.desk.loadComponentFromURL(
            adres(sciezka), "_blank", 0,
            (pv("Hidden", True), pv("ReadOnly", tylko_odczyt), pv("MacroExecutionMode", 0)))
        if doc is None:
            raise RuntimeError(f"nie udało się otworzyć: {sciezka}")
        return doc

    def nowy(self, rodzaj="swriter"):
        return self.desk.loadComponentFromURL(f"private:factory/{rodzaj}", "_blank", 0, (pv("Hidden", True),))

    def polecenie(self, doc, komenda, **argumenty):
        ramka = doc.getCurrentController().getFrame()
        pomocnik = self.smgr.createInstanceWithContext("com.sun.star.frame.DispatchHelper", self.ctx)
        return pomocnik.executeDispatch(ramka, komenda, "", 0, tuple(pv(k, v) for k, v in argumenty.items()))

    def __enter__(self):
        return self

    def __exit__(self, *wyjatek):
        self.zamknij()
        return False

    def zamknij(self):
        try:
            self.desk.terminate()
        except Exception:
            pass
        for _ in range(20):
            if self.proces.poll() is not None:
                break
            time.sleep(0.25)
        try:
            os.killpg(self.proces.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
        shutil.rmtree(self.profil, ignore_errors=True)
        for sciezka in self.otwarte:
            blokada = os.path.join(os.path.dirname(sciezka), ".~lock." + os.path.basename(sciezka) + "#")
            if os.path.exists(blokada):
                os.unlink(blokada)


def sesja():
    return Sesja()


def rodzaj_dokumentu(doc):
    if doc.supportsService("com.sun.star.text.TextDocument"):
        return "writer"
    if doc.supportsService("com.sun.star.sheet.SpreadsheetDocument"):
        return "calc"
    if doc.supportsService("com.sun.star.presentation.PresentationDocument"):
        return "impress"
    return "draw"


def zapisz(doc, sciezka, **opcje_pdf):
    rozszerzenie = os.path.splitext(sciezka)[1].lower()
    if rozszerzenie == ".pdf":
        dane = {k: v for k, v in opcje_pdf.items() if v is not None}
        opcje = (pv("FilterName", FILTRY_PDF[rodzaj_dokumentu(doc)]),
                 pv("FilterData", uno.Any("[]com.sun.star.beans.PropertyValue",
                                          tuple(pv(k, v) for k, v in dane.items()))))
    elif rozszerzenie in FILTRY_ZAPISU:
        opcje = (pv("FilterName", FILTRY_ZAPISU[rozszerzenie]),)
    else:
        raise ValueError(f"nieznane rozszerzenie wyniku: {rozszerzenie}")
    os.makedirs(os.path.dirname(os.path.abspath(sciezka)), exist_ok=True)
    doc.storeToURL(adres(sciezka), opcje)
    if not os.path.getsize(sciezka):
        raise RuntimeError(f"pusty wynik: {sciezka}")


def liczba_zmian(doc):
    try:
        return doc.getRedlines().getCount()
    except Exception:
        return 0


def polecenie_info(args):
    with sesja() as s:
        doc = s.otworz(args.plik, tylko_odczyt=True)
        rodzaj = rodzaj_dokumentu(doc)
        wynik = {"plik": args.plik, "rodzaj": rodzaj}
        if rodzaj == "writer":
            sterownik = doc.getCurrentController()
            wynik["strony"] = sterownik.PageCount
            wynik["slowa"] = doc.WordCount
            wynik["znaki"] = doc.CharacterCount
            wynik["akapity"] = doc.ParagraphCount
            wynik["tabele"] = doc.getTextTables().getCount()
            wynik["obrazy"] = doc.getGraphicObjects().getCount()
            wynik["obrazy_bez_opisu"] = sum(
                1 for i in range(doc.getGraphicObjects().getCount())
                if not (doc.getGraphicObjects().getByIndex(i).Description or "").strip())
            wynik["spisy_i_indeksy"] = doc.getDocumentIndexes().getCount()
            wynik["pola"] = doc.getTextFields().createEnumeration().hasMoreElements()
            wynik["zmiany_sledzone"] = liczba_zmian(doc)
            uzyte = {}
            kroje = {}
            akapity = doc.getText().createEnumeration()
            while akapity.hasMoreElements():
                el = akapity.nextElement()
                if el.supportsService("com.sun.star.text.Paragraph"):
                    uzyte[el.ParaStyleName] = uzyte.get(el.ParaStyleName, 0) + 1
                    kroje[el.CharFontName] = kroje.get(el.CharFontName, 0) + 1
            wynik["style_akapitow"] = dict(sorted(uzyte.items(), key=lambda p: -p[1]))
            wynik["kroje_akapitow"] = dict(sorted(kroje.items(), key=lambda p: -p[1]))
        elif rodzaj == "calc":
            arkusze = doc.getSheets()
            wynik["arkusze"] = {}
            for nazwa in arkusze.getElementNames():
                ark = arkusze.getByName(nazwa)
                kursor = ark.createCursor()
                kursor.gotoEndOfUsedArea(False)
                wynik["arkusze"][nazwa] = {"wiersze": kursor.RangeAddress.EndRow + 1,
                                           "kolumny": kursor.RangeAddress.EndColumn + 1,
                                           "wykresy": ark.getCharts().getCount()}
        elif rodzaj == "impress":
            strony = doc.getDrawPages()
            wynik["slajdy"] = strony.getCount()
            wynik["ksztalty_na_slajd"] = [strony.getByIndex(i).getCount() for i in range(strony.getCount())]
        doc.close(True)
    print(json.dumps(wynik, ensure_ascii=False, indent=2))
    return 0


def polecenie_zamien(args):
    if args.mapa:
        with open(args.mapa, encoding="utf-8") as f:
            mapa = json.load(f)
    elif args.wzorzec is not None and args.zamiennik is not None:
        mapa = {args.wzorzec: args.zamiennik}
    else:
        print("podaj WZORZEC ZAMIENNIK albo --mapa", file=sys.stderr)
        return 2
    razem = 0
    with sesja() as s:
        doc = s.otworz(args.we, tylko_odczyt=False)
        for wzorzec, zamiennik in mapa.items():
            opis = doc.createReplaceDescriptor()
            if args.regex:
                opis.SearchString, opis.ReplaceString = wzorzec, zamiennik
            else:
                opis.SearchString = re.sub(r"([^\w ])", r"\\\1", wzorzec).replace(" ", "[ \u00a0]")
                opis.ReplaceString = re.sub(r"([\\&$])", r"\\\1", zamiennik)
            opis.SearchRegularExpression = True
            opis.SearchCaseSensitive = args.wielkosc
            ile = doc.replaceAll(opis)
            razem += ile
            print(f"{ile:5d}  {wzorzec!r} -> {zamiennik!r}")
        zapisz(doc, args.wy)
        doc.close(True)
    print(f"razem {razem} zamian, zapisano {args.wy}")
    return 0 if razem else 1


def polecenie_aktualizuj(args):
    with sesja() as s:
        doc = s.otworz(args.we, tylko_odczyt=False)
        if rodzaj_dokumentu(doc) != "writer":
            print("aktualizacja pól dotyczy Writera", file=sys.stderr)
            return 2
        doc.getCurrentController().PageCount
        doc.getTextFields().refresh()
        indeksy = doc.getDocumentIndexes()
        for i in range(indeksy.getCount()):
            indeksy.getByIndex(i).update()
        indeksy = doc.getDocumentIndexes()
        for i in range(indeksy.getCount()):
            indeksy.getByIndex(i).update()
        zapisz(doc, args.wy)
        print(f"zaktualizowano {indeksy.getCount()} spisów i indeksów, zapisano {args.wy}")
        doc.close(True)
    return 0


def polecenie_spis(args):
    with sesja() as s:
        doc = s.otworz(args.we, tylko_odczyt=False)
        if rodzaj_dokumentu(doc) != "writer":
            print("spis treści dotyczy Writera", file=sys.stderr)
            return 2
        akapity = doc.getText().createEnumeration()
        miejsce = None
        while akapity.hasMoreElements():
            el = akapity.nextElement()
            if el.supportsService("com.sun.star.text.Paragraph") and el.ParaStyleName == args.przed_stylem:
                miejsce = el
                break
        if miejsce is None:
            print(f"brak akapitu w stylu {args.przed_stylem!r}, przed którym wstawić spis", file=sys.stderr)
            return 1
        indeks = doc.createInstance("com.sun.star.text.ContentIndex")
        indeks.CreateFromOutline = True
        indeks.Level = args.poziomy
        indeks.Title = args.tytul
        kursor = doc.getText().createTextCursorByRange(miejsce.getStart())
        doc.getText().insertTextContent(kursor, indeks, False)
        indeks.update()
        zapisz(doc, args.wy)
        doc.close(True)
    print(f"wstawiono spis treści ({args.poziomy} poziomy), zapisano {args.wy}")
    return 0


def polecenie_zmiany(args):
    with sesja() as s:
        doc = s.otworz(args.we, tylko_odczyt=False)
        przed = liczba_zmian(doc)
        komenda = ".uno:AcceptAllTrackedChanges" if args.akcja == "akceptuj" else ".uno:RejectAllTrackedChanges"
        s.polecenie(doc, komenda)
        po = liczba_zmian(doc)
        zapisz(doc, args.wy)
        doc.close(True)
    print(f"zmiany śledzone: przed {przed}, po {po}; zapisano {args.wy}")
    return 0 if po == 0 else 1


def polecenie_lista_zmian(args):
    with sesja() as s:
        doc = s.otworz(args.plik)
        wyliczenie = doc.getRedlines().createEnumeration()
        pozycje = []
        while wyliczenie.hasMoreElements():
            zmiana = wyliczenie.nextElement()
            try:
                poczatek = zmiana.getPropertyValue("RedlineStart")
                koniec = zmiana.getPropertyValue("RedlineEnd")
                kursor = doc.getText().createTextCursorByRange(
                    poczatek.getStart() if hasattr(poczatek, "getStart") else poczatek)
                kursor.gotoRange(koniec.getEnd() if hasattr(koniec, "getEnd") else koniec, True)
                tekst = kursor.getString()
            except Exception:
                tekst = "(zakres w tabeli lub nagłówku)"
            pozycje.append({"typ": zmiana.getPropertyValue("RedlineType"),
                            "autor": zmiana.getPropertyValue("RedlineAuthor"), "tekst": tekst})
        doc.close(True)
    if args.json:
        print(json.dumps(pozycje, ensure_ascii=False, indent=2))
    else:
        for numer, pozycja in enumerate(pozycje, 1):
            print(f"{numer:3d} {pozycja['typ']:8s} {pozycja['autor']}: {pozycja['tekst'][:100]!r}")
        print(f"razem {len(pozycje)} zmian")
    return 0


def polecenie_porownaj(args):
    with sesja() as s:
        doc = s.otworz(args.nowy, tylko_odczyt=False)
        s.polecenie(doc, ".uno:CompareDocuments", URL=adres(args.stary), NoAcceptDialog=True)
        zmian = liczba_zmian(doc)
        zapisz(doc, args.wynik)
        doc.close(True)
    print(f"zmian śledzonych: {zmian}; zapisano {args.wynik}")
    return 0


def polecenie_polacz(args):
    with sesja() as s:
        doc = s.otworz(args.pliki[0], tylko_odczyt=False)
        ostatni = None
        akapity = doc.getText().createEnumeration()
        while akapity.hasMoreElements():
            ostatni = akapity.nextElement()
        if ostatni is not None and not ostatni.supportsService("com.sun.star.text.Paragraph"):
            print("pierwszy plik kończy się tabelą, w którą wpadłoby wstawianie; użyj docxcompose", file=sys.stderr)
            return 1
        for plik in args.pliki[1:]:
            kursor = doc.getText().createTextCursor()
            kursor.gotoEnd(False)
            if not args.bez_podzialu:
                doc.getText().insertControlCharacter(kursor, 0, False)
                kursor.gotoEnd(False)
                kursor.setPropertyValue("BreakType", uno.Enum("com.sun.star.style.BreakType", "PAGE_BEFORE"))
            kursor.insertDocumentFromURL(adres(plik), ())
        stron = doc.getCurrentController().PageCount
        zapisz(doc, args.wynik)
        doc.close(True)
    print(f"połączono {len(args.pliki)} plików, stron {stron}, zapisano {args.wynik}")
    return 0


def polecenie_przelicz(args):
    with sesja() as s:
        doc = s.otworz(args.we, tylko_odczyt=False)
        if rodzaj_dokumentu(doc) != "calc":
            print("przeliczenie dotyczy Calca", file=sys.stderr)
            return 2
        doc.calculateAll()
        bledy = []
        arkusze = doc.getSheets()
        for nazwa in arkusze.getElementNames():
            ark = arkusze.getByName(nazwa)
            kursor = ark.createCursor()
            kursor.gotoEndOfUsedArea(False)
            for r in range(kursor.RangeAddress.EndRow + 1):
                for k in range(kursor.RangeAddress.EndColumn + 1):
                    kom = ark.getCellByPosition(k, r)
                    if kom.getFormula().startswith("=") and kom.getError():
                        bledy.append(f"{nazwa}!{kom.AbsoluteName.split('.')[-1]}: {kom.String}")
        zapisz(doc, args.wy)
        doc.close(True)
    for b in bledy[:50]:
        print("błąd formuły:", b)
    print(f"przeliczono, błędów formuł: {len(bledy)}; zapisano {args.wy}")
    return 1 if bledy else 0


def polecenie_eksport(args):
    opcje = {}
    if args.pdfa:
        opcje["SelectPdfVersion"] = int(args.pdfa)
    if args.tagi or args.ua:
        opcje["UseTaggedPDF"] = True
    if args.ua:
        opcje["PDFUACompliance"] = True
    if args.strony:
        opcje["PageRange"] = args.strony
    with sesja() as s:
        doc = s.otworz(args.we, tylko_odczyt=True)
        zapisz(doc, args.wy, **opcje)
        doc.close(True)
    print(f"zapisano {args.wy}")
    return 0


def polecenie_wykonaj(args):
    with sesja() as s:
        doc = s.otworz(args.we, tylko_odczyt=False)
        przestrzen = {"uno": uno, "doc": doc, "ctx": s.ctx, "desk": s.desk, "pv": pv,
                      "polecenie": lambda komenda, **a: s.polecenie(doc, komenda, **a), "zapisz": zapisz,
                      "WY": args.wy}
        with open(args.skrypt, encoding="utf-8") as f:
            kod = compile(f.read(), args.skrypt, "exec")
        exec(kod, przestrzen)
        if args.wy:
            zapisz(doc, args.wy)
        doc.close(True)
    return 0


def parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    pod = p.add_subparsers(dest="cmd", required=True)
    a = pod.add_parser("info"); a.add_argument("plik"); a.set_defaults(f=polecenie_info)
    a = pod.add_parser("zamien"); a.add_argument("we"); a.add_argument("wy")
    a.add_argument("wzorzec", nargs="?"); a.add_argument("zamiennik", nargs="?")
    a.add_argument("--mapa"); a.add_argument("--regex", action="store_true"); a.add_argument("--wielkosc", action="store_true")
    a.set_defaults(f=polecenie_zamien)
    a = pod.add_parser("aktualizuj"); a.add_argument("we"); a.add_argument("wy"); a.set_defaults(f=polecenie_aktualizuj)
    a = pod.add_parser("zmiany"); a.add_argument("we"); a.add_argument("wy")
    a.add_argument("akcja", choices=["akceptuj", "odrzuc"]); a.set_defaults(f=polecenie_zmiany)
    a = pod.add_parser("spis"); a.add_argument("we"); a.add_argument("wy")
    a.add_argument("--poziomy", type=int, default=2); a.add_argument("--tytul", default="Spis treści")
    a.add_argument("--przed-stylem", default="Heading 1"); a.set_defaults(f=polecenie_spis)
    a = pod.add_parser("lista-zmian"); a.add_argument("plik"); a.add_argument("--json", action="store_true")
    a.set_defaults(f=polecenie_lista_zmian)
    a = pod.add_parser("porownaj"); a.add_argument("stary"); a.add_argument("nowy"); a.add_argument("wynik")
    a.set_defaults(f=polecenie_porownaj)
    a = pod.add_parser("polacz"); a.add_argument("wynik"); a.add_argument("pliki", nargs="+")
    a.add_argument("--bez-podzialu", action="store_true"); a.set_defaults(f=polecenie_polacz)
    a = pod.add_parser("przelicz"); a.add_argument("we"); a.add_argument("wy"); a.set_defaults(f=polecenie_przelicz)
    a = pod.add_parser("eksport"); a.add_argument("we"); a.add_argument("wy")
    a.add_argument("--pdfa", choices=["1", "2", "3"]); a.add_argument("--tagi", action="store_true"); a.add_argument("--ua", action="store_true")
    a.add_argument("--strony")
    a.set_defaults(f=polecenie_eksport)
    a = pod.add_parser("wykonaj"); a.add_argument("skrypt"); a.add_argument("we"); a.add_argument("wy", nargs="?")
    a.set_defaults(f=polecenie_wykonaj)
    return p


if __name__ == "__main__":
    argumenty = parser().parse_args()
    try:
        sys.exit(argumenty.f(argumenty))
    except Exception as blad:
        print(f"błąd: {type(blad).__name__}: {blad}", file=sys.stderr)
        sys.exit(1)

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `libreoffice` · danaco-id-0413 · plik `scripts/lo.py`
