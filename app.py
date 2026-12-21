
import streamlit as st
import pandas as pd
from datetime import datetime
from io import BytesIO

from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(
    page_title="Magazyn Elektroniki",
    page_icon="📦",
    layout="wide"
)

# =========================
# INICJALIZACJA
# =========================

if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state["historia"] = []

# =========================
# FUNKCJE
# =========================

def zapisz_historie(nazwa, typ, ilosc):
    st.session_state["historia"].append({
        "Data": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Towar": nazwa,
        "Operacja": typ,
        "Ilość": ilosc
    })


def eksport_excel():
    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        st.session_state["towary"].to_excel(
            writer, index=False, sheet_name="Towary"
        )

        pd.DataFrame(
            st.session_state["historia"]
        ).to_excel(
            writer, index=False, sheet_name="Historia"
        )

    return output.getvalue()


# =========================
# NAGŁÓWEK
# =========================

st.title("📦 Magazyn Elektroniki")
st.caption("System zarządzania stanami magazynowymi")

towary = st.session_state["towary"]

# =========================
# DASHBOARD
# =========================

liczba_produktow = len(towary)
suma_sztuk = int(towary["liczba"].sum())
niskie_stany = int((towary["liczba"] <= 5).sum())

col1, col2, col3 = st.columns(3)

col1.metric("📦 Liczba produktów", liczba_produktow)
col2.metric("📊 Łączna liczba sztuk", suma_sztuk)
col3.metric("⚠️ Niskie stany", niskie_stany)

st.divider()

# =========================
# ZAKŁADKI
# =========================

tab1, tab2, tab3, tab4 = st.tabs([
    "📥 Operacje",
    "📋 Towary",
    "📈 Statystyki",
    "🕒 Historia"
])

# =========================
# OPERACJE
# =========================

with tab1:

    st.subheader("Nowa operacja magazynowa")

    lista_towarow = sorted(towary["nazwa"].tolist())

    with st.form("operacja"):

        if lista_towarow:
            wybrany_towar = st.selectbox(
                "Wybierz towar",
                lista_towarow
            )
        else:
            wybrany_towar = None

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

            if wybrany_towar is None:
                st.error("Brak produktów w magazynie.")

            else:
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


# =========================
# LISTA TOWARÓW
# =========================

with tab2:

    st.subheader("Aktualny stan magazynowy")

    szukaj = st.text_input(
        "🔍 Wyszukaj produkt"
    )

    pokaz_niskie = st.checkbox(
        "Pokaż tylko niskie stany"
    )

    df = st.session_state["towary"].copy()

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
        "📥 Pobierz Excel",
        data=eksport_excel(),
        file_name="magazyn.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


# =========================
# STATYSTYKI
# =========================

with tab3:

    st.subheader("Statystyki magazynu")

    df = st.session_state["towary"]

    st.bar_chart(
        df.set_index("nazwa")["liczba"]
    )

    st.subheader("Produkty z niskim stanem")

    niskie = df[df["liczba"] <= 5]

    if not niskie.empty:
        st.dataframe(
            niskie,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.success("Wszystkie produkty mają odpowiedni stan.")


# =========================
# HISTORIA
# =========================

with tab4:

    st.subheader("Historia operacji")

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
            "📥 Pobierz historię",
            data=historia.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="historia_magazynu.csv",
            mime="text/csv"
        )
