#!/usr/bin/env python3
# skill: mailpit
# danaco-id: danaco-id-0301
# program: mailpit
# plik: scripts/sprawdz_mail.py
"""Kontrola jakości wiadomości przechwyconej przez Mailpit (poczta transakcyjna / newsletter).
Użycie: sprawdz_mail.py URL_MAILPIT [ZAPYTANIE] [--marketing] [--bez-linkow]
  ZAPYTANIE - składnia wyszukiwania Mailpit, np. 'subject:"zamówienia"' (domyślnie: najnowsza)
Kod wyjścia 1, gdy są BŁĘDY. Progi: HTML wspierany >= 90 %, rozmiar < 102 kB (obcinanie w Gmailu)."""
import json, sys, re, urllib.request, urllib.parse

urllib.request.install_opener(urllib.request.build_opener(urllib.request.ProxyHandler({})))  # Mailpit słucha lokalnie: bez pośrednika HTTP

arg = [a for a in sys.argv[1:] if not a.startswith("--")]
marketing = "--marketing" in sys.argv
linki = "--bez-linkow" not in sys.argv
B = arg[0].rstrip("/")
def get(p):
    return json.load(urllib.request.urlopen(B + p, timeout=60))
if len(arg) > 1:
    lista = get("/api/v1/search?query=" + urllib.parse.quote(arg[1]))["messages"]
else:
    lista = get("/api/v1/messages?limit=1")["messages"]
if not lista:
    sys.exit("brak wiadomości")
mid = lista[0]["ID"]
m = get(f"/api/v1/message/{mid}")
surowa = urllib.request.urlopen(f"{B}/api/v1/message/{mid}/raw", timeout=60).read().decode("utf-8", "replace")
naglowki = surowa.split("\r\n\r\n", 1)[0].split("\n\n", 1)[0]
h = {w.split(":", 1)[0].strip().lower() for w in naglowki.splitlines() if ":" in w and not w[:1].isspace()}
bledy, uwagi = [], []
print(f"Wiadomość: {m['Subject']!r}  ({mid})")
od = m["From"]
if not od.get("Name"):
    uwagi.append("From bez nazwy wyświetlanej (np. „Sklep Danaco <sklep@…>”)")
for nag in ("message-id", "date"):
    if nag not in h:  # sprawdzane w surowej wiadomości - Mailpit w API uzupełnia brakujące
        bledy.append(f"brak nagłówka {nag} - filtry antyspamowe go wymagają")
if m["HTML"] and not re.search(r"(?im)^content-type:\s*text/plain", surowa):  # API generuje Text z HTML
    bledy.append("brak części tekstowej (text/plain) - gorsza dostarczalność i dostępność")
if m["HTML"]:
    if not re.search(r'<html[^>]*\blang=', m["HTML"], re.I):
        uwagi.append("HTML bez atrybutu lang")
    bez_alt = re.findall(r'<img(?![^>]*\balt=)[^>]*>', m["HTML"], re.I)
    if bez_alt:
        uwagi.append(f"{len(bez_alt)} obrazów bez alt")
    hc = get(f"/api/v1/message/{mid}/html-check")["Total"]
    wsp = hc.get("Supported", 0)
    (bledy if wsp < 90 else uwagi if wsp < 95 else []).append(
        f"zgodność HTML z klientami poczty {wsp:.1f} % (częściowa {hc.get('Partial',0):.1f} %, brak {hc.get('Unsupported',0):.1f} %)")
if m["Size"] > 102 * 1024:
    bledy.append(f"rozmiar {m['Size']} B > 102 kB - Gmail obetnie treść")
if marketing:
    lu = m.get("ListUnsubscribe", {})
    if not lu.get("Header"):
        bledy.append("newsletter bez List-Unsubscribe (wymóg Gmail/Yahoo od 2024)")
    elif lu.get("HeaderPost") != "List-Unsubscribe=One-Click":
        uwagi.append("brak List-Unsubscribe-Post: List-Unsubscribe=One-Click")
if linki:
    lc = get(f"/api/v1/message/{mid}/link-check")
    for l in lc.get("Links", []):
        if l["StatusCode"] == 0 or l["StatusCode"] >= 400:
            bledy.append(f"link {l['URL']} -> {l['StatusCode']} {l['Status']}")
for b in bledy: print("  BŁĄD:", b)
for u in uwagi: print("  uwaga:", u)
print(f"  błędów: {len(bledy)}, uwag: {len(uwagi)}")
sys.exit(1 if bledy else 0)
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `mailpit` · danaco-id-0301 · plik `scripts/sprawdz_mail.py`
