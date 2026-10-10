#!/usr/bin/env python3
"""Buduje z rejestru katalog/rejestr/<dzial>.json (16 dzialow, opisy w katalog/dzialy.json):
- /danaco-nexus/danaco-programs/katalog/INDEKS.md - spis programow z opisami (dowiazanie: /danaco-nexus/danaco-programs/INDEKS.md;
  lezy w katalog/, bo katalog jest zapisywalny dla grupy programy-zapis),
- /danaco-nexus/danaco-programs/katalog/sciezki.sh - PATH ze wszystkimi katalogami polecen programow
  (wczytuja go ~/.profile i ~/.bashrc konta; programy uruchamia sie po nazwie),
- /danaco-nexus/danaco-programs/katalog/maszyny.json - maszyny stref srodowisk (zbuduj_maszyny: konfiguracja uslugi,
  WZORZEC-NARZEDZIA.md i frontmatter skilli maszyn); czyta go serwer MCP, hook obowiazku opisu i Nexus.

Przed budowa sprawdza kazdy plik rejestru wedlug katalog/schemat-rejestru.json (pola wymagane,
typy, dlugosci, wzorce, dozwolone wartosci, brak nieznanych pol) oraz katalog/aliasy.json
(nakladki bin/ bedace aliasem albo czescia pakietu pozycji glownej - pole alias_of)
oraz frontmatter kazdego skille/<id>/SKILL.md (poprawny YAML, name, jednowierszowy description),
opisy dziedzin w dzialy.json (450-500 znakow) i wpisy w standardzie 2 (pole standard: wlasna paczka skilla
o nazwie polecenia, uklad sekcji opis_szczegolowy, krotki_opis w jednym wierszu). Wpisy bez pola standard
(okres przejsciowy przebudowy katalogu) sa tylko liczone.
Bledy walidacji: wypisane, indeks i tak powstaje (produkcja czyta rejestr na zywo), kod wyjscia 1.

Wpis trafia do indeksu tylko wtedy, gdy jego sciezka istnieje na dysku.
Nic z tego nie trafia do CLAUDE.md.
Uruchomienie (pod blokada rejestru, zapis atomowy):
  flock /danaco-nexus/danaco-programs/katalog/.blokada-rejestru python3 /danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py [--sprawdz]
  --sprawdz  tylko walidacja i liczby, bez zapisu INDEKS.md i sciezki.sh; liczy tez trafienia reguly licencji
             (okres przejsciowy czyszczenia katalogu: bez wplywu na kod wyjscia, wiec przebudowa indeksu nie staje)
  --licencje jak --sprawdz, a kazde trafienie reguly licencji jest bledem (pelna lista, kod wyjscia 1)
Proba na kopii: DANACO_KATALOG=<kopia katalogu> DANACO_INDEKS=<plik> python3 zbuduj_indeks.py
(sciezki.sh trafia wtedy do <kopia katalogu>/sciezki.sh).
"""
import glob
import json
import os
import re
import sys
from collections import defaultdict
from datetime import date

PROGRAMY = "/danaco-nexus/danaco-programs"
KATALOG = os.environ.get("DANACO_KATALOG", os.path.join(PROGRAMY, "katalog"))
REJESTR = os.path.join(KATALOG, "rejestr")
INDEKS = os.environ.get("DANACO_INDEKS", os.path.join(PROGRAMY, "katalog", "INDEKS.md"))
SCIEZKI = os.path.join(KATALOG, "sciezki.sh")
DZIALY_OPISY = os.path.join(KATALOG, "dzialy.json")
SCHEMAT = os.path.join(KATALOG, "schemat-rejestru.json")
ALIASY = os.path.join(KATALOG, "aliasy.json")
SKILLE = os.path.join(KATALOG, "skille")
MASZYNY = os.path.join(KATALOG, "maszyny.json")
SRODOWISKA_KONF = os.environ.get("DANACO_SRODOWISKA_KONF", "/etc/danaco/srodowiska.json")
SRODOWISKA_NARZEDZIA = os.environ.get("DANACO_SRODOWISKA_NARZEDZIA", "/danaco-nexus/danaco-services/vm-broker/WZORZEC-NARZEDZIA.md")
SKILL_MASZYN = "maszyny-wirtualne"
POLECENIE_MASZYN = "danaco-srodowisko"
# Pola strefy z konfiguracji uslugi, ktore trafiaja do wykazu maszyny; reszta (sciezki, klucze, porty) zostaje w /etc.
POLA_LIMITOW = ("polecenie_maks_s", "przeslanie_maks_mb", "wyniki_maks_mb", "program_maks_mb", "rezerwa")
# Regula licencji katalogu (regula nr 1 wlasciciela): wzorce, wyjatki i zakres plikow w jednym module konfiguracji
# Claude Code (danaco-claude-code-config/hooks/reguly_licencji.py), ktory wskazuje to dowiazanie.
MODUL_LICENCJI = os.environ.get("DANACO_REGULY_LICENCJI", "/usr/local/bin/danaco-licencje-kontrola")

