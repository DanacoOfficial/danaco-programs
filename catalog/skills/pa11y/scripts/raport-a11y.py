#!/usr/bin/env python3
# skill: pa11y
# danaco-id: danaco-id-1042
# program: pa11y
# plik: scripts/raport-a11y.py
"""Raport dostępności po polsku z wyników pa11y (--reporter json) dla jednej lub wielu stron.

- łączy wyniki obu silników (htmlcs + axe) i usuwa duplikaty (to samo kryterium WCAG + ten sam element),
- przypisuje kryterium WCAG 2.2, polski opis, priorytet naprawy (P1 blokuje, P2 utrudnia, P3 porządkowe),
- wskazuje problemy wspólne dla wielu stron (zwykle szablon/komponent – naprawa raz),
- zapisuje Markdown (raport dla klienta) i CSV (arkusz zadań).
Użycie: raport-a11y.py wyniki/a11y/*.json [--md raport.md] [--csv zadania.csv] [--prog 0]
Kod wyjścia: 1, gdy liczba unikalnych problemów P1+P2 > --prog.
"""
import argparse, csv, json, os, re, sys
from collections import defaultdict

# klucz: kod axe albo fragment kodu htmlcs → (kryterium, opis PL, priorytet)
REGULY = [
    ("image-alt", "1.1.1", "Obraz bez tekstu alternatywnego", 1), ("H37", "1.1.1", "Obraz bez tekstu alternatywnego", 1),
    ("H30", "2.4.4/1.1.1", "Link-obraz bez nazwy (obraz bez alt w linku)", 1), ("link-name", "2.4.4", "Link bez dostępnej nazwy", 1),
    ("button-name", "4.1.2", "Przycisk bez dostępnej nazwy", 1), ("H91.Button", "4.1.2", "Przycisk bez dostępnej nazwy", 1),
    ("label", "1.3.1/4.1.2", "Pole formularza bez etykiety", 1), ("select-name", "4.1.2", "Lista wyboru bez etykiety", 1),
    ("F68", "1.3.1", "Pole formularza bez powiązanej etykiety", 1), ("H91.Input", "4.1.2", "Pole formularza bez dostępnej nazwy", 1),
    ("H91.Select", "4.1.2", "Lista wyboru bez dostępnej nazwy", 1), ("H91.Textarea", "4.1.2", "Pole tekstowe bez nazwy", 1),
    ("color-contrast", "1.4.3", "Za niski kontrast tekstu (wymagane 4,5:1, duży tekst 3:1)", 2), ("G18", "1.4.3", "Za niski kontrast tekstu", 2),
    ("G145", "1.4.3", "Za niski kontrast dużego tekstu (wymagane 3:1)", 2),
    ("html-has-lang", "3.1.1", "Brak języka strony (lang)", 2), ("H57", "3.1.1", "Brak języka strony (lang)", 2),
    ("document-title", "2.4.2", "Brak tytułu strony", 2), ("H25", "2.4.2", "Brak tytułu strony", 2),
    ("frame-title", "4.1.2", "Ramka bez tytułu", 2), ("aria-", "4.1.2", "Błędne użycie ARIA", 2),
    ("heading-order", "1.3.1", "Nieciągła hierarchia nagłówków", 3), ("page-has-heading-one", "1.3.1", "Brak nagłówka h1", 3),
    ("bypass", "2.4.1", "Brak sposobu pominięcia powtarzalnych bloków (landmark main / link „przejdź do treści”)", 3),
    ("region", "1.3.1", "Treść poza obszarami orientacyjnymi (landmarkami)", 3), ("landmark", "1.3.1", "Problem z obszarami orientacyjnymi", 3),
    ("list", "1.3.1", "Niepoprawna struktura listy", 3), ("td-headers", "1.3.1", "Tabela bez powiązanych nagłówków", 2),
    ("th-has-data", "1.3.1", "Nagłówek tabeli bez danych", 3), ("duplicate-id", "4.1.1", "Powtórzony identyfikator", 3),
    ("meta-viewport", "1.4.4", "Zablokowane powiększanie strony", 1), ("autocomplete", "1.3.5", "Błędna wartość autocomplete", 2),
    ("target-size", "2.5.8", "Za mały cel dotyku (< 24×24 px)", 2), ("scrollable-region-focusable", "2.1.1", "Obszar przewijany niedostępny z klawiatury", 1),
]
PRIORYTET = {1: "P1 – blokuje", 2: "P2 – utrudnia", 3: "P3 – porządkowe"}


