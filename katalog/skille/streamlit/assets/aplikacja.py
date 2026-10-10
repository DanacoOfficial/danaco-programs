# skill: streamlit · danaco-id-0220 · plik: assets/aplikacja.py
import pandas as pd
import streamlit as st

st.title("Sprzedaż")
df = pd.DataFrame({"miasto": ["Łódź", "Kraków", "Gdańsk"], "kwota": [10, 50, 90]})
prog = st.slider("Próg kwoty", 0, 100, 20)
wynik = df[df.kwota >= prog]
st.dataframe(wynik)
st.write("Suma:", int(wynik.kwota.sum()))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `streamlit` · danaco-id-0220 · plik `assets/aplikacja.py`