# Dzialy wedlug funkcji programu (kolejnosc sekcji w INDEKS.md); opisy w dzialy.json.
NAZWY_DZIALOW = {
    "3d": "3D", "grafika": "Grafika", "obraz": "Obraz (zdjecia)", "wideo": "Wideo", "dzwiek": "Dzwiek i mowa",
    "dokumenty": "Dokumenty i jezyk", "kod": "Kod", "testy": "Testy", "web": "Web", "dane": "Dane",
    "devops": "DevOps i system", "diagnostyka": "Diagnostyka serwerow", "bezpieczenstwo": "Bezpieczenstwo",
    "ai": "AI (modele)", "mobilne": "Mobilne", "danaco": "Danaco i API urzedowe",
}
DLUGOSC_OPISU_DZIALU = (450, 500)
STANDARD = 2
# Uklad opis_szczegolowy w standardzie 2: sekcje wymagane w tej kolejnosci, kazda od poczatku wiersza.
SEKCJE_OPISU = ("Do czego:", "Kiedy używać:", "Kiedy nie używać:", "Wywołanie (przykład):", "Test działania:",
                "Pułapki:", "Powiązane programy:", "Pełna instrukcja:")
SEKCJE_OPCJONALNE = ("Wejście i wyjście:", "Aliasy:")

ZASOBY = [
    ("modele", "modele AI: mowa/whisper, piper, kokoro, rembg, esrgan, clip, embedder, reranker, sdxl-turbo, twarze, lama"),
    ("kroje", "kroje pisma do projektow: Fontshare (Satoshi, Clash, General Sans...), Velvetyne, Collletttivo i inne (manifest.json); na strony: pyftsubset i fonttools (woff2)"),
    ("web", "ikony (Iconify 238 zestawow + ikony 3D, emoji, logo), kroje web, lottie, kit, kolekcja: 1250 szablonow i 54 biblioteki blokow"),
    ("web-biblioteki", "ponad 1000 bibliotek npm do stron i aplikacji w magazynie pnpm (manifest.json, README.md)"),
    ("zasoby-3d", "Kenney, glTF Sample Assets, Poly Haven i ambientCG: modele, tekstury i materialy PBR (manifest.json)"),
    ("grafika", "ilustracje i awatary, gradienty, mockupy, tekstury, wzory (manifest.json); wszystko naraz: danaco-zasoby szukaj"),
    ("media-zasoby", "dzwieki, muzyka, przejscia, zasoby Blendera (manifest.json)"),
    ("motion-zasoby", "krzywe i efekty, lottie, shadery, tla WebGL (manifest.json)"),
    ("semgrep-reguly", "reguly Semgrep dla wszystkich jezykow"),
    ("wzorce", "wzorcowe konfiguracje: lefthook.yml, .dependency-cruiser.cjs"),
    ("wtyczki", "zrodla wtyczek Claude Code Danaco (marketplace danaco)"),
    ("srodowiska", "srodowiska Pythona per dziedzina: bin/python-<nazwa> je uruchamia"),
]


# --- walidacja wedlug schematu (podzbior JSON Schema uzywany w schemat-rejestru.json) -----------------

def _rozwin(schemat, korzen):
    while "$ref" in schemat:
        ref = schemat["$ref"]
        if not ref.startswith("#/"):
            return schemat
        wezel = korzen
        for czesc in ref[2:].split("/"):
            wezel = wezel[czesc]
        schemat = wezel
    return schemat


