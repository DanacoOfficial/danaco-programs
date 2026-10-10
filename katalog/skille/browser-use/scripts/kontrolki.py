# skill: browser-use
# danaco-id: danaco-id-1064
# program: browser-use
# plik: scripts/kontrolki.py
# Wypisuje kontrolki bieżącej karty z drzewa dostępności: rola, nazwa i środek w pikselach widoku (gotowe do click_at_xy).
# Użycie: browser-use < kontrolki.py   albo przez uruchom.sh. Drzewo ma tysiące węzłów, dlatego filtrujemy role interakcji.
ROLE = {"button", "textbox", "spinbutton", "combobox", "checkbox", "radio", "link", "searchbox", "menuitem", "tab", "switch", "slider"}
wynik = []
for wezel in cdp("Accessibility.getFullAXTree")["nodes"]:
    rola = wezel.get("role", {}).get("value")
    if rola not in ROLE or wezel.get("ignored"):
        continue
    identyfikator = wezel.get("backendDOMNodeId")
    srodek = None
    if identyfikator:
        try:
            ramka = cdp("DOM.getBoxModel", backendNodeId=identyfikator)["model"]["content"]
            srodek = (round(sum(ramka[0::2]) / 4), round(sum(ramka[1::2]) / 4))
        except Exception:
            srodek = None
    wynik.append((rola, wezel.get("name", {}).get("value", ""), srodek))
for rola, nazwa, srodek in wynik:
    print(f"{rola}\t{nazwa}\t{srodek}")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `browser-use` · danaco-id-1064 · plik `scripts/kontrolki.py`
