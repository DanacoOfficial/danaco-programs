#!/usr/bin/env python3
"""Analiza eksportu Google Search Console (CSV z `gsc raport ... -o plik.csv`, wymiary query,page).

Uruchamiaj Pythonem z pandas: /danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python analiza_gsc.py RAPORT.csv
  [--poprzedni RAPORT_OKRES_WCZESNIEJ.csv] [--marka 'danaco|dana co'] [--min-wysw 100]
Wypisuje: podsumowanie (pozycja wazona wyswietleniami), szanse CTR (wynik slabszy niz typowy dla pozycji
na TEJ witrynie), frazy "tuz za podium" (pozycje 8-20), kanibalizacje (fraza dzielona przez kilka stron),
podzial marka / bez marki i - z --poprzedni - zmiany fraz miedzy okresami.
"""
import argparse
import sys

import pandas as pd


def wazona_pozycja(d):
    return (d["position"] * d["impressions"]).sum() / max(d["impressions"].sum(), 1)


def koszyk(pos):
    return pd.cut(pos, [0, 1.5, 2.5, 3.5, 5.5, 10.5, 20.5, 1000],
                  labels=["1", "2", "3", "4-5", "6-10", "11-20", "21+"])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("raport")
    a.add_argument("--poprzedni")
    a.add_argument("--marka", help="wyrazenie regularne nazwy marki (frazy brandowe)")
    a.add_argument("--min-wysw", type=int, default=100, help="prog wyswietlen dla list szans")
    o = a.parse_args()
    d = pd.read_csv(o.raport)
    brak = {"query", "page", "clicks", "impressions", "position"} - set(d.columns)
    if brak:
        sys.exit(f"brak kolumn {sorted(brak)} - eksportuj z --wymiary query,page")
    d["ctr"] = d["clicks"] / d["impressions"].where(d["impressions"] > 0)
    pd.set_option("display.width", 200, "display.max_colwidth", 60)

    print(f"== Podsumowanie: {len(d)} wierszy, klikniecia {d.clicks.sum()}, wyswietlenia {d.impressions.sum()}, "
          f"CTR {d.clicks.sum() / max(d.impressions.sum(), 1):.2%}, pozycja wazona {wazona_pozycja(d):.1f} "
          f"(srednia zwykla {d.position.mean():.1f} - nie uzywaj jej)")

    d["koszyk"] = koszyk(d["position"])
    krzywa = d[d.impressions >= 20].groupby("koszyk", observed=True).apply(
        lambda g: g.clicks.sum() / g.impressions.sum(), include_groups=False)
    print("\n== CTR wg pozycji na tej witrynie (wiersze >= 20 wyswietlen)")
    print(krzywa.map("{:.1%}".format).to_string())

    d["ctr_typowy"] = d["koszyk"].map(krzywa).astype(float)
    sz = d[(d.impressions >= o.min_wysw) & (d.position <= 10.5) & (d.ctr < 0.5 * d.ctr_typowy)].copy()
    sz["utracone_klikniecia"] = (sz.ctr_typowy * sz.impressions - sz.clicks).round()
    print(f"\n== Szanse CTR (pozycja <= 10, CTR < polowy typowego, >= {o.min_wysw} wyswietlen): popraw title/opis")
    print(sz.sort_values("utracone_klikniecia", ascending=False)[
        ["query", "page", "impressions", "clicks", "ctr", "position", "utracone_klikniecia"]].head(15).to_string(index=False))

    tz = d[(d.position > 7.5) & (d.position <= 20.5) & (d.impressions >= o.min_wysw)]
    print(f"\n== Tuz za czolowka (pozycje 8-20, >= {o.min_wysw} wyswietlen): rozbuduj tresc, linkowanie wewnetrzne")
    print(tz.sort_values("impressions", ascending=False)[["query", "page", "impressions", "position"]].head(15).to_string(index=False))

    q = d[d.impressions >= 10].copy()
    q["udzial"] = q.impressions / q.groupby("query").impressions.transform("sum")
    k = q[q.udzial >= 0.1].groupby("query").filter(lambda g: len(g) >= 2)
    print("\n== Kanibalizacja (fraza, >= 2 strony z >= 10% jej wyswietlen): wybierz jedna strone docelowa")
    print(k.sort_values(["query", "impressions"], ascending=[True, False])[
        ["query", "page", "impressions", "clicks", "position"]].to_string(index=False) if len(k) else "brak")

    if o.marka:
        m = d["query"].str.contains(o.marka, case=False, regex=True, na=False)
        for nazwa, g in (("marka", d[m]), ("bez marki", d[~m])):
            print(f"\n== {nazwa}: klikniecia {g.clicks.sum()}, wyswietlenia {g.impressions.sum()}, "
                  f"pozycja wazona {wazona_pozycja(g):.1f}")

    if o.poprzedni:
        p = pd.read_csv(o.poprzedni)
        agg = {"clicks": "sum", "impressions": "sum"}
        a1 = d.groupby("query").agg(agg).join(d.groupby("query").apply(wazona_pozycja, include_groups=False).rename("pozycja"))
        a0 = p.groupby("query").agg(agg).join(p.groupby("query").apply(wazona_pozycja, include_groups=False).rename("pozycja"))
        z = a1.join(a0, lsuffix="", rsuffix="_przed", how="outer").fillna(0)
        z["zmiana_klikniec"] = z.clicks - z.clicks_przed
        print("\n== Najwieksze spadki klikniec miedzy okresami")
        print(z.sort_values("zmiana_klikniec").head(10)[
            ["clicks_przed", "clicks", "zmiana_klikniec", "pozycja_przed", "pozycja"]].round(1).to_string())
        print("\n== Najwieksze wzrosty")
        print(z.sort_values("zmiana_klikniec", ascending=False).head(10)[
            ["clicks_przed", "clicks", "zmiana_klikniec", "pozycja_przed", "pozycja"]].round(1).to_string())


if __name__ == "__main__":
    main()