def waliduj(wartosc, schemat, korzen, sciezka="$"):
    """Zwraca liste bledow (napisy). Obsluguje: type, enum, const, required, properties,
    additionalProperties (false), items, minItems, maxItems, minLength, maxLength, pattern, $ref,
    if/then (z required/const w warunku)."""
    s = _rozwin(schemat, korzen)
    bledy = []
    typ = s.get("type")
    typy = {"object": dict, "array": list, "string": str, "boolean": bool, "integer": int, "number": (int, float)}
    if typ and not isinstance(wartosc, typy[typ]) or (typ in ("integer", "number") and isinstance(wartosc, bool)):
        return [f"{sciezka}: oczekiwano typu {typ}"]
    if "enum" in s and wartosc not in s["enum"]:
        bledy.append(f"{sciezka}: wartosc {wartosc!r} spoza {s['enum']}")
    if "const" in s and wartosc != s["const"]:
        bledy.append(f"{sciezka}: oczekiwano {s['const']!r}")
    if isinstance(wartosc, str):
        if len(wartosc) < s.get("minLength", 0):
            bledy.append(f"{sciezka}: za krotkie ({len(wartosc)} < {s['minLength']} znakow)")
        if "maxLength" in s and len(wartosc) > s["maxLength"]:
            bledy.append(f"{sciezka}: za dlugie ({len(wartosc)} > {s['maxLength']} znakow)")
        if "pattern" in s and not re.search(s["pattern"], wartosc):
            bledy.append(f"{sciezka}: niezgodne ze wzorcem {s['pattern']}")
    if isinstance(wartosc, list):
        if len(wartosc) < s.get("minItems", 0):
            bledy.append(f"{sciezka}: za malo elementow ({len(wartosc)} < {s['minItems']})")
        if "maxItems" in s and len(wartosc) > s["maxItems"]:
            bledy.append(f"{sciezka}: za duzo elementow ({len(wartosc)} > {s['maxItems']})")
        if "items" in s:
            for i, el in enumerate(wartosc):
                bledy += waliduj(el, s["items"], korzen, f"{sciezka}[{i}]")
    if isinstance(wartosc, dict):
        for pole in s.get("required", []):
            if pole not in wartosc:
                bledy.append(f"{sciezka}: brak wymaganego pola {pole}")
        wlasciwosci = s.get("properties", {})
        for pole, el in wartosc.items():
            if pole in wlasciwosci:
                bledy += waliduj(el, wlasciwosci[pole], korzen, f"{sciezka}.{pole}")
            elif s.get("additionalProperties") is False:
                bledy.append(f"{sciezka}: nieznane pole {pole}")
        if "if" in s and "then" in s and not waliduj(wartosc, s["if"], korzen, sciezka):
            bledy += waliduj(wartosc, s["then"], korzen, sciezka)
    return bledy


