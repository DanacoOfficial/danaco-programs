#!/usr/bin/python3
"""Serwer MCP (stdio) katalogu programow Danaco.

Przeszukuje rejestr /danaco-nexus/danaco-programs/katalog/rejestr/*.json i skille
/danaco-nexus/danaco-programs/katalog/skille/<nazwa>/SKILL.md. Model dostaje krotki wykaz
(dzialy, trafienia wyszukiwania), a pelny opis i skill programu - dopiero wtedy,
gdy o niego poprosi (narzedzia `opis` i `skill`).

Bez zaleznosci zewnetrznych: JSON-RPC 2.0, jedna wiadomosc na linie (MCP stdio).
Rejestr czytany przy kazdym wywolaniu - nowe wpisy widac bez restartu.
Katalog rejestru mozna przestawic zmienna DANACO_KATALOG (np. do testu pakietu).

Zasoby (/danaco-nexus/danaco-programs/zasoby: kroje, ikony, logotypy, zdjecia, grafika, 3D, media, biblioteki npm...):
`zasoby_wykaz` i `zasoby_szukaj` czytaja manifest.json kolekcji; `kroje`, `logo`, `zdjecia` wywoluja
polecenia kroje-szukaj, logo-marki, zdjecia-szukaj; `ikony` przeszukuje indeks 412 tys. nazw ikon.
"""
import glob
import json
import os
import re
import subprocess
import sys
import unicodedata

KATALOG = os.environ.get("DANACO_KATALOG", "/danaco-nexus/danaco-programs/katalog")
REJESTR = os.path.join(KATALOG, "rejestr")
SKILLE = os.path.join(KATALOG, "skille")
WERSJA_PROTOKOLU = "2025-06-18"
ZASOBY = os.environ.get("DANACO_ZASOBY", "/danaco-nexus/danaco-programs/zasoby")
BIN = "/danaco-nexus/danaco-programs/bin"
INDEKS_IKON = os.path.join(ZASOBY, "web", "ikony", "indeks-nazw.tsv")

OPIS_KATEGORII = {
    "kod": "jezyki, kompilatory, lintery, formatery, debugery, testy jednostkowe",
    "web": "strony i aplikacje WWW, CMS, sklepy, serwery aplikacji",
    "tresci": "copywriting, jezyk polski, korekta, czytelnosc, teksty marketingowe",
    "seo": "pozycjonowanie, audyt stron, metadane",
    "grafika": "grafika 2D/3D, logo i CI, obraz, audio, wideo, animacja",
    "testy": "testy E2E, przegladarki, bramki jakosci, wydajnosc",
    "bezpieczenstwo": "skanery podatnosci, sekrety, SAST/DAST",
    "dane": "bazy danych, dokumenty, PDF, OCR, konwersje",
    "devops": "system, kontenery, siec, powloka, archiwa",
    "inne": "pozostale",
}


def opisy_dzialow():
    """Dzialy rejestru z katalog/dzialy.json (jedno zdanie o kazdym); zapasowo stare kategorie."""
    try:
        with open(os.path.join(KATALOG, "dzialy.json"), encoding="utf-8") as f:
            d = json.load(f)
        if isinstance(d, dict) and d:
            return d
    except (OSError, ValueError):
        pass
    return dict(OPIS_KATEGORII)


def dzial_wpisu(w):
    return w.get("dzial") or w.get("_dzial") or w.get("kategoria") or "inne"


def bez_ogonkow(tekst):
    tekst = unicodedata.normalize("NFKD", (tekst or "").lower()).replace("ł", "l")
    return "".join(z for z in tekst if not unicodedata.combining(z))


POMIJANE = {"dla", "jak", "sie", "nie", "oraz", "albo", "jest", "czy", "the", "and", "for", "with", "przez",
            "ktory", "ktora", "ktore", "mam", "chce", "potrzebuje", "zrob", "program", "narzedzie"}