def klasyfikuj(kod):
    for klucz, kryt, opis, pr in REGULY:
        if klucz in kod:
            return kryt, opis, pr
    m = re.search(r"Guideline\d_\d+\.(\d_\d+_\d+)", kod)
    return (m.group(1).replace("_", ".") if m else "?"), "Inne naruszenie (zob. kod)", 2


def main():
    a = argparse.ArgumentParser()
    a.add_argument("pliki", nargs="+"); a.add_argument("--md"); a.add_argument("--csv"); a.add_argument("--prog", type=int, default=0)
    o = a.parse_args()
    problemy = {}                     # (strona, selektor) -> rekord
    strony = []
    for p in o.pliki:
        strona = re.sub(r"^(127\.0\.0\.1|localhost)_\d+_", "", os.path.basename(p).rsplit(".", 1)[0])
        strony.append(strona)
        try:
            dane = json.load(open(p))
        except Exception as e:
            print(f"{p}: błąd odczytu ({e})"); continue
        for x in dane:
            if x.get("type") != "error":
                continue
            kryt, opis, pr = klasyfikuj(x["code"])
            sel = re.sub(r"\s*>\s*$", "", x["selector"].strip())
            klucz = (strona, sel)                       # jeden wiersz na element – oba silniki i kody razem
            r = problemy.setdefault(klucz, {"kryteria": set(), "opisy": [], "priorytet": pr, "selektor": sel,
                                            "strona": strona, "fragment": x.get("context", "")[:120], "silniki": set(), "kody": set()})
            r["kryteria"].update(kryt.split("/"))
            if opis not in r["opisy"]: r["opisy"].append(opis)
            r["silniki"].add(x.get("runner", "?")); r["kody"].add(x["code"].split(".")[-1] if "WCAG" in x["code"] else x["code"])
            r["priorytet"] = min(r["priorytet"], pr)
    for r in problemy.values():
        r["kryterium"] = ", ".join(sorted(r["kryteria"])); r["opis"] = "; ".join(r["opisy"])
    wspolne = defaultdict(set)
    for (strona, sel) in problemy:
        wspolne[sel].add(strona)
    lista = sorted(problemy.values(), key=lambda r: (r["priorytet"], r["kryterium"], r["strona"], r["selektor"]))
    p12 = sum(1 for r in lista if r["priorytet"] <= 2)
    print(f"RAPORT A11Y: strony={len(strony)} problemy_unikalne={len(lista)} "
          f"P1={sum(r['priorytet']==1 for r in lista)} P2={sum(r['priorytet']==2 for r in lista)} P3={sum(r['priorytet']==3 for r in lista)}")
    for r in lista:
        n = len(wspolne[r["selektor"]])
        print(f"  [{PRIORYTET[r['priorytet']][:2]}] {r['kryterium']:<9} {r['opis']} – {r['strona']}: {r['selektor'][:70]}"
              f" ({'+'.join(sorted(r['silniki']))}){' [na ' + str(n) + ' stronach]' if n > 1 else ''}")
    if o.md:
        with open(o.md, "w", encoding="utf-8") as f:
            f.write(f"# Raport dostępności (WCAG 2.2 AA, test automatyczny)\n\nStrony: {len(strony)}. "
                    f"Unikalne problemy: {len(lista)} (P1: {sum(r['priorytet']==1 for r in lista)}, "
                    f"P2: {sum(r['priorytet']==2 for r in lista)}, P3: {sum(r['priorytet']==3 for r in lista)}).\n\n"
                    "Test automatyczny wykrywa część problemów; wymagany jest też przegląd ręczny (klawiatura, czytnik ekranu, "
                    "powiększenie 200 %, sens tekstów alternatywnych i linków).\n\n"
                    "| Priorytet | Kryterium | Problem | Strona | Element | Silniki |\n|---|---|---|---|---|---|\n")
            for r in lista:
                f.write(f"| {PRIORYTET[r['priorytet']]} | {r['kryterium']} | {r['opis']} | {r['strona']} | "
                        f"`{r['selektor'].replace('|', '/')}` | {'+'.join(sorted(r['silniki']))} |\n")
    if o.csv:
        with open(o.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["priorytet", "kryterium", "problem", "strona", "selektor", "fragment", "silniki", "kody"])
            for r in lista:
                w.writerow([PRIORYTET[r["priorytet"]], r["kryterium"], r["opis"], r["strona"], r["selektor"], r["fragment"],
                            "+".join(sorted(r["silniki"])), " ".join(sorted(r["kody"]))])
    sys.exit(1 if p12 > o.prog else 0)


if __name__ == "__main__":
    main()

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `pa11y` · danaco-id-1042 · plik `scripts/raport-a11y.py`