def wczytaj_schemat():
    try:
        with open(SCHEMAT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        print(f"UWAGA: nie wczytano schematu {SCHEMAT}: {e}")
        return None


def wczytaj():
    wpisy, pominiete, bledy = [], [], []
    schemat = wczytaj_schemat()
    polecenia = {}
    for plik in sorted(glob.glob(os.path.join(REJESTR, "*.json"))):
        nazwa = os.path.basename(plik)
        with open(plik, encoding="utf-8") as f:
            dane = json.load(f)
        if schemat:
            bledy += [f"{nazwa}: {b}" for b in waliduj(dane, schemat, schemat)]
        if dane.get("dzial") and dane["dzial"] != nazwa[:-5]:
            bledy.append(f"{nazwa}: dzial pliku {dane['dzial']!r} rozny od nazwy pliku")
        for w in dane["narzedzia"]:
            # dzial wpisu; starsze wpisy mialy tylko "kategoria", a plik - klucz "dzial"
            w.setdefault("dzial", w.get("kategoria") or dane.get("dzial") or nazwa[:-5])
            if w["dzial"] != nazwa[:-5]:
                bledy.append(f"{nazwa}: {w['polecenie']}: dzial {w['dzial']!r} w pliku innego dzialu")
            if w["polecenie"] in polecenia:
                bledy.append(f"{nazwa}: {w['polecenie']}: powtorzony wpis (tez w {polecenia[w['polecenie']]})")
            polecenia[w["polecenie"]] = nazwa
            if w.get("skill") and not os.path.isfile(os.path.join(SKILLE, w["skill"], "SKILL.md")):
                bledy.append(f"{nazwa}: {w['polecenie']}: skill {w['skill']!r} nie ma skille/{w['skill']}/SKILL.md")
            if w.get("standard") == STANDARD:
                bledy += [f"{nazwa}: {w['polecenie']}: {b}" for b in sprawdz_standard(w)]
            for zs in (w.get("zapis_w_instalacji") or {}).get("sciezki", []):
                if not os.path.exists(zs):
                    bledy.append(f"{nazwa}: {w['polecenie']}: zapis_w_instalacji: brak sciezki {zs}")
            (wpisy if os.path.exists(w["sciezka"]) else pominiete).append(w)
    return wpisy, pominiete, bledy


def nazwa_skilla(polecenie):
    """Katalog paczki skilla programu: nazwa polecenia w zapisie kebab-case wymaganym przez skill-creator
    (pg_dump -> pg-dump, MP4Box -> mp4box, hfuzz-g++ -> hfuzz-gplusplus)."""
    s = re.sub(r"[^a-z0-9]+", "-", polecenie.lower().replace("+", "plus")).strip("-")
    return re.sub(r"-+", "-", s)


def sprawdz_standard(w):
    """Wymagania standardu 2 poza dlugosciami (te sprawdza schemat): wlasna paczka skilla o nazwie polecenia,
    krotki_opis w jednym wierszu, opis_szczegolowy w stalym ukladzie sekcji."""
    bledy = []
    oczekiwany = nazwa_skilla(w["polecenie"])
    if w.get("skill") != oczekiwany:
        bledy.append(f"standard 2: skill {w.get('skill')!r}, wymagana wlasna paczka {oczekiwany!r}")
    if "\n" in w.get("krotki_opis", ""):
        bledy.append("standard 2: krotki_opis musi byc jednym wierszem")
    naglowki = [n for wiersz in w.get("opis_szczegolowy", "").splitlines()
                for n in SEKCJE_OPISU + SEKCJE_OPCJONALNE if wiersz.startswith(n)]
    wymagane = [n for n in naglowki if n in SEKCJE_OPISU]
    if wymagane != list(SEKCJE_OPISU):
        brak = [n for n in SEKCJE_OPISU if n not in wymagane]
        bledy.append("standard 2: opis_szczegolowy bez ukladu sekcji "
                     + (f"(brak: {', '.join(brak)})" if brak else "(zla kolejnosc albo powtorzenie)"))
    return bledy


def sprawdz_dzialy(schemat):
    """dzialy.json: opis kazdego dzialu ze schematu, 450-500 znakow w jednym wierszu, bez dzialow spoza schematu."""
    bledy = []
    dozwolone = ((schemat or {}).get("$defs") or {}).get("dzial", {}).get("enum", list(NAZWY_DZIALOW))
    opisy = opisy_dzialow()
    od, do = DLUGOSC_OPISU_DZIALU
    for dz in dozwolone:
        opis = opisy.get(dz)
        if not isinstance(opis, str):
            bledy.append(f"dzialy.json: brak opisu dzialu {dz}")
        elif not od <= len(opis) <= do or "\n" in opis:
            bledy.append(f"dzialy.json: {dz}: opis ma {len(opis)} znakow, wymagane {od}-{do} w jednym wierszu")
    for dz in set(opisy) - set(dozwolone):
        bledy.append(f"dzialy.json: dzial {dz} spoza schematu")
    for dz in dozwolone:
        if dz not in NAZWY_DZIALOW:
            bledy.append(f"zbuduj_indeks.py: dzial {dz} bez etykiety w NAZWY_DZIALOW")
    return bledy


PROBY_ZAPISU = os.path.join(KATALOG, "proby-zapisu.tsv")


def zbuduj_proby_zapisu(wpisy):
    """katalog/proby-zapisu.tsv z pola proba_zapisu (lista dla kontroli zapisu C12: zapis-kontrola.sh)."""
    linie = ["# Generowane przez zbuduj_indeks.py z pola proba_zapisu rejestru - nie edytowac recznie.",
             "# nazwa<TAB>dzial<TAB>polecenie (bash, pusty katalog roboczy; konto bez zapisu do instalacji)"]
    for w in sorted(wpisy, key=lambda x: x["polecenie"].lower()):
        if w.get("proba_zapisu"):
            linie.append(f"{w['polecenie']}\t{w['dzial']}\t{w['proba_zapisu']}")
    return "\n".join(linie) + "\n"


def wczytaj_aliasy(wpisy):
    """katalog/aliasy.json: {"aliasy": {nazwa: {"alias_of": polecenie, "sciezka": ..., "rodzaj": ...}}}."""
    if not os.path.exists(ALIASY):
        return {}, []
    try:
        with open(ALIASY, encoding="utf-8") as f:
            dane = json.load(f)
    except (OSError, ValueError) as e:
        return {}, [f"aliasy.json: {e}"]
    schemat = wczytaj_schemat() or {}
    wzor = (schemat.get("$defs") or {}).get("alias")
    nazwy = {w["polecenie"] for w in wpisy}
    bledy, wynik = [], defaultdict(list)
    for nazwa, a in (dane.get("aliasy") or {}).items():
        if wzor:
            bledy += [f"aliasy.json: {nazwa}: {b}" for b in waliduj(a, wzor, schemat)]
        if nazwa in nazwy:
            bledy.append(f"aliasy.json: {nazwa}: ma tez wlasny wpis w rejestrze")
        if a.get("alias_of") not in nazwy:
            bledy.append(f"aliasy.json: {nazwa}: alias_of {a.get('alias_of')!r} nie jest pozycja rejestru")
        if not os.path.exists(a.get("sciezka", "")):
            bledy.append(f"aliasy.json: {nazwa}: brak sciezki {a.get('sciezka')}")
        wynik[a.get("alias_of")].append(nazwa)
    return wynik, bledy


def sprawdz_skille():
    """Frontmatter kazdego skille/<id>/SKILL.md: poprawny YAML (PyYAML, gdy dostepny), pola name i description,
    description jako JEDNOWIERSZOWY napis — serwer MCP danaco-programy czyta frontmatter wierszami
    (opis = reszta wiersza `description:`), wiec blok `>-` albo opis na kilku wierszach widzi jako „>-”."""
    bledy = []
    try:
        import yaml
    except ImportError:
        yaml = None
        print("UWAGA: brak PyYAML — frontmatter skilli sprawdzany tylko wierszami")
    if not os.path.isdir(SKILLE):
        return bledy
    for d in sorted(os.listdir(SKILLE)):
        sciezka = os.path.join(SKILLE, d, "SKILL.md")
        if not os.path.isfile(sciezka):
            continue
        with open(sciezka, encoding="utf-8", errors="replace") as f:
            tekst = f.read()
        m = re.match(r"^---\n(.*?)\n---\n", tekst, re.S)
        if not m:
            bledy.append(f"skille/{d}/SKILL.md: brak frontmattera (---)")
            continue
        fm = m.group(1)
        if yaml is not None:
            try:
                dane = yaml.safe_load(fm)
            except yaml.YAMLError as e:
                bledy.append(f"skille/{d}/SKILL.md: frontmatter nie jest poprawnym YAML: {str(e).splitlines()[0]}")
                continue
            if not isinstance(dane, dict) or not dane.get("name") or not isinstance(dane.get("description"), str):
                bledy.append(f"skille/{d}/SKILL.md: brak pola name albo description (napis)")
                continue
        wiersz = next((l for l in fm.splitlines() if l.startswith("description:")), "")
        wartosc = wiersz[len("description:"):].strip()
        if not wartosc or wartosc[:1] in (">", "|"):
            bledy.append(f"skille/{d}/SKILL.md: description musi byc jednowierszowym napisem "
                         "(np. description: \"…\") — czytnik MCP nie rozumie blokow >- i |")
    return bledy


def frontmatter_skilla(sciezka):
    """Pola frontmattera SKILL.md jako slownik napisow (PyYAML, gdy dostepny; inaczej wierszami)."""
    with open(sciezka, encoding="utf-8", errors="replace") as f:
        m = re.match(r"^---\n(.*?)\n---\n", f.read(), re.S)
    if not m:
        return {}
    try:
        import yaml
        dane = yaml.safe_load(m.group(1))
        if not isinstance(dane, dict):
            return {}
        # skille w standardzie skill-creator trzymaja pola wlasne (strefa, system, danaco-id…) w metadata
        metadata = dane.get("metadata") if isinstance(dane.get("metadata"), dict) else {}
        wynik = {str(k): str(v) for k, v in metadata.items()}
        wynik.update({str(k): str(v) for k, v in dane.items() if k != "metadata"})
        return wynik
    except ImportError:
        wynik = {}
        for wiersz in m.group(1).splitlines():
            k = re.match(r"^([A-Za-z_-]+):\s*(.*)$", wiersz)
            if k:
                wynik[k.group(1)] = k.group(2).strip().strip('"')
        return wynik
    except Exception:  # noqa: BLE001 - zly YAML zglasza sprawdz_skille
        return {}


def sekcje_narzedzi(tekst):
    """Sekcje `## <System> …` z WZORZEC-NARZEDZIA.md: pierwsze slowo naglowka malymi literami -> tresc sekcji."""
    sekcje = {}
    for blok in re.split(r"(?m)^## ", tekst)[1:]:
        naglowek, _, tresc = blok.partition("\n")
        klucz = naglowek.split()[0].lower() if naglowek.split() else ""
        sekcje[klucz] = (naglowek.strip(), tresc.strip().removesuffix("---").strip())
    return sekcje


def wiersz_tabeli(tresc, klucz):
    """Druga kolumna wiersza tabeli markdown, ktorego pierwsza kolumna to `klucz` (np. mechanizm uprawnien strefy)."""
    for wiersz in tresc.splitlines():
        kolumny = [k.strip() for k in wiersz.strip().strip("|").split("|")]
        if len(kolumny) > 1 and kolumny[0].strip("`") == klucz:
            return kolumny[1]
    return ""


def zbuduj_maszyny(wpisy):
    """katalog/maszyny.json: maszyny stref srodowisk dla serwera MCP danaco-programy, hooka obowiazku opisu
    i Nexusa. Zrodla (bez recznego powielania): strefy, gniazda, role i limity - konfiguracja uslugi
    (SRODOWISKA_KONF); programy we wzorcu i braki - sekcje WZORZEC-NARZEDZIA.md, uprawnienia w maszynie - jej
    wiersz sekcji `## Uprawnienia …` tego pliku; opis, system i nakladka -
    frontmatter skilla maszyny (pola strefa, system, opis_maszyny, nakladka). Zwraca (dane albo None, bledy)."""
    bledy = []
    try:
        with open(SRODOWISKA_KONF, encoding="utf-8") as f:
            konf = json.load(f)
    except (OSError, ValueError) as e:
        return None, [f"maszyny: nie wczytano {SRODOWISKA_KONF}: {e}"]
    try:
        with open(SRODOWISKA_NARZEDZIA, encoding="utf-8") as f:
            narzedzia = sekcje_narzedzi(f.read())
    except OSError as e:
        narzedzia = {}
        bledy.append(f"maszyny: nie wczytano {SRODOWISKA_NARZEDZIA}: {e}")
    skille_stref = {}
    for d in sorted(os.listdir(SKILLE)) if os.path.isdir(SKILLE) else []:
        sciezka = os.path.join(SKILLE, d, "SKILL.md")
        if os.path.isfile(sciezka):
            fm = frontmatter_skilla(sciezka)
            if fm.get("strefa"):
                if fm["strefa"] in skille_stref:
                    bledy.append(f"maszyny: strefa {fm['strefa']} ma dwa skille: {skille_stref[fm['strefa']][0]} i {d}")
                skille_stref[fm["strefa"]] = (d, fm)
    if not os.path.isfile(os.path.join(SKILLE, SKILL_MASZYN, "SKILL.md")):
        bledy.append(f"maszyny: brak skilla ogolnego skille/{SKILL_MASZYN}/SKILL.md")
    polecenia = {w["polecenie"] for w in wpisy}
    role = {n: r for n, r in (konf.get("role") or {}).items() if not n.startswith("_") and isinstance(r, dict)}
    kolejnosc = sorted(role, key=lambda n: role[n].get("priorytet", 99))
    maszyny = {}
    for strefa, u in (konf.get("strefy") or {}).items():
        skill, fm = skille_stref.pop(strefa, (None, {}))
        if not skill:
            bledy.append(f"maszyny: strefa {strefa} nie ma skilla (frontmatter `strefa: {strefa}` w skille/<skill>/SKILL.md)")
        for pole in ("system", "opis_maszyny"):
            if skill and not fm.get(pole):
                bledy.append(f"maszyny: skille/{skill}/SKILL.md: brak pola {pole}")
        if fm.get("nakladka") and fm["nakladka"] not in polecenia:
            bledy.append(f"maszyny: skille/{skill}/SKILL.md: nakladka {fm['nakladka']!r} nie jest pozycja rejestru")
        naglowek, tresc = narzedzia.get(strefa, ("", ""))
        if not tresc:
            bledy.append(f"maszyny: WZORZEC-NARZEDZIA.md nie ma sekcji `## {strefa.capitalize()} …`")
        limity_rol = {}
        for n in kolejnosc:
            r = role[n]
            limity_rol[n] = {
                "priorytet": r.get("priorytet"),
                "gniazda_maks": min(r.get("gniazda_maks", u.get("gniazda", 1)), u.get("gniazda", 1)),
                "sesja_maks_s": min(x for x in (r.get("sesja_maks_s"), u.get("sesja_maks_s")) if x),
                "bezczynnosc_s": min(x for x in (r.get("bezczynnosc_s"), u.get("bezczynnosc_s")) if x),
            }
        uprawnienia = wiersz_tabeli(narzedzia.get("uprawnienia", ("", ""))[1], strefa)
        if not uprawnienia:
            bledy.append(f"maszyny: WZORZEC-NARZEDZIA.md nie ma wiersza strefy {strefa} w sekcji `## Uprawnienia …`")
        ram = u.get("ram") or (f"{u['ram_mb'] // 1024}G" if u.get("ram_mb") else None)
        maszyny[strefa] = {
            "system": fm.get("system", ""),
            "opis": fm.get("opis_maszyny", ""),
            "skill": skill,
            "nakladka": fm.get("nakladka") or None,
            "gniazda": u.get("gniazda", 1),
            "zasoby": {"cpu": u.get("cpu") or "wszystkie wątki serwera (niska waga)", "ram": ram},
            "limity": {p: u[p] for p in POLA_LIMITOW if p in u},
            "limity_rol": limity_rol,
            "uprawnienia": uprawnienia,
            "wzorzec": {"naglowek": naglowek, "narzedzia": tresc},
        }
    for strefa, (skill, _) in skille_stref.items():
        bledy.append(f"maszyny: skille/{skill}/SKILL.md wskazuje strefe {strefa!r}, ktorej nie ma w {SRODOWISKA_KONF}")
    dane = {
        "_opis": "Generowane przez zbuduj_indeks.py - nie edytowac recznie. Zrodla: " + ", ".join(
            (SRODOWISKA_KONF, SRODOWISKA_NARZEDZIA, "skille/<skill>/SKILL.md (strefa, system, opis_maszyny, nakladka)")),
        "polecenie": POLECENIE_MASZYN,
        "skill_ogolny": SKILL_MASZYN,
        "kolejka": kolejnosc,
        "maszyny": maszyny,
    }
    return dane, bledy


def opisy_dzialow():
    try:
        with open(DZIALY_OPISY, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def zbuduj(wpisy, aliasy=None):
    aliasy = aliasy or {}
    grupy = defaultdict(list)
    for w in wpisy:
        grupy[w["dzial"]].append(w)
    opisy = opisy_dzialow()
    linie = [
        "# Programy serwera danaco",
        "",
        f"Stan: {date.today().isoformat()}. Programow w katalogu: {len(wpisy)}"
        + (f" (+ {sum(len(v) for v in aliasy.values())} aliasow i polecen pakietow w katalog/aliasy.json)." if aliasy else "."),
        "Wszystkie programy leza w `/danaco-nexus/danaco-programs` i uruchamia sie je po nazwie: katalogi polecen sa w PATH",
        "(`/danaco-nexus/danaco-programs/katalog/sciezki.sh`, wczytywany przez `~/.profile` i `~/.bashrc`). Nie instaluj wlasnych",
        "odpowiednikow. Nowy program: katalog `/danaco-nexus/danaco-programs/<nazwa>`, polecenie w `/danaco-nexus/danaco-programs/bin`,",
        "wpis w `/danaco-nexus/danaco-programs/katalog/rejestr/<dzial>.json` (dzialy: `katalog/dzialy.json`, pola i wymagania:",
        "`katalog/schemat-rejestru.json`), potem `flock /danaco-nexus/danaco-programs/katalog/.blokada-rejestru python3",
        "/danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py`.",
        "",
    ]
    for dz in sorted(grupy, key=lambda k: list(NAZWY_DZIALOW).index(k) if k in NAZWY_DZIALOW else 99):
        linie.append(f"## {NAZWY_DZIALOW.get(dz, dz)} (`{dz}`, {len(grupy[dz])})")
        if opisy.get(dz):
            linie.append(opisy[dz])
            linie.append("")
        for w in sorted(grupy[dz], key=lambda x: x["polecenie"].lower()):
            wiersz = f"- `{w['polecenie']}` {w['sciezka']} - {w['do_czego']}"
            if w.get("status") == "nie-dziala":
                wiersz += " **[nie dziala]**"
            al = sorted(aliasy.get(w["polecenie"], []), key=str.lower)
            if al:
                pokaz = ", ".join(f"`{a}`" for a in al[:8]) + (f" i {len(al) - 8} innych" if len(al) > 8 else "")
                wiersz += f" Tez: {pokaz}."
            linie.append(wiersz)
        linie.append("")
    linie.append("## Zasoby (nie programy)")
    for katalog, opis in ZASOBY:
        if os.path.exists(os.path.join(PROGRAMY, katalog)):
            linie.append(f"- {PROGRAMY}/{katalog} - {opis}")
    return "\n".join(linie) + "\n"


def katalogi_polecen(wpisy):
    """Katalogi polecen do PATH: katalogi /danaco z PATH w /etc/environment w tej samej kolejnosci co przy
    logowaniu przez PAM (/danaco-nexus/danaco-services/claude-code/bin i /danaco-nexus/danaco-programs/bin), /danaco-nexus/danaco-programs/bin
    zawsze obecny, potem katalogi programow z rejestru, ktorych polecenia nie ma w zadnym z nich (gdy kazdy
    program ma polecenie w bin/, nie ma takich). Srodowiska Pythona (srodowiska/*/bin, */srodowisko/bin)
    tylko te z /etc/environment - kazde ma wlasne python i pip."""
    kolejnosc = []
    try:
        with open("/etc/environment", encoding="utf-8") as f:
            for wiersz in f:
                if wiersz.startswith("PATH="):
                    kolejnosc += [k for k in wiersz.split("=", 1)[1].strip().strip('"').split(":") if k]
    except OSError:
        pass
    kolejnosc = [k for k in kolejnosc if k.startswith("/danaco/")]
    if os.path.join(PROGRAMY, "bin") not in kolejnosc:
        kolejnosc.insert(0, os.path.join(PROGRAMY, "bin"))
    for w in wpisy:
        cel, nazwa = w["sciezka"], w["polecenie"]
        if " " in nazwa or "(" in nazwa or not (os.path.isfile(cel) and os.access(cel, os.X_OK)):
            continue
        katalog = os.path.dirname(cel)
        if not katalog.startswith("/danaco/") or "/srodowiska/" in katalog or katalog.endswith("/srodowisko/bin"):
            continue
        if not any(os.path.exists(os.path.join(k, nazwa)) for k in kolejnosc):
            kolejnosc.append(katalog)
    wynik = []
    for k in kolejnosc:
        if k not in wynik and os.path.isdir(k):
            wynik.append(k)
    return wynik


def zbuduj_sciezki(katalogi):
    return "\n".join([
        "# Wygenerowano z rejestru programow (/danaco-nexus/danaco-programs/katalog/zbuduj_indeks.py) - nie edytowac recznie.",
        "# Katalogi polecen programow serwera Danaco, na poczatku PATH; spis z opisami: /danaco-nexus/danaco-programs/INDEKS.md.",
        "# Wczytuja go ~/.profile i ~/.bashrc (dziala w sh i bash, mozna wczytac wielokrotnie).",
        'DANACO_PROGRAMY_PATH="' + ":".join(katalogi) + '"',
        'danaco_nowa="$DANACO_PROGRAMY_PATH"',
        'danaco_ifs=$IFS',
        'IFS=:',
        'for danaco_k in $PATH; do',
        '    case ":$danaco_nowa:" in',
        '        *":$danaco_k:"*) ;;',
        '        *) danaco_nowa="$danaco_nowa:$danaco_k" ;;',
        '    esac',
        'done',
        'IFS=$danaco_ifs',
        'PATH=$danaco_nowa',
        'export PATH',
        'unset danaco_nowa danaco_k danaco_ifs',
        "",
    ])


def zapisz(sciezka, tresc):
    """Zapis atomowy: plik tymczasowy w tym samym katalogu, kontrola, os.replace."""
    tymczasowy = os.path.join(os.path.dirname(sciezka), "." + os.path.basename(sciezka) + ".nowy")
    with open(tymczasowy, "w", encoding="utf-8") as f:
        f.write(tresc)
        f.flush()
        os.fsync(f.fileno())
    if os.path.getsize(tymczasowy) != len(tresc.encode("utf-8")):
        raise SystemExit(f"{tymczasowy}: zapis niepelny")
    os.chmod(tymczasowy, 0o664)
    os.replace(tymczasowy, sciezka)


def sprawdz_licencje():
    """Trafienia reguly licencji w calym zakresie katalogu (opisy gotowe do wypisania); None bez modulu reguly."""
    sciezka = os.path.realpath(MODUL_LICENCJI)
    if not os.path.isfile(sciezka):
        return None
    sys.path.insert(0, os.path.dirname(sciezka))
    import reguly_licencji
    reguly_licencji.PROGRAMY = os.path.dirname(os.path.abspath(KATALOG))
    return [f"{os.path.relpath(p, reguly_licencji.PROGRAMY)}: {t.opis()}"
            for p in reguly_licencji.pliki_zakresu() for t in reguly_licencji.trafienia_pliku(p)]


def raport_licencji(bledy):
    """--licencje: trafienia jako bledy; --sprawdz: liczba i pierwsze trafienia bez wplywu na kod wyjscia."""
    licencje = sprawdz_licencje()
    if licencje is None:
        print(f"regula licencji: brak modulu {MODUL_LICENCJI}, kontrola pominieta")
    elif "--licencje" in sys.argv:
        bledy += [f"licencja: {t}" for t in licencje]
    elif licencje:
        print(f"UWAGA: regula licencji: {len(licencje)} trafien (okres przejsciowy, bez wplywu na kod wyjscia; "
              "pelna lista: zbuduj_indeks.py --licencje albo danaco-licencje-kontrola)")
        for t in licencje[:20]:
            print(f"  {t}")
    else:
        print("regula licencji: bez trafien")


def main():
    tylko_sprawdz = "--sprawdz" in sys.argv or "--licencje" in sys.argv
    wpisy, pominiete, bledy = wczytaj()
    aliasy, bledy_aliasow = wczytaj_aliasy(wpisy)
    bledy += bledy_aliasow
    bledy += sprawdz_dzialy(wczytaj_schemat())
    bledy += sprawdz_skille()
    maszyny, bledy_maszyn = zbuduj_maszyny(wpisy)
    bledy += bledy_maszyn
    tresc = zbuduj(wpisy, aliasy)
    if tylko_sprawdz:
        raport_licencji(bledy)
    else:
        zapisz(INDEKS, tresc)
        print(f"{INDEKS}: zapisano")
        katalogi = katalogi_polecen(wpisy)
        zapisz(SCIEZKI, zbuduj_sciezki(katalogi))
        os.chmod(SCIEZKI, 0o644)
        print(f"{SCIEZKI}: zapisano ({len(katalogi)} katalogow)")
        proby = zbuduj_proby_zapisu(wpisy)
        zapisz(PROBY_ZAPISU, proby)
        print(f"{PROBY_ZAPISU}: zapisano ({len(proby.splitlines()) - 2} prob)")
        if maszyny is not None:
            zapisz(MASZYNY, json.dumps(maszyny, ensure_ascii=False, indent=1) + "\n")
            os.chmod(MASZYNY, 0o644)
            print(f"{MASZYNY}: zapisano ({len(maszyny['maszyny'])} maszyn)")
    print(f"wpisow: {len(wpisy)}, pominietych (brak sciezki): {len(pominiete)}, aliasow: "
          f"{sum(len(v) for v in aliasy.values())}, znakow: {len(tresc)}")
    for w in pominiete:
        print(f"  brak: {w['polecenie']} {w['sciezka']}")
    przepisane = sum(1 for w in wpisy + pominiete if w.get("standard") == STANDARD)
    print(f"standard {STANDARD}: {przepisane} z {len(wpisy) + len(pominiete)} wpisow; "
          f"pozostale w okresie przejsciowym (stare dlugosci opisow, bez kontroli ukladu)")
    if bledy:
        print(f"BLEDY WALIDACJI ({len(bledy)}) wedlug {SCHEMAT}:")
        for b in bledy[:300]:
            print(f"  {b}")
        if len(bledy) > 300:
            print(f"  ... i {len(bledy) - 300} kolejnych")
        sys.exit(1)
    print("walidacja: bez bledow")


if __name__ == "__main__":
    main()