def tokeny(zapytanie):
    """Slowa zapytania bez ogonkow: (slowo, rdzen). Rdzen = poczatek bez koncowki, zeby polska odmiana
    i warianty angielskie trafialy ('zdjecia' ~ 'zdjec', 'copywriting' ~ 'copywriterskich')."""
    wynik = []
    for t in re.split(r"[\s,;:/()]+", bez_ogonkow(zapytanie)):
        t = t.strip(".-_'\"")
        if len(t) < 3 or t in POMIJANE:
            continue
        wynik.append((t, t[:max(5, len(t) - 3)] if len(t) > 6 else t))
    return wynik


def dopasowanie(slowa, tekst, nazwa):
    """(liczba trafionych slow, punkty): pelne slowo 10, rdzen 6, w nazwie +5, nazwa = slowo +20."""
    trafione, punkty = 0, 0
    for t, rdzen in slowa:
        if t in tekst:
            trafione += 1; punkty += 10
        elif rdzen in tekst:
            trafione += 1; punkty += 6
        else:
            continue
        if rdzen in nazwa:
            punkty += 5
        if nazwa == t:
            punkty += 20
    return trafione, punkty


def wczytaj_rejestr():
    wpisy = []
    for plik in sorted(glob.glob(os.path.join(REJESTR, "*.json"))):
        try:
            with open(plik, encoding="utf-8") as f:
                dane = json.load(f)
        except (OSError, ValueError):
            continue
        dzial = dane.get("dzial", os.path.basename(plik)[:-5])
        for w in dane.get("narzedzia", []):
            w = dict(w)
            w["_dzial"] = dzial
            wpisy.append(w)
    return wpisy


def sciezka_skilla(polecenie, wpis=None):
    if wpis and wpis.get("skill"):
        sk = str(wpis["skill"])
        for p in (sk, os.path.join(sk, "SKILL.md"), os.path.join(SKILLE, sk, "SKILL.md")):
            if os.path.isfile(p):
                return p
    polecenie = polecenie or ""
    kandydaci = [polecenie, polecenie.split()[0] if polecenie.split() else "",
                 re.sub(r"[^a-z0-9-]+", "-", bez_ogonkow(polecenie)).strip("-")]
    for k in kandydaci:
        p = os.path.join(SKILLE, k, "SKILL.md")
        if k and os.path.isfile(p):
            return p
    return None


_OPISY_SKILLI = {}


def opis_skilla(sciezka):
    """Pole description z frontmatter SKILL.md (wyzwalacze jezykiem zadan); pamiec wg mtime."""
    if not sciezka:
        return ""
    try:
        mt = os.path.getmtime(sciezka)
    except OSError:
        return ""
    buf = _OPISY_SKILLI.get(sciezka)
    if buf and buf[0] == mt:
        return buf[1]
    opis = ""
    try:
        with open(sciezka, encoding="utf-8") as f:
            poczatek = f.read(4096)
        m = re.search(r"^description:\s*(.+?)(?:\n[a-z_]+:|\n---)", poczatek, re.S | re.M)
        if m:
            opis = " ".join(m.group(1).split())
    except OSError:
        pass
    _OPISY_SKILLI[sciezka] = (mt, opis)
    return opis


def tekst_wpisu(w):
    """(tekst z rejestru, opis ze skilla) - rejestr wazy w wyszukiwaniu wiecej niz skill."""
    pola = [w.get("polecenie", ""), w.get("do_czego", ""), dzial_wpisu(w),
            " ".join(w.get("kiedy_uzywac", [])), w.get("wywolanie", "")]
    return bez_ogonkow(" ".join(pola)), bez_ogonkow(opis_skilla(sciezka_skilla(w.get("polecenie", ""), w)))


def skrot(w):
    return {
        "polecenie": w.get("polecenie"),
        "dzial": dzial_wpisu(w),
        "do_czego": w.get("do_czego"),
        "dostepny": os.path.exists(w.get("sciezka", "")),
        "skill": bool(sciezka_skilla(w.get("polecenie", ""), w)),
    }


