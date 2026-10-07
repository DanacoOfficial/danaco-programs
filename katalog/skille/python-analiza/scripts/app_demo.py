"""Przykladowa aplikacja Streamlit: podglad danych sprzedazowych z wykresem i metryka.

Dwie sciezki uzycia (patrz SKILL.md sekcja 3):
  A) uruchomienie na czas jednego wywolania run_program + curl na /_stcore/health,
  B) pozostawienie tego pliku jako gotowej dostawy dla klienta ("streamlit run app_demo.py").

Uruchomienie testowe w piaskownicy:
    streamlit run app_demo.py --server.port 48317 --server.address 127.0.0.1 \
        --server.headless true --browser.gatherUsageStats false --server.fileWatcherType none
"""
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Nexus - sprzedaz", layout="wide")
st.title("Nexus - podglad sprzedazy")

sciezka_danych = "dane.csv"
dane = pd.read_csv(sciezka_danych)

st.subheader("Dane zrodlowe")
st.dataframe(dane)

st.subheader("Suma kwot wg produktu")
podsumowanie = dane.groupby("produkt")["kwota"].sum().sort_values(ascending=False)
st.bar_chart(podsumowanie)

col1, col2 = st.columns(2)
col1.metric("Liczba transakcji", len(dane))
col2.metric("Suma sprzedazy", f"{dane['kwota'].sum():.2f}")
