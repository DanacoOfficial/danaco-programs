#!/usr/bin/python3
# skill: khard
# danaco-id: danaco-id-0289
# program: khard
# plik: scripts/sprawdz-vdir.py
"""Kontrola poprawności plików .ics/.vcf (pojedyncze pliki albo katalogi vdir) przed importem
lub synchronizacją. Uruchamiaj systemowym /usr/bin/python3 (biblioteki icalendar i vobject z instalacji khal
dołącza sam skrypt): /usr/bin/python3 sprawdz-vdir.py KATALOG_LUB_PLIK [...]
BŁĄD = plik zostanie odrzucony albo zepsuje synchronizację; uwaga = ryzyko błędnego wyświetlenia.
Kod wyjścia 1, gdy są BŁĘDY."""
import sys, os, re, collections
sys.path.insert(0, "/danaco-nexus/danaco-programs/poczta/kalendarze-cli/program/usr/lib/python3/dist-packages")
import icalendar, vobject

bledy = uwagi = 0
uidy = collections.defaultdict(list)
emaile = collections.defaultdict(list)


def zglos(plik, poziom, tekst):
    global bledy, uwagi
    if poziom == "BŁĄD":
        bledy += 1
    else:
        uwagi += 1
    print(f"{plik}: {poziom}: {tekst}")


def surowe(plik, dane):
    if not dane.endswith(b"\n"):
        zglos(plik, "uwaga", "brak końcowego znaku nowego wiersza")
    if b"\r\n" not in dane:
        zglos(plik, "uwaga", "wiersze zakończone LF zamiast CRLF (RFC 5545/6350 wymaga CRLF; większość serwerów toleruje)")
    for nr, w in enumerate(dane.split(b"\n"), 1):
        if len(w.rstrip(b"\r")) > 75:
            zglos(plik, "uwaga", f"wiersz {nr} ma {len(w.rstrip(b'\r'))} bajtów > 75 bez zawinięcia (folding)")
            break
    try:
        dane.decode("utf-8")
    except UnicodeDecodeError:
        zglos(plik, "BŁĄD", "plik nie jest w UTF-8")


def ics(plik):
    dane = open(plik, "rb").read()
    surowe(plik, dane)
    try:
        kal = icalendar.Calendar.from_ical(dane)
    except Exception as e:
        return zglos(plik, "BŁĄD", f"nie da się sparsować: {e}")
    for pole in ("VERSION", "PRODID"):
        if not kal.get(pole):
            zglos(plik, "BŁĄD", f"VCALENDAR bez {pole}")
    strefy = {str(t.get("TZID")) for t in kal.walk("VTIMEZONE")}
    zdarzenia = list(kal.walk("VEVENT")) + list(kal.walk("VTODO"))
    if not zdarzenia:
        zglos(plik, "BŁĄD", "brak VEVENT/VTODO")
    for ev in zdarzenia:
        uid = str(ev.get("UID", ""))
        if not uid:
            zglos(plik, "BŁĄD", "zdarzenie bez UID")
        elif not ev.get("RECURRENCE-ID"):
            uidy[uid].append(plik)
        if not ev.get("DTSTAMP"):
            zglos(plik, "BŁĄD", f"{uid}: brak DTSTAMP")
        if not ev.get("DTSTART"):
            zglos(plik, "BŁĄD", f"{uid}: brak DTSTART")
            continue
        start = ev.decoded("DTSTART")
        tzid = ev["DTSTART"].params.get("TZID")
        if tzid and tzid not in strefy:
            zglos(plik, "uwaga", f"{uid}: TZID={tzid} bez bloku VTIMEZONE (RFC 5545 go wymaga; Outlook bywa wrażliwy)")
        if hasattr(start, "hour") and start.tzinfo is None:
            zglos(plik, "uwaga", f"{uid}: czas „pływający” bez strefy - każdy klient pokaże go w swojej strefie")
        if ev.get("DTEND") and ev.get("DURATION"):
            zglos(plik, "BŁĄD", f"{uid}: jednocześnie DTEND i DURATION")
        if ev.get("DTEND"):
            koniec = ev.decoded("DTEND")
            if type(koniec) is not type(start):
                zglos(plik, "BŁĄD", f"{uid}: DTSTART i DTEND różnych typów (data vs data-czas)")
            elif koniec <= start if not hasattr(start, "hour") else koniec < start:
                zglos(plik, "BŁĄD", f"{uid}: DTEND przed DTSTART (lub równe przy zdarzeniu całodniowym)")
        if not ev.get("SUMMARY"):
            zglos(plik, "uwaga", f"{uid}: brak SUMMARY (pusty tytuł w kalendarzu)")


def vcf(plik):
    dane = open(plik, "rb").read()
    surowe(plik, dane)
    try:
        karty = list(vobject.readComponents(dane.decode("utf-8", "replace")))
    except Exception as e:
        return zglos(plik, "BŁĄD", f"nie da się sparsować: {e}")
    for k in karty:
        wersja = k.version.value if hasattr(k, "version") else "?"
        uid = k.uid.value if hasattr(k, "uid") else ""
        if not uid:
            zglos(plik, "BŁĄD", "wizytówka bez UID - synchronizacja utworzy duplikaty")
        else:
            uidy[uid].append(plik)
        if not hasattr(k, "fn"):
            zglos(plik, "BŁĄD", f"{uid}: brak FN")
        if wersja == "3.0" and not hasattr(k, "n"):
            zglos(plik, "BŁĄD", f"{uid}: vCard 3.0 bez N (pole wymagane)")
        for e in k.contents.get("email", []):
            adres = e.value.strip().lower()
            emaile[adres].append(plik)
            if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", adres):
                zglos(plik, "uwaga", f"{uid}: podejrzany e-mail {adres}")
        for t in k.contents.get("tel", []):
            if not re.fullmatch(r"\+\d{7,15}", re.sub(r"[\s-]", "", t.value)):
                zglos(plik, "uwaga", f"{uid}: telefon {t.value} nie w formacie E.164 (+48…)")


cele = []
for a in sys.argv[1:]:
    if os.path.isdir(a):
        cele += [os.path.join(a, f) for f in sorted(os.listdir(a))]
    else:
        cele.append(a)
for p in cele:
    if p.endswith(".ics"):
        ics(p)
    elif p.endswith(".vcf"):
        vcf(p)
for uid, pliki in uidy.items():
    if len(pliki) > 1:
        zglos(pliki[0], "BŁĄD", f"UID {uid} powtórzony w {len(pliki)} plikach: {', '.join(pliki)}")
for adres, pliki in emaile.items():
    if len(set(pliki)) > 1:
        zglos(pliki[0], "uwaga", f"e-mail {adres} w {len(set(pliki))} wizytówkach - możliwy duplikat osoby")
print(f"plików: {len(cele)}, błędów: {bledy}, uwag: {uwagi}")
sys.exit(1 if bledy else 0)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `khard` · danaco-id-0289 · plik `scripts/sprawdz-vdir.py`