def szukaj(zapytanie="", dzial=None, kategoria=None, limit=25):
    dzial = dzial or kategoria
    slowa = tokeny(zapytanie)
    wyniki = []
    for w in wczytaj_rejestr():
        if dzial and dzial_wpisu(w) != dzial:
            continue
        punkty = 0
        if slowa:
            glowny, ze_skilla = tekst_wpisu(w)
            nazwa = bez_ogonkow(w.get("polecenie", ""))
            t1, p1 = dopasowanie(slowa, glowny, nazwa)
            t2, p2 = dopasowanie([x for x in slowa if x[1] not in glowny], ze_skilla, nazwa)
            trafione = t1 + t2
            if trafione == 0:
                continue
            # rejestr w pelni, skill w 40 %; premia za trafienie wszystkich slow, wieksza w rejestrze
            punkty = p1 + (p2 * 2) // 5 + 15 * trafione * trafione // len(slowa) + 10 * t1 * t1 // len(slowa)
        wyniki.append((punkty, w))
    wyniki.sort(key=lambda p: (-p[0], p[1].get("polecenie", "")))
    return {"liczba": len(wyniki), "wyniki": [skrot(w) for _, w in wyniki[: max(1, min(int(limit), 200))]]}


def wykaz():
    opisy = opisy_dzialow()
    dzialy = {}
    for w in wczytaj_rejestr():
        d = dzialy.setdefault(dzial_wpisu(w), {"liczba": 0, "przyklady": []})
        d["liczba"] += 1
        if len(d["przyklady"]) < 8:
            d["przyklady"].append(w.get("polecenie"))
    return {
        "dzialy": {k: {"opis": opisy.get(k, ""), "liczba": v["liczba"], "przyklady": v["przyklady"]}
                   for k, v in sorted(dzialy.items())},
        "wskazowka": "szukaj(zapytanie) -> opis(polecenie) -> skill(polecenie). Programy sa w PATH, uruchamiaj po nazwie. "
                     "Materialy (kroje, ikony, logo, zdjecia, ilustracje, 3D): zasoby_wykaz / zasoby_szukaj.",
    }


def dzialy():
    licz = {}
    for w in wczytaj_rejestr():
        licz[dzial_wpisu(w)] = licz.get(dzial_wpisu(w), 0) + 1
    return {k: {"opis": v, "liczba": licz.get(k, 0)} for k, v in opisy_dzialow().items()}


def lista(dzial, od=0, limit=100):
    wpisy = sorted((w for w in wczytaj_rejestr() if dzial_wpisu(w) == dzial), key=lambda w: w.get("polecenie", ""))
    od, limit = max(0, int(od)), max(1, min(int(limit), 300))
    return {"dzial": dzial, "liczba": len(wpisy), "od": od,
            "wpisy": [{"polecenie": w.get("polecenie"), "do_czego": w.get("do_czego")} for w in wpisy[od:od + limit]],
            "dalej": od + limit if od + limit < len(wpisy) else None}


def opis(polecenie):
    cel = bez_ogonkow(polecenie)
    wpisy = [w for w in wczytaj_rejestr() if bez_ogonkow(w.get("polecenie", "")) == cel]
    if not wpisy:
        podobne = szukaj(polecenie, limit=5)["wyniki"]
        return {"blad": f"brak wpisu '{polecenie}'", "podobne": [p["polecenie"] for p in podobne]}
    wynik = []
    for w in wpisy:
        pelny = {k: v for k, v in w.items() if not k.startswith("_")}
        pelny["dzial"] = dzial_wpisu(w)
        pelny["dostepny"] = os.path.exists(w.get("sciezka", ""))
        s = sciezka_skilla(w.get("polecenie"), w)
        if s:
            with open(s, encoding="utf-8") as f:
                pelny["skill_znaki"] = len(f.read())
            pelny["skill_sciezka"] = s
        wynik.append(pelny)
    return wynik[0] if len(wynik) == 1 else wynik


def skill(polecenie, sekcja=None):
    cel = bez_ogonkow(polecenie)
    wpis = next((w for w in wczytaj_rejestr() if bez_ogonkow(w.get("polecenie", "")) == cel), None)
    s = sciezka_skilla(polecenie, wpis)
    if not s:
        return {"blad": f"brak skilla dla '{polecenie}'"}
    with open(s, encoding="utf-8") as f:
        tresc = f.read()
    if sekcja:
        cel = bez_ogonkow(sekcja)
        czesci = re.split(r"(?m)^(?=#{1,3} )", tresc)
        pasujace = [c for c in czesci if c.startswith("#") and cel in bez_ogonkow(c.splitlines()[0])]
        if pasujace:
            return {"sciezka": s, "tresc": "\n".join(pasujace)}
        return {"sciezka": s, "blad": f"brak sekcji '{sekcja}'",
                "spis": [c.splitlines()[0] for c in czesci if c.startswith("#")]}
    return {"sciezka": s, "tresc": tresc}


