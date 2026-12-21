# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="Magazyn Elektroniki", layout="centered")

st.title("📦 System Zarządzania Magazynem Elektroniki")
st.markdown("**Etap 1:** Praca w pamięci aplikacji (bez zapisu trwałych zmian na dysku).")

# Inicjalizacja danych w sesji
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Sekcja 1: Formularz operacji (Przyjęcie/Wydanie)
st.subheader("📥 / 📤 Nowa operacja")

with st.form("formularz_operacji", clear_on_submit=True):
    towar_input = st.text_input("Nazwa towaru:")
    ilosc_input = st.number_input("Ilość:", min_value=1, value=1, step=1)
    typ_operacji = st.selectbox("Wybierz rodzaj operacji:", ["Przyjęcie", "Wydanie"])
    
    zatwierdz = st.form_submit_button("Wykonaj operację")
    
    if zatwierdz:
        if not towar_input.strip():
            st.error("Musisz podać nazwę towaru!")
        else:
            try:
                if typ_operacji == "Przyjęcie":
                    st.session_state["towary"] = przyjecie(
                        st.session_state["towary"], 
                        towar_input, 
                        ilosc_input
                    )
                    st.success(f"Pomyślnie przyjęto {ilosc_input} szt. towaru '{towar_input.strip()}'")
                elif typ_operacji == "Wydanie":
                    st.session_state["towary"] = wydanie(
                        st.session_state["towary"], 
                        towar_input, 
                        ilosc_input
                    )
                    st.success(f"Pomyślnie wydano {ilosc_input} szt. towaru '{towar_input.strip()}'")
            except ValueError as e:
                st.error(str(e))

# Sekcja 2: Stan Magazynu i Wyszukiwarka (Dodatkowa funkcjonalność)
st.subheader("📊 Aktualny stan magazynowy")

# Wyszukiwarka i filtrowanie
wyszukiwanie = st.text_input("🔍 Wyszukaj towar po nazwie:", "")
minimalny_stan = st.slider("Pokaż tylko towary o stanie większym lub równym:", 0, 100, 0)

# Filtrowanie ramki danych na potrzeby wyświetlania
df_wyswietlany = st.session_state["towary"].copy()

if wyszukiwanie:
    df_wyswietlany = df_wyswietlany[
        df_wyswietlany['nazwa'].str.contains(wyszukiwanie, case=False, na=False)
    ]

df_wyswietlany = df_wyswietlany[df_wyswietlany['liczba'] >= minimalny_stan]

# Wyświetlanie tabeli
st.dataframe(df_wyswietlany, use_container_width=True, hide_index=True)
