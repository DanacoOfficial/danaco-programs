import pandas as pd
import streamlit as st

st.set_page_config(page_title="Nexus - sprzedaz", layout="wide")
st.title("Nexus - podglad sprzedazy")

dane = pd.read_csv("dane.csv")
st.subheader("Dane zrodlowe")
st.dataframe(dane)

st.subheader("Suma kwot wg produktu")
podsumowanie = dane.groupby("produkt")["kwota"].sum().sort_values(ascending=False)
st.bar_chart(podsumowanie)

st.metric("Liczba transakcji", len(dane))