# ---------------------------------------------------------------- zasoby
def manifesty():
    """manifest.json kolekcji do trzeciego poziomu (bez rekurencji po 3 mln plikow zasobow)."""
    for wzor in ("*/manifest.json", "*/*/manifest.json", "*/*/*/manifest.json"):
        for plik in sorted(glob.glob(os.path.join(ZASOBY, wzor))):
            rel = os.path.relpath(plik, ZASOBY)
            if "node_modules" in rel or "/program/" in rel:
                continue
            try:
                with open(plik, encoding="utf-8") as f:
                    dane = json.load(f)
            except (OSError, ValueError):
                continue
            if isinstance(dane, dict):
                yield os.path.dirname(rel), dane


def _pozycje(dane):
    p = dane.get("pozycje")
    if isinstance(p, dict):
        return [dict(v, id=k) if isinstance(v, dict) else {"id": k, "opis": str(v)} for k, v in p.items()]
    return [x for x in p if isinstance(x, dict)] if isinstance(p, list) else []


def _skroc(t, n=160):
    t = " ".join(str(t or "").split())
    return t if len(t) <= n else t[: n - 1] + "…"


def rekordy_zasobow():
    for kat, d in manifesty():
        dzial = kat.split("/")[0]
        glowny = {"kolekcja": d.get("nazwa") or d.get("dzial") or kat, "dzial": dzial, "rodzaj": "kolekcja",
                  "opis": d.get("opis"), "licencja": d.get("licencja") or d.get("dopuszczone_licencje"),
                  "sciezka": os.path.join(ZASOBY, kat),
                  "liczba": d.get("liczba_plikow") or d.get("liczba_pozycji") or len(_pozycje(d)) or None}
        yield glowny
        for p in _pozycje(d):
            sc = p.get("sciezka") or p.get("katalog") or ""
            if sc and not sc.startswith("/"):
                sc = os.path.join(ZASOBY, kat, sc)
            yield {"kolekcja": p.get("nazwa") or p.get("rodzina") or p.get("id"), "dzial": dzial,
                   "rodzaj": p.get("rodzaj") or p.get("kategoria") or "pozycja",
                   "opis": p.get("opis") or p.get("zastosowanie") or p.get("kategoria"),
                   "licencja": p.get("licencja"), "sciezka": sc or os.path.join(ZASOBY, kat),
                   "liczba": p.get("liczba_ikon") or p.get("liczba_plikow"), "w": glowny["kolekcja"]}


def zasoby_wykaz():
    dzialy = {}
    for kat, d in manifesty():
        dz = dzialy.setdefault(kat.split("/")[0], {"kolekcje": [], "pozycji": 0})
        dz["kolekcje"].append({"manifest": kat, "nazwa": d.get("nazwa") or d.get("dzial") or kat,
                               "opis": _skroc(d.get("opis"), 220), "pozycji": len(_pozycje(d)) or None,
                               "plikow": d.get("liczba_plikow")})
        dz["pozycji"] += len(_pozycje(d))
    return {"katalog": ZASOBY, "dzialy": dzialy,
            "wskazowka": "zasoby_szukaj(zapytanie) - kolekcje; kroje / logo / zdjecia / ikony - wyszukiwarki szczegolowe. "
                         "Licencja pozycji jest w manifescie (informacyjnie; projekt niekomercyjny); logotypy marek to znaki towarowe."}


