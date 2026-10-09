#!/usr/bin/env python3
"""Audyt SEO z wyniku `advertools crawl` (plik .jl) i opcjonalnie mapy witryny (CSV z `advertools sitemaps`).

Uruchamiaj Pythonem srodowiska SEO:
  /danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python audyt_crawl.py crawl.jl [--mapa mapa.csv] [--csv ustalenia.csv]
Crawl zrob z dodatkowymi selektorami (bez nich audyt pominie noindex i obrazy bez alt):
  echo https://strona.pl/ | advertools crawl crawl.jl -l 1 -d strona.pl \
    --xpath-selectors "meta_robots=//meta[@name='robots']/@content" "img_bez_alt=count(//img[not(@alt) or @alt=''])"
Kazde ustalenie: waga (krytyczne/wazne/drobne), problem, adres, szczegol.
"""
import argparse
import sys

import pandas as pd

TITLE_MIN, TITLE_MAX = 30, 60          # znaki; dokladniej w pikselach: copy-serp
OPIS_MIN, OPIS_MAX = 70, 160
SLOW_MIN = 250                          # strona tresciowa krotsza = "cienka" (do oceny czlowieka)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("crawl")
    a.add_argument("--mapa", help="CSV z advertools sitemaps (kolumna loc)")
    a.add_argument("--csv", help="zapisz ustalenia do CSV")
    o = a.parse_args()
    d = pd.read_json(o.crawl, lines=True)
    if d.empty:
        sys.exit("pusty crawl - sprawdz -d (allowed domains) i adres startowy")
    for k in ("title", "meta_desc", "h1", "canonical", "meta_robots", "img_bez_alt", "body_text"):
        if k not in d.columns:
            d[k] = pd.NA
    u = []

    def dodaj(waga, problem, wiersze, szczegol=lambda r: ""):
        for _, r in wiersze.iterrows():
            u.append({"waga": waga, "problem": problem, "url": r["url"], "szczegol": szczegol(r)})

    ok = d[d.status == 200].copy()
    dodaj("krytyczne", f"status HTTP inny niz 200", d[d.status != 200], lambda r: str(r["status"]))
    if "redirect_urls" in d.columns:
        dodaj("wazne", "przekierowanie w linkach wewnetrznych", d[d.redirect_urls.notna()],
              lambda r: f"{r['redirect_urls']} -> {r['url']} ({r.get('redirect_reasons')})")

    noidx = ok.meta_robots.fillna("").str.contains("noindex", case=False)
    dodaj("wazne", "noindex (sprawdz, czy celowe)", ok[noidx])
    ind = ok[~noidx]

    dodaj("krytyczne", "brak title", ind[ind.title.isna() | (ind.title.fillna("").str.strip() == "")])
    dl = ind.title.fillna("").str.len()
    dodaj("drobne", f"title poza {TITLE_MIN}-{TITLE_MAX} znakow", ind[(dl > 0) & ((dl < TITLE_MIN) | (dl > TITLE_MAX))],
          lambda r: f"{len(str(r['title']))} zn.: {r['title']}")
    dup = ind[ind.title.notna() & ind.duplicated("title", keep=False)]
    dodaj("wazne", "zduplikowany title", dup, lambda r: str(r["title"]))

    dodaj("wazne", "brak meta description", ind[ind.meta_desc.isna()])
    dl = ind.meta_desc.fillna("").str.len()
    dodaj("drobne", f"meta description poza {OPIS_MIN}-{OPIS_MAX} znakow", ind[(dl > 0) & ((dl < OPIS_MIN) | (dl > OPIS_MAX))],
          lambda r: f"{len(str(r['meta_desc']))} zn.")
    dodaj("wazne", "zduplikowany meta description", ind[ind.meta_desc.notna() & ind.duplicated("meta_desc", keep=False)],
          lambda r: str(r["meta_desc"])[:60])

    h1n = ind.h1.fillna("").map(lambda s: 0 if s == "" else len(str(s).split("@@")))
    dodaj("wazne", "brak H1", ind[h1n == 0])
    dodaj("drobne", "wiecej niz jeden H1", ind[h1n > 1], lambda r: str(r["h1"]).replace("@@", " | "))

    can = ind[ind.canonical.notna() & (ind.canonical.astype(str).str.rstrip("/") != ind.url.str.rstrip("/"))]
    dodaj("wazne", "canonical wskazuje inny adres (strona nie bedzie indeksowana sama)", can, lambda r: str(r["canonical"]))

    dodaj("drobne", "obrazy bez alt", ind[ind.img_bez_alt.fillna(0) > 0], lambda r: f"{int(r['img_bez_alt'])} szt.")

    slowa = ind.body_text.fillna("").str.split().str.len()
    dodaj("drobne", f"malo tresci (< {SLOW_MIN} slow)", ind[slowa < SLOW_MIN], lambda r: f"{len(str(r['body_text']).split())} slow")

    if o.mapa:
        m = pd.read_csv(o.mapa)
        w_mapie, w_crawlu = set(m["loc"]), set(d["url"])
        for x in sorted(w_mapie - w_crawlu):
            u.append({"waga": "wazne", "problem": "w mapie witryny, nieosiagalny linkami (sierota albo usuniety)", "url": x, "szczegol": ""})
        for x in sorted(set(ind["url"]) - w_mapie):
            u.append({"waga": "drobne", "problem": "indeksowalny, brak w mapie witryny", "url": x, "szczegol": ""})
        for x in sorted(w_mapie & set(d[noidx.reindex(d.index, fill_value=False)]["url"])):
            u.append({"waga": "wazne", "problem": "noindex, a jest w mapie witryny", "url": x, "szczegol": ""})

    w = pd.DataFrame(u, columns=["waga", "problem", "url", "szczegol"])
    w["k"] = w.waga.map({"krytyczne": 0, "wazne": 1, "drobne": 2})
    w = w.sort_values(["k", "problem", "url"]).drop(columns="k")
    print(f"stron: {len(d)} (200: {len(ok)}, indeksowalnych: {len(ind)}), ustalen: {len(w)} "
          f"(krytyczne {sum(w.waga == 'krytyczne')}, wazne {sum(w.waga == 'wazne')}, drobne {sum(w.waga == 'drobne')})")
    pd.set_option("display.width", 220, "display.max_colwidth", 70)
    print(w.to_string(index=False))
    if o.csv:
        w.to_csv(o.csv, index=False)


if __name__ == "__main__":
    main()
