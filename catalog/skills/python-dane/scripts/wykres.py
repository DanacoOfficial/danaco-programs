#!/usr/bin/env python-dane
# skill: python-dane
# danaco-id: danaco-id-0198
# program: python-dane
# plik: scripts/wykres.py
"""Użycie: python-dane wykres.py PREFIKS
Rysuje wykres słupkowy plotly i zapisuje PREFIKS.png (1200×675) i PREFIKS.svg przez kaleido,
które steruje Chrome z PATH (/danaco-nexus/danaco-programs/bin/chrome). Gdy kaleido zawiedzie,
zapisuje te same pliki matplotlib z backendem Agg i zgłasza to na stderr."""
import sys

import pandas as pd

if len(sys.argv) != 2:
    sys.exit("Użycie: wykres.py PREFIKS")
prefiks = sys.argv[1]
df = pd.DataFrame({"miasto": ["Warszawa", "Kraków", "Łódź", "Gdańsk"],
                   "sprzedaz": [4.2e6, 2.9e6, 1.7e6, 1.1e6]}).sort_values("sprzedaz")
tytul = "Sprzedaż według miast, I kw. 2026 [mln zł]"

try:
    import plotly.express as px
    fig = px.bar(df, x=df["sprzedaz"] / 1e6, y="miasto", orientation="h", title=tytul,
                 text=(df["sprzedaz"] / 1e6).map(lambda v: f"{v:.1f}".replace(".", ",")),
                 labels={"x": "mln zł", "miasto": ""}, template="simple_white")
    fig.update_traces(marker_color="#1F4E78", textposition="outside")
    fig.update_layout(separators=", ")
    fig.write_image(f"{prefiks}.png", width=1200, height=675)
    fig.write_image(f"{prefiks}.svg", width=1200, height=675)
    silnik = "plotly+kaleido"
except Exception as blad:
    print(f"kaleido zawiodło ({type(blad).__name__}: {blad}); zapis przez matplotlib", file=sys.stderr)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rys, os_ = plt.subplots(figsize=(8, 4.5), dpi=150)
    os_.barh(df["miasto"], df["sprzedaz"] / 1e6, color="#1F4E78")
    os_.set_title(tytul)
    os_.spines[["top", "right"]].set_visible(False)
    rys.tight_layout()
    rys.savefig(f"{prefiks}.png")
    rys.savefig(f"{prefiks}.svg")
    silnik = "matplotlib"
print(f"silnik={silnik} pliki={prefiks}.png,{prefiks}.svg")

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `python-dane` · danaco-id-0198 · plik `scripts/wykres.py`
