#!/danaco-nexus/danaco-programs/web/seo/srodowisko/bin/python
# skill: advertools · danaco-id: danaco-id-1061 · program: advertools · plik: scripts/audyt-crawl.py
# Ustalenia SEO z wagami z pliku advertools crawl (.jl) i opcjonalnie mapy witryny (CSV z advertools sitemaps).
import argparse
import sys

import pandas as pd

TITLE_MIN, TITLE_MAX = 30, 60
OPIS_MIN, OPIS_MAX = 70, 160
SLOW_MIN = 250
KOLUMNY = ("title", "meta_desc", "h1", "canonical", "meta_robots", "img_bez_alt", "body_text")


def ustalenia(d, mapa):
    u = []

    def dodaj(waga, problem, wiersze, szczegol=lambda r: ""):
        for _, r in wiersze.iterrows():
            u.append({"waga": waga, "problem": problem, "url": r["url"], "szczegol": szczegol(r)})

    ok = d[d.status == 200]
    dodaj("krytyczne", "status HTTP inny niż 200", d[d.status != 200], lambda r: str(r["status"]))
    if "redirect_urls" in d.columns:
        dodaj("ważne", "przekierowanie w linkach wewnętrznych", d[d.redirect_urls.notna()],
              lambda r: f"{r['redirect_urls']} -> {r['url']} ({r.get('redirect_reasons')})")
    noidx = ok.meta_robots.fillna("").str.contains("noindex", case=False)
    dodaj("ważne", "noindex (sprawdź, czy celowy)", ok[noidx])
    ind = ok[~noidx]

    dodaj("krytyczne", "brak title", ind[ind.title.fillna("").str.strip() == ""])
    dl = ind.title.fillna("").str.len()
    dodaj("drobne", f"title poza {TITLE_MIN}–{TITLE_MAX} znaków", ind[(dl > 0) & ((dl < TITLE_MIN) | (dl > TITLE_MAX))],
          lambda r: f"{len(str(r['title']))} zn.: {r['title']}")
    dodaj("ważne", "zduplikowany title", ind[ind.title.notna() & ind.duplicated("title", keep=False)],
          lambda r: str(r["title"]))
    dodaj("ważne", "brak meta description", ind[ind.meta_desc.isna()])
    dl = ind.meta_desc.fillna("").str.len()
    dodaj("drobne", f"meta description poza {OPIS_MIN}–{OPIS_MAX} znaków",
          ind[(dl > 0) & ((dl < OPIS_MIN) | (dl > OPIS_MAX))], lambda r: f"{len(str(r['meta_desc']))} zn.")
    dodaj("ważne", "zduplikowany meta description", ind[ind.meta_desc.notna() & ind.duplicated("meta_desc", keep=False)],
          lambda r: str(r["meta_desc"])[:60])

    h1n = ind.h1.fillna("").map(lambda s: 0 if s == "" else len(str(s).split("@@")))
    dodaj("ważne", "brak H1", ind[h1n == 0])
    dodaj("drobne", "więcej niż jeden H1", ind[h1n > 1], lambda r: str(r["h1"]).replace("@@", " | "))
    can = ind[ind.canonical.notna() & (ind.canonical.astype(str).str.rstrip("/") != ind.url.str.rstrip("/"))]
    dodaj("ważne", "canonical wskazuje inny adres", can, lambda r: str(r["canonical"]))
    dodaj("drobne", "obrazy bez alt", ind[ind.img_bez_alt.astype(float).fillna(0) > 0],
          lambda r: f"{int(float(r['img_bez_alt']))} szt.")
    slowa = ind.body_text.fillna("").str.split().str.len()
    dodaj("drobne", f"mało treści (< {SLOW_MIN} słów)", ind[slowa < SLOW_MIN],
          lambda r: f"{len(str(r['body_text']).split())} słów")

    if mapa is not None:
        w_mapie, w_crawlu = set(mapa["loc"]), set(d["url"])
        for x in sorted(w_mapie - w_crawlu):
            u.append({"waga": "ważne", "problem": "w mapie witryny, nieosiągalny linkami", "url": x, "szczegol": ""})
        for x in sorted(set(ind["url"]) - w_mapie):
            u.append({"waga": "drobne", "problem": "indeksowalny, brak w mapie witryny", "url": x, "szczegol": ""})
        for x in sorted(w_mapie & set(ok[noidx]["url"])):
            u.append({"waga": "ważne", "problem": "noindex, a jest w mapie witryny", "url": x, "szczegol": ""})
    return ok, ind, pd.DataFrame(u, columns=["waga", "problem", "url", "szczegol"])


def main():
    a = argparse.ArgumentParser(description="Audyt SEO z wyniku advertools crawl.")
    a.add_argument("crawl", help="plik .jl z advertools crawl")
    a.add_argument("--mapa", help="CSV z advertools sitemaps (kolumna loc)")
    a.add_argument("--csv", help="zapisz ustalenia do CSV")
    o = a.parse_args()
    d = pd.read_json(o.crawl, lines=True)
    if d.empty:
        sys.exit("pusty crawl: sprawdź -d (dozwolona domena) i adres startowy")
    for k in KOLUMNY:
        if k not in d.columns:
            d[k] = pd.NA
    ok, ind, w = ustalenia(d, pd.read_csv(o.mapa) if o.mapa else None)
    w["k"] = w.waga.map({"krytyczne": 0, "ważne": 1, "drobne": 2})
    w = w.sort_values(["k", "problem", "url"]).drop(columns="k")
    print(f"stron: {len(d)} (200: {len(ok)}, indeksowalnych: {len(ind)}), ustaleń: {len(w)} "
          f"(krytyczne {sum(w.waga == 'krytyczne')}, ważne {sum(w.waga == 'ważne')}, drobne {sum(w.waga == 'drobne')})")
    pd.set_option("display.width", 220, "display.max_colwidth", 70)
    print(w.to_string(index=False))
    if o.csv:
        w.to_csv(o.csv, index=False)


if __name__ == "__main__":
    main()
# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
