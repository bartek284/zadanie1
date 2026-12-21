
import streamlit as st
import pandas as pd
from datetime import datetime

from magazyn import generuj_towary, przyjecie, wydanie

# =====================================
# KONFIGURACJA
# =====================================

st.set_page_config(
    page_title="Magazyn Elektroniki",
    page_icon="📦",
    layout="wide"
)

# =====================================
# INICJALIZACJA DANYCH
# =====================================

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = []

# =====================================
# FUNKCJE
# =====================================

def zapisz_historie(nazwa, typ, ilosc):
    st.session_state["historia"].append({
        "Data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Towar": nazwa,
        "Operacja": typ,
        "Ilość": ilosc
    })


def eksport_csv():
    return st.session_state["towary"].to_csv(
        index=False,
        sep=";",
        encoding="utf-8-sig"
    )


def dodaj_towar(nazwa, ilosc):
    df = st.session_state["towary"].copy()

    if nazwa.strip().lower() in df["nazwa"].str.lower().values:
        raise ValueError("Taki produkt już istnieje!")

    nowy = pd.DataFrame([{
        "nazwa": nazwa.strip(),
        "liczba": ilosc
    }])

    st.session_state["towary"] = pd.concat(
        [df, nowy],
        ignore_index=True
    )

    zapisz_historie(nazwa.strip(), "Dodanie produktu", ilosc)


# =====================================
# NAGŁÓWEK
# =====================================

st.title("📦 Magazyn Elektroniki")
st.caption("System zarządzania stanami magazynowymi")

towary = st.session_state["towary"]

# =====================================
# DASHBOARD
# =====================================

liczba_produktow = len(towary)
suma_sztuk = int(towary["liczba"].sum())
niskie_stany = int((towary["liczba"] <= 5).sum())

col1, col2, col3 = st.columns(3)

col1.metric("📦 Liczba produktów", liczba_produktow)
col2.metric("📊 Łączna liczba sztuk", suma_sztuk)
col3.metric("⚠️ Niskie stany", niskie_stany)

st.divider()

# =====================================
# ZAKŁADKI
# =====================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📥 Operacje",
    "➕ Dodaj produkt",
    "📋 Towary",
    "📈 Statystyki",
    "🕒 Historia"
])

# =====================================
# ZAKŁADKA 1 - OPERACJE
# =====================================

with tab1:

    st.subheader("Nowa operacja magazynowa")

    lista_towarow = sorted(
        st.session_state["towary"]["nazwa"].tolist()
    )

    if lista_towarow:

        with st.form("operacja"):

            wybrany_towar = st.selectbox(
                "Wybierz towar",
                lista_towarow
            )

            typ = st.selectbox(
                "Rodzaj operacji",
                ["Przyjęcie", "Wydanie"]
            )

            ilosc = st.number_input(
                "Ilość sztuk",
                min_value=1,
                value=1,
                step=1
            )

            zatwierdz = st.form_submit_button(
                "Wykonaj operację",
                use_container_width=True
            )

            if zatwierdz:

                try:
                    if typ == "Przyjęcie":
                        nowy_stan = przyjecie(
                            st.session_state["towary"],
                            wybrany_towar,
                            ilosc
                        )
                    else:
                        nowy_stan = wydanie(
                            st.session_state["towary"],
                            wybrany_towar,
                            ilosc
                        )

                    st.session_state["towary"] = nowy_stan

                    zapisz_historie(
                        wybrany_towar,
                        typ,
                        ilosc
                    )

                    st.success(
                        f"{typ}: {ilosc} szt. – {wybrany_towar}"
                    )

                except ValueError as e:
                    st.error(str(e))

    else:
        st.info("Brak produktów. Dodaj pierwszy produkt w zakładce Dodaj produkt.")

# =====================================
# ZAKŁADKA 2 - DODAWANIE PRODUKTÓW
# =====================================

with tab2:

    st.subheader("➕ Dodaj nowy produkt")

    with st.form("dodawanie_produktu", clear_on_submit=True):

        nazwa = st.text_input(
            "Nazwa produktu",
            placeholder="Np. Laptop Lenovo"
        )

        ilosc = st.number_input(
            "Początkowa ilość",
            min_value=0,
            value=0,
            step=1
        )

        dodaj = st.form_submit_button(
            "Dodaj produkt",
            use_container_width=True
        )

        if dodaj:

            if not nazwa.strip():
                st.error("Podaj nazwę produktu!")

            else:
                try:
                    dodaj_towar(nazwa, ilosc)
                    st.success(
                        f"Dodano produkt: {nazwa}"
                    )

                except ValueError as e:
                    st.error(str(e))

# =====================================
# ZAKŁADKA 3 - LISTA TOWARÓW
# =====================================

with tab3:

    st.subheader("📋 Aktualny stan magazynowy")

    df = st.session_state["towary"].copy()

    szukaj = st.text_input(
        "🔍 Wyszukaj produkt"
    )

    pokaz_niskie = st.checkbox(
        "Pokaż tylko produkty z niskim stanem"
    )

    if szukaj:
        df = df[
            df["nazwa"].str.contains(
                szukaj,
                case=False,
                na=False
            )
        ]

    if pokaz_niskie:
        df = df[df["liczba"] <= 5]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="📥 Pobierz magazyn CSV",
        data=eksport_csv(),
        file_name="magazyn.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.divider()

    st.subheader("🗑️ Usuń produkt")

    lista = st.session_state["towary"]["nazwa"].tolist()

    if lista:

        produkt_do_usuniecia = st.selectbox(
            "Wybierz produkt do usunięcia",
            lista,
            key="usun_produkt"
        )

        if st.button("Usuń wybrany produkt"):

            st.session_state["towary"] = (
                st.session_state["towary"][
                    st.session_state["towary"]["nazwa"]
                    != produkt_do_usuniecia
                ].reset_index(drop=True)
            )

            zapisz_historie(
                produkt_do_usuniecia,
                "Usunięcie produktu",
                0
            )

            st.success(
                f"Usunięto produkt: {produkt_do_usuniecia}"
            )

            st.rerun()

# =====================================
# ZAKŁADKA 4 - STATYSTYKI
# =====================================

with tab4:

    st.subheader("📈 Statystyki magazynowe")

    df = st.session_state["towary"]

    if not df.empty:

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Stan poszczególnych produktów**")

            st.bar_chart(
                df.set_index("nazwa")["liczba"]
            )

        with col2:
            st.write("**Produkty z niskim stanem**")

            niskie = df[df["liczba"] <= 5]

            if not niskie.empty:
                st.dataframe(
                    niskie,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.success("Wszystkie produkty mają odpowiedni stan.")

    else:
        st.info("Brak danych do wyświetlenia.")

# =====================================
# ZAKŁADKA 5 - HISTORIA
# =====================================

with tab5:

    st.subheader("🕒 Historia operacji")

    historia = pd.DataFrame(
        st.session_state["historia"]
    )

    if historia.empty:

        st.info("Nie wykonano jeszcze żadnych operacji.")

    else:

        st.dataframe(
            historia.sort_values(
                "Data",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "📥 Pobierz historię CSV",
            data=historia.to_csv(
                index=False,
                sep=";",
                encoding="utf-8-sig"
            ),
            file_name="historia_magazynu.csv",
            mime="text/csv"
        )

st.divider()

st.caption(
    "Magazyn Elektroniki | System zarządzania magazynem"
)