def zasoby_szukaj(zapytanie="", dzial=None, limit=25):
    slowa = tokeny(zapytanie)
    wyniki = []
    for r in rekordy_zasobow():
        if dzial and r["dzial"] != dzial:
            continue
        tekst = bez_ogonkow(" ".join(str(r.get(k) or "") for k in ("kolekcja", "rodzaj", "opis", "licencja", "sciezka", "w", "dzial")))
        nazwa = bez_ogonkow(str(r.get("kolekcja") or ""))
        trafione, punkty = dopasowanie(slowa, tekst, nazwa) if slowa else (0, 0)
        if slowa and not trafione:
            continue
        punkty += (15 * trafione * trafione // len(slowa) if slowa else 0) + (3 if r["rodzaj"] == "kolekcja" else 0)
        wyniki.append((punkty, r))
    wyniki.sort(key=lambda x: -x[0])
    pokaz = []
    for _, r in wyniki[: max(1, min(int(limit), 100))]:
        pokaz.append({k: (_skroc(v) if k == "opis" else v) for k, v in r.items() if v not in (None, "", [])})
    return {"liczba": len(wyniki), "wyniki": pokaz}


def uruchom(polecenie, argumenty, limit_s=90):
    env = dict(os.environ)
    env["PATH"] = BIN + ":" + env.get("PATH", "/usr/bin:/bin")
    konto = os.environ.get("USER") or os.environ.get("LOGNAME") or "admin"
    env.setdefault("TMPDIR", f"/danaco-nexus/danaco-cache/konta/{konto}/tmp")
    try:
        r = subprocess.run([os.path.join(BIN, polecenie), *argumenty], capture_output=True, text=True,
                           timeout=limit_s, env=env, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return {"blad": f"{polecenie}: przekroczono {limit_s} s"}
    wynik = (r.stdout or "") + (("\n" + r.stderr) if r.returncode and r.stderr else "")
    return {"tresc": f"$ {polecenie} {' '.join(argumenty)}\n{wynik[-12000:]}"}


def kroje(nazwa="", kategoria=None, polskie=True, zmienny=False, licencja=None, limit=15):
    a = [nazwa] if nazwa else []
    if kategoria:
        a += ["--kategoria", kategoria]
    if polskie:
        a.append("--pl")
    if zmienny:
        a.append("--zmienny")
    if licencja:
        a += ["--licencja", licencja]
    return uruchom("kroje-szukaj", a + ["-n", str(int(limit))])


def logo(marka, online=False, limit=5):
    a = [*str(marka).split(), "--limit", str(int(limit))]
    if online:
        a.append("--online")
    return uruchom("logo-marki", a)


def zdjecia(slowa, orientacja=None, limit=10, online=False):
    a = [*str(slowa).split(), "-n", str(int(limit))]
    if orientacja:
        a += ["--orientacja", orientacja]
    if online:
        a.append("--online")
    return uruchom("zdjecia-szukaj", a)


def ikony(nazwa, zestaw=None, limit=40):
    """Szuka w indeksie nazw ikon (Iconify i inne: zestaw:nazwa). Zwraca odwolania do uzycia w kodzie."""
    slowa = [s for s in re.split(r"[\s_-]+", bez_ogonkow(nazwa)) if s]
    try:
        with open(INDEKS_IKON, encoding="utf-8") as f:
            refy = [l.split("\t", 1)[0].strip() for l in f]
    except OSError:
        return {"blad": f"brak indeksu {INDEKS_IKON}"}
    uwaga = None
    for tryb in ("wszystkie", "dowolne"):   # najpierw wszystkie slowa; gdy brak - dowolne (np. 'koszyk cart')
        wyniki, zestawy = [], {}
        for ref in refy:
            if ":" not in ref:
                continue
            z, n = ref.split(":", 1)
            if zestaw and z != zestaw:
                continue
            if (all if tryb == "wszystkie" else any)(s in n for s in slowa):
                zestawy[z] = zestawy.get(z, 0) + 1
                if len(wyniki) < int(limit):
                    wyniki.append(ref)
        if wyniki or len(slowa) < 2:
            break
        uwaga = "brak ikon ze wszystkimi slowami - pokazano pasujace do dowolnego (nazwy ikon sa po angielsku)"
    return {"trafien": sum(zestawy.values()), "zestawy": dict(sorted(zestawy.items(), key=lambda x: -x[1])[:25]),
            "ikony": wyniki, **({"uwaga": uwaga} if uwaga else {}),
            "uzycie": "SVG: /danaco-nexus/danaco-programs/zasoby/web/ikony/iconify/node_modules/@iconify/json/json/<zestaw>.json; "
                      "w kodzie np. <Icon icon=\"zestaw:nazwa\"/> (Iconify). Licencja: collections.json zestawu."}


NARZEDZIA = [
    {"name": "wykaz",
     "description": "Mapa katalogu programow serwera Danaco: dzialy, kategorie, liczby programow i przyklady. Zacznij od tego, gdy nie wiesz, czego szukac.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "szukaj",
     "description": "Szuka programow, narzedzi i bibliotek serwera Danaco po temacie lub nazwie (np. 'logo 3d', 'testy python', 'copywriting', 'pdf ocr'). Zwraca krotkie wpisy: polecenie, do czego, dzial. Uzyj przed instalacja czegokolwiek.",
     "inputSchema": {"type": "object", "properties": {
         "zapytanie": {"type": "string", "description": "slowa kluczowe, po polsku lub angielsku"},
         "dzial": {"type": "string", "enum": list(opisy_dzialow()), "description": "dzial rejestru (opisy: narzedzie dzialy)"},
         "limit": {"type": "integer", "default": 25}}}},
    {"name": "dzialy",
     "description": "Dzialy katalogu programow z jednym zdaniem opisu i liczba programow w kazdym.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "lista",
     "description": "Wszystkie programy jednego dzialu (polecenie + do czego), stronicowane; gdy trzeba przejrzec caly dzial.",
     "inputSchema": {"type": "object", "properties": {
         "dzial": {"type": "string", "enum": list(opisy_dzialow())}, "od": {"type": "integer", "default": 0},
         "limit": {"type": "integer", "default": 100}}, "required": ["dzial"]}},
    {"name": "opis",
     "description": "Pelny wpis programu z rejestru: sciezka, wywolanie, wejscie/wyjscie, kiedy uzywac i kiedy nie, zaleznosci, status i sciezka skilla.",
     "inputSchema": {"type": "object", "properties": {"polecenie": {"type": "string"}}, "required": ["polecenie"]}},
    {"name": "skill",
     "description": "Tresc skilla (przewodnik obslugi i nauki) programu; opcjonalnie tylko sekcja o podanym naglowku.",
     "inputSchema": {"type": "object", "properties": {"polecenie": {"type": "string"}, "sekcja": {"type": "string"}},
                     "required": ["polecenie"]}},
    {"name": "zasoby_wykaz",
     "description": "Mapa bibliotek zasobow serwera: kroje pisma, ikony, logotypy marek, zdjecia stockowe, ilustracje, gradienty, mockupy, tekstury, modele i materialy 3D, HDRI, dzwieki, animacje Lottie, szablony stron, biblioteki npm. Zacznij tu, gdy potrzebujesz materialu, nie programu.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "zasoby_szukaj",
     "description": "Szuka kolekcji i pozycji w bibliotekach zasobow po temacie (np. 'ilustracje ludzie', 'hdri studio', 'mockup telefon', 'lottie', 'tekstury drewno'). Zwraca nazwe, licencje, sciezke i liczbe plikow.",
     "inputSchema": {"type": "object", "properties": {
         "zapytanie": {"type": "string"}, "dzial": {"type": "string", "description": "np. web, grafika, 3d, kroje, media, motion"},
         "limit": {"type": "integer", "default": 25}}}},
    {"name": "kroje",
     "description": "Szuka krojow pisma (2448 rodzin, 1749 z kompletem polskich znakow; Google Fonts, Fontsource, GUST, Fontshare...). Domyslnie tylko z polskimi znakami.",
     "inputSchema": {"type": "object", "properties": {
         "nazwa": {"type": "string"}, "kategoria": {"type": "string", "description": "sans, serif, display, mono, handwriting"},
         "polskie": {"type": "boolean", "default": True}, "zmienny": {"type": "boolean", "default": False},
         "licencja": {"type": "string"}, "limit": {"type": "integer", "default": 15}}}},
    {"name": "logo",
     "description": "Logotypy marek do oznaczania partnerow i integracji (ok. 12,9 tys. marek lokalnie; online: Wikimedia Commons, logo.dev, Brandfetch). To znaki towarowe - nie jako wzor wlasnego logo.",
     "inputSchema": {"type": "object", "properties": {
         "marka": {"type": "string"}, "online": {"type": "boolean", "default": False}, "limit": {"type": "integer", "default": 5}},
         "required": ["marka"]}},
    {"name": "zdjecia",
     "description": "Zdjecia stockowe na strony: offline indeks 25 000 zdjec Unsplash Lite (slowa po polsku lub angielsku), online Openverse/Pixabay. Plik na strone pobiera zdjecia-szukaj --pobierz ID.",
     "inputSchema": {"type": "object", "properties": {
         "slowa": {"type": "string"}, "orientacja": {"type": "string", "enum": ["pozioma", "pionowa", "kwadratowa"]},
         "limit": {"type": "integer", "default": 10}, "online": {"type": "boolean", "default": False}},
         "required": ["slowa"]}},
    {"name": "ikony",
     "description": "Szuka ikon po nazwie w indeksie 412 tys. nazw (Iconify 238 zestawow i inne), np. 'koszyk' -> 'cart'. Nazwy ikon sa po angielsku. Zwraca odwolania zestaw:nazwa i liczbe trafien per zestaw.",
     "inputSchema": {"type": "object", "properties": {
         "nazwa": {"type": "string"}, "zestaw": {"type": "string", "description": "np. lucide, tabler, mdi, ph, simple-icons"},
         "limit": {"type": "integer", "default": 40}}, "required": ["nazwa"]}},
]
FUNKCJE = {"wykaz": wykaz, "dzialy": dzialy, "lista": lista, "szukaj": szukaj, "opis": opis, "skill": skill,
           "zasoby_wykaz": zasoby_wykaz,
           "zasoby_szukaj": zasoby_szukaj, "kroje": kroje, "logo": logo, "zdjecia": zdjecia, "ikony": ikony}


def obsluz(zadanie):
    metoda = zadanie.get("method")
    if metoda == "initialize":
        wersja = (zadanie.get("params") or {}).get("protocolVersion", WERSJA_PROTOKOLU)
        return {"protocolVersion": wersja, "capabilities": {"tools": {}},
                "serverInfo": {"name": "danaco-programy", "version": "2.0"},
                "instructions": "Katalog programow i zasobow serwera Danaco (/danaco-nexus/danaco-programs). Program: szukaj -> opis -> skill (przed instalacja czegokolwiek). Material do stron i grafiki (kroje, ikony, logo marek, zdjecia, ilustracje, 3D, HDRI, szablony): zasoby_wykaz, zasoby_szukaj, kroje, logo, zdjecia, ikony."}
    if metoda == "tools/list":
        return {"tools": NARZEDZIA}
    if metoda == "tools/call":
        p = zadanie.get("params") or {}
        fn = FUNKCJE.get(p.get("name"))
        if not fn:
            return {"content": [{"type": "text", "text": "nieznane narzedzie"}], "isError": True}
        try:
            wynik = fn(**(p.get("arguments") or {}))
        except Exception as e:  # zly argument nie moze zabic serwera
            return {"content": [{"type": "text", "text": f"blad: {e}"}], "isError": True}
        tekst = wynik["tresc"] if isinstance(wynik, dict) and "tresc" in wynik else json.dumps(wynik, ensure_ascii=False, indent=1)
        return {"content": [{"type": "text", "text": tekst}]}
    if metoda == "ping":
        return {}
    return None


def main():
    for linia in sys.stdin:
        linia = linia.strip()
        if not linia:
            continue
        try:
            zadanie = json.loads(linia)
        except ValueError:
            continue
        if "id" not in zadanie:
            continue  # powiadomienia (notifications/initialized) nie dostaja odpowiedzi
        wynik = obsluz(zadanie)
        odp = {"jsonrpc": "2.0", "id": zadanie["id"]}
        if wynik is None:
            odp["error"] = {"code": -32601, "message": "metoda nieobslugiwana"}
        else:
            odp["result"] = wynik
        sys.stdout.write(json.dumps(odp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
