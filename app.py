import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import sqlite3

st.title("Statystyki piłkarskie")
st.set_page_config(layout="wide")

Angielska, Hiszpanska, Wloska, Niemiecka, Francuska, Holenderska, Portugalska, Polska, ILiga, Konferencja, Czeska, Dunska, Grecka, Norweska, Szwedzka = st.tabs(
    ["Premier League", "LaLiga", "Serie A", "Bundesliga", "ligue 1", "Eredivisie", "Liga Portugal", "🇵🇱 Ekstraklasa", "🇵🇱 Betclic 1 Liga", "Liga Konferencji", "🇨🇿 Chance Liga", "🇩🇰 Superliga", "🇬🇷 Super League", "🇳🇴 Elitenserien", "🇸🇪 Allsvenskan"])

Dane = sqlite3.connect("Dane.db")
Danemecze = """SELECT m.id_mecz,
                      m.kolejka,
                      r.Nazwa           AS Rozgrywki,
                      gosp.Nazwa        AS Gospodarz,
                      gosc.Nazwa        AS Gosc,
                      stat_gosp.Strzaly AS "Strzaly Gospo",
                      stat_gosp.Rozne   AS "Rozne Gospo",
                      stat_gosp.Faule   AS "Faule Gospo",
                      stat_gosp.Zolte   AS "Zolte Gospo",
                      stat_gosp.Czerwone AS "Czerwone Gospo",
                      stat_gosc.Strzaly AS "Strzaly Gosc",
                      stat_gosc.Rozne   AS "Rozne Gosc",
                      stat_gosc.Faule   AS "Faule Gosc",
                      stat_gosc.Zolte   AS "Zolte Gosc",
                      stat_gosc.Czerwone AS "Czerwone Gosc",
                      s.nazwa           as Sedzia
               FROM Mecze m
                        JOIN Rozgrywki r ON m.id_rozgrywek = r.id_rozgrywek
                        JOIN Druzyny gosp ON m.id_gospodarz = gosp.id_druzyna
                        JOIN Druzyny gosc ON m.id_gosc = gosc.id_druzyna
                        JOIN Statystyki stat_gosp ON m.id_mecz = stat_gosp.id_mecz AND stat_gosp.rola = 'Gospodarz'
                        JOIN Statystyki stat_gosc ON m.id_mecz = stat_gosc.id_mecz AND stat_gosc.rola = 'Gość'
                        JOIN Sedziowie s on m.id_sedzia = s.id_sedzia
               ORDER BY m.id_mecz desc;
            """
dane = pd.read_sql_query(Danemecze, Dane)
dane = dane.drop('id_mecz', axis=1)

def pokaz_faule_sedziego(df_ligi):
    df_ligi["Faule Meczowe"] = df_ligi['Faule Gospo'] + df_ligi['Faule Gosc']
    df_sedziowie = df_ligi.groupby('Sedzia').agg(
        Meczów=('Sedzia', 'count'),
        Średnia_fauli=('Faule Meczowe', 'mean')
    ).reset_index().round(1)

    df_sedziowie.sort_values(by='Średnia_fauli', ascending=False, inplace=True)
    sedziowie = sorted(df_ligi["Sedzia"].dropna().unique())
    klucz_ligi = df_ligi["Rozgrywki"].iloc[0]
    wysokosc = (len(df_sedziowie) * 35) + 40

    a1, a2 = st.columns(2)
    with a1:
        st.subheader("Sędziowie ligi")
        st.dataframe(df_sedziowie, hide_index=True, width=530, height=wysokosc)
        srednia_mecz = df_ligi["Faule Meczowe"].mean()
        st.write("Średnia ligowa na mecz:", round(srednia_mecz, 2))

    with a2:
        wybrany_sedzia = st.selectbox("Wybierz sędziego",sedziowie,key=f"sedzia_faule_{klucz_ligi}", width=300)

        df_sedzia = df_ligi[df_ligi['Sedzia'] == wybrany_sedzia].copy()
        df_sedzia["Mecz"] = df_sedzia["Gospodarz"] + " - " + df_sedzia["Gosc"]

        st.dataframe(df_sedzia,hide_index=True,column_order=['Gospodarz', 'Gosc', 'Faule Gospo', 'Faule Gosc', 'Faule Meczowe'],width =600)
        linia_sedzia = st.number_input("Linia", min_value=0.0, step=0.5, value=0.0,key=f"linia_sedzia_faule_{klucz_ligi}",width =300)
        rysuj_wykres(df_dane=df_sedzia,os_x="Mecz",os_y="Faule Meczowe", tytul=f"Faule w meczach: {wybrany_sedzia}",linia_kto=linia_sedzia, pokaz_os_x=False)


def pokaz_srednie_fauli(df_ligi):
    df_ligi_faule_gospo = df_ligi.groupby('Gospodarz').agg(
        Popełnione=('Faule Gospo', 'mean'),
        Wywalczone=('Faule Gosc', 'mean')
    ).reset_index().round(1)
    df_ligi_faule_gospo["Meczowe"] = df_ligi_faule_gospo["Popełnione"] + df_ligi_faule_gospo["Wywalczone"]

    df_ligi_faule_gosc = df_ligi.groupby('Gosc').agg(
        Popełnione=('Faule Gosc', 'mean'),
        Wywalczone=('Faule Gospo', 'mean')
    ).reset_index().round(1)
    df_ligi_faule_gosc["Meczowe"] = df_ligi_faule_gosc["Popełnione"] + df_ligi_faule_gosc["Wywalczone"]

    wysokosc = (len(df_ligi_faule_gospo) * 35) + 40
    st.subheader("Średnie fauli")
    a1, a2 = st.columns(2)
    with a1:
        st.dataframe(df_ligi_faule_gospo, hide_index=True, width=500, height=wysokosc)
    with a2:
        st.dataframe(df_ligi_faule_gosc, hide_index=True, width=500, height=wysokosc)

def pokaz_srednie_kartek(df_ligi):
    df_ligi_zolte_gospo = df_ligi.groupby('Gospodarz').agg(
        Otrzymane=('Zolte Gospo', 'mean'),
        Wywalczone=('Zolte Gosc', 'mean')
    ).reset_index().round(1)
    df_ligi_zolte_gospo["Meczowe"] = df_ligi_zolte_gospo["Otrzymane"] + df_ligi_zolte_gospo["Wywalczone"]

    df_ligi_zolte_gosc = df_ligi.groupby('Gosc').agg(
        Otrzymane =('Zolte Gosc', 'mean'),
        Wywalczone=('Zolte Gospo', 'mean')
    ).reset_index().round(1)
    df_ligi_zolte_gosc["Meczowe"] = df_ligi_zolte_gosc["Otrzymane"] + df_ligi_zolte_gosc["Wywalczone"]

    wysokosc = (len(df_ligi_zolte_gospo) * 35) + 40
    st.subheader("Średnie żółtych kartek")
    a1, a2 = st.columns(2)
    with a1:
        st.dataframe(df_ligi_zolte_gospo, hide_index=True, width=500, height=wysokosc)
    with a2:
        st.dataframe(df_ligi_zolte_gosc, hide_index=True, width=500, height=wysokosc)

def pokaz_kartki_sedziego(df_ligi):
    df_ligi["Zolte Meczowe"] = df_ligi['Zolte Gospo'] + df_ligi['Zolte Gosc']
    df_sedziowie = df_ligi.groupby('Sedzia').agg(
        Meczów=('Sedzia', 'count'),
        Średnia_zoltych=('Zolte Meczowe', 'mean')
    ).reset_index().round(1)

    df_sedziowie.sort_values(by='Średnia_zoltych', ascending=False, inplace=True)
    sedziowie = df_ligi["Sedzia"].unique()
    wysokosc = (len(df_sedziowie) * 35) + 40
    a1, a2 = st.columns(2)
    with a1:
        st.subheader("Sędziowie ligi")
        st.dataframe(df_sedziowie, hide_index=True, width=530, height=wysokosc)
        st.write("Średnia ligowa:", df_sedziowie["Średnia_zoltych"].mean().round(2))

    with a2:
        wybrany_sedzia = st.selectbox("Wybierz sedziego ", sedziowie)
        st.dataframe(df_ligi[(df_ligi['Sedzia'] == wybrany_sedzia)], hide_index=True,
                     column_order=['Gospodarz', 'Gosc', 'Zolte Gospo', 'Zolte Gosc'], width=500)

def pokaz_srednie_strzalow(df_ligi):
    df_ligi_strzały_gospo = df_ligi.groupby('Gospodarz').agg(
        Wykonane=('Strzaly Gospo', 'mean'),
        Przeciwnika=('Strzaly Gosc', 'mean')
    ).reset_index().round(1)
    df_ligi_strzały_gospo["Meczowe"] = df_ligi_strzały_gospo["Wykonane"] + df_ligi_strzały_gospo["Przeciwnika"]

    df_ligi_strzały_gosc = df_ligi.groupby('Gosc').agg(
        Wykonane=('Strzaly Gosc', 'mean'),
        Przeciwnika=('Strzaly Gospo', 'mean')
    ).reset_index().round(1)
    df_ligi_strzały_gosc["Meczowe"] = df_ligi_strzały_gosc["Wykonane"] + df_ligi_strzały_gosc["Przeciwnika"]

    wysokosc = (len(df_ligi_strzały_gospo) * 35) + 40
    st.subheader("Średnie strzałów")
    b1, b2 = st.columns(2)
    with b1:
        st.dataframe(df_ligi_strzały_gospo, hide_index=True, width=500, height=wysokosc)
    with b2:
        st.dataframe(df_ligi_strzały_gosc, hide_index=True, width=500, height=wysokosc)


def pokaz_srednie_roznych(df_ligi):
    df_ligi_rożne_gospo = df_ligi.groupby('Gospodarz').agg(
        Wykonane=('Rozne Gospo', 'mean'),
        Przeciwnika=('Rozne Gosc', 'mean')
    ).reset_index().round(1)
    df_ligi_rożne_gospo["Meczowe"] = df_ligi_rożne_gospo["Wykonane"] + df_ligi_rożne_gospo["Przeciwnika"]

    df_ligi_rożne_gosc = df_ligi.groupby('Gosc').agg(
        Wykonane=('Rozne Gosc', 'mean'),
        Przeciwnika=('Rozne Gospo', 'mean')
    ).reset_index().round(1)
    df_ligi_rożne_gosc["Meczowe"] = df_ligi_rożne_gosc["Wykonane"] + df_ligi_rożne_gosc["Przeciwnika"]

    wysokosc = (len(df_ligi_rożne_gospo) * 35) + 40
    st.subheader("Średnie rzutów rożnych")
    sr1, sr2 = st.columns(2)
    with sr1:
        st.dataframe(df_ligi_rożne_gospo, hide_index=True, width=500, height=wysokosc)
    with sr2:
        st.dataframe(df_ligi_rożne_gosc, hide_index=True, width=500, height=wysokosc)


def rysuj_wykres(df_dane, os_x, os_y, tytul, linia_kto=None, pokaz_os_x=True):

    if linia_kto is not None and linia_kto > 0:
        pokryte_mask = df_dane[os_y] > linia_kto
        pokryte_ilosc = pokryte_mask.sum()
        wszystkie = len(df_dane)
        procent = (pokryte_ilosc / wszystkie * 100) if wszystkie > 0 else 0

        tytul_wykresu = f"{tytul} | Over {linia_kto}: {pokryte_ilosc}/{wszystkie} ({procent:.0f}%)"
        kolory_slupkow = ['#2ca02c' if val else '#d62728' for val in pokryte_mask]
    else:
        tytul_wykresu = tytul
        kolory_slupkow = '#83C9FF'

    kolumny_hover = ['Sedzia']
    for k in ['kolejka', 'Średnie fauli', 'Średnie żółtych']:
        if k in df_dane.columns:
            kolumny_hover.append(k)

    fig = px.bar(
        df_dane,
        x=os_x,
        y=os_y,
        title=tytul_wykresu,
        hover_data=kolumny_hover,
        text_auto=True
    )

    fig.update_traces(
        marker_color=kolory_slupkow,
        textfont_size=12,
        textangle=0,
        textposition="inside"
    )

    if linia_kto is not None and linia_kto > 0:
        fig.add_hline(
            y=linia_kto,
            line_dash="dash",
            line_color="yellow",
            annotation_text=f"Linia: {linia_kto}",
            annotation_position="bottom right"
        )

    fig.update_layout(xaxis_title=os_x,yaxis_title=os_y,showlegend=False,barmode='overlay')

    if not pokaz_os_x:
        fig.update_xaxes(showticklabels=False, title_text=None)

    st.plotly_chart(fig, width="stretch")

konfig_stat = {
    "Faule": {"kolumna": "Faule", "nazwa": "Faule"},
    "Rzuty rożne": {"kolumna": "Rozne", "nazwa": "Rożne"},
    "Strzały": {"kolumna": "Strzaly", "nazwa": "Strzały"},
    "Żółte": {"kolumna": "Zolte", "nazwa": "Żółte"}
}


def wyswietl_zakladke_ligi(nazwa_rozgrywek, klucz, dostepne_staty=None):
    if dostepne_staty is None:
        dostepne_staty = ["Faule", "Rzuty rożne", "Strzały", "Żółte"]

    df_ligi = dane[dane["Rozgrywki"] == nazwa_rozgrywek].copy()
    faule_mecz = df_ligi["Faule Gospo"] + df_ligi["Faule Gosc"]
    zolte_mecz = df_ligi["Zolte Gospo"] + df_ligi["Zolte Gosc"]

    df_ligi["Średnie fauli"] = faule_mecz.groupby(df_ligi["Sedzia"]).transform("mean").round(1)
    df_ligi["Średnie żółtych"] = zolte_mecz.groupby(df_ligi["Sedzia"]).transform("mean").round(1)
    st.title("Wybierz statystykę do wyświetlenia")

    col_stat, col_linia = st.columns([1, 1])
    with col_stat:
        stat = st.selectbox(
            "Statystyka",
            dostepne_staty,
            key=f"stat_{klucz}",
            width=300
        )
    with col_linia:
        with st.container(horizontal=True, horizontal_alignment="right"):
            wpisana_linia = st.number_input(
                "Linia drużyny",
                min_value=0.5,
                step=1.0,
                value=9.5,
                key=f"linia_{klucz}",
                width=300
            )

    kluby = sorted(df_ligi["Gospodarz"].unique())
    wybrany_klub = st.selectbox(
        "Wybierz drużynę",
        kluby,
        width=300,
        key=f"klub_{klucz}"
    )

    df_gospo = df_ligi[df_ligi['Gospodarz'] == wybrany_klub].copy()
    df_gosc = df_ligi[df_ligi['Gosc'] == wybrany_klub].copy()

    kol = konfig_stat[stat]["kolumna"]
    nazwa = konfig_stat[stat]["nazwa"]

    kol_mecz = f"{kol} Mecz"
    df_gospo[kol_mecz] = df_gospo[f"{kol} Gospo"] + df_gospo[f"{kol} Gosc"]
    df_gosc[kol_mecz] = df_gosc[f"{kol} Gospo"] + df_gosc[f"{kol} Gosc"]


    c1, c2 = st.columns(2)
    with c1:
        rysuj_wykres(df_dane=df_gospo, os_x='Gosc', os_y=f'{kol} Gospo', tytul=f'{nazwa} jako gospodarz', linia_kto=wpisana_linia)
        rysuj_wykres(df_dane=df_gosc, os_x='Gospodarz', os_y=f'{kol} Gosc', tytul=f'{nazwa} jako gość', linia_kto=wpisana_linia)
    with c2:
        rysuj_wykres(df_dane=df_gospo, os_x='Gosc', os_y=f'{kol} Gosc', tytul=f'{nazwa} przeciwnika jako gospodarz', linia_kto=wpisana_linia)
        rysuj_wykres(df_dane=df_gosc, os_x='Gospodarz', os_y=f'{kol} Gospo', tytul=f'{nazwa} przeciwnika jako gość', linia_kto=wpisana_linia)


    naglowek_mecz, pole_linia_mecz = st.columns([1, 1])
    with naglowek_mecz:
        st.subheader(f"{nazwa} meczowe")
    with pole_linia_mecz:
        with st.container(horizontal=True, horizontal_alignment="right"):
            linia_meczowa = st.number_input("Linia meczowa",min_value=0.5,step=1.0,value=22.5,key=f"linia_mecz_{klucz}",width=300
            )

    m1, m2 = st.columns(2)
    with m1:
        rysuj_wykres(df_dane=df_gospo,os_x='Gosc',os_y=kol_mecz,tytul=f'{nazwa} meczowe jako gospodarz',linia_kto=linia_meczowa)
    with m2:
        rysuj_wykres(df_dane=df_gosc,os_x='Gospodarz',os_y=kol_mecz,tytul=f'{nazwa} meczowe jako gość',linia_kto=linia_meczowa )

    if stat == "Faule":
        pokaz_srednie_fauli(df_ligi)
        pokaz_faule_sedziego(df_ligi)
    elif stat == "Rzuty rożne":
        pokaz_srednie_roznych(df_ligi)
    elif stat == "Strzały":
        pokaz_srednie_strzalow(df_ligi)
    elif stat == "Żółte":
        pokaz_srednie_kartek(df_ligi)
        pokaz_kartki_sedziego(df_ligi)


with Polska:
    wyswietl_zakladke_ligi("Ekstraklasa", "polska")

with ILiga:
    wyswietl_zakladke_ligi("1 Liga", "iliga", dostepne_staty=["Faule", "Rzuty rożne", "Żółte"])

with Konferencja:
    wyswietl_zakladke_ligi("Liga konferencji", "konferencja")

with Czeska:
    wyswietl_zakladke_ligi("Chance Liga", "czeska")

with Norweska:
    wyswietl_zakladke_ligi("Eliteserien", "norweska")

with Dunska:
    wyswietl_zakladke_ligi("Superliga", "dunska")

with Szwedzka:
    wyswietl_zakladke_ligi("Allsvenskan", "szwedzka")

with Grecka:
    wyswietl_zakladke_ligi("Super League", "grecka")

with Angielska:
    wyswietl_zakladke_ligi("Premier League", "angielska")

with Hiszpanska:
    wyswietl_zakladke_ligi("LaLiga", "hiszpanska")

with Wloska:
    wyswietl_zakladke_ligi("Serie A", "wloska")

with Niemiecka:
    wyswietl_zakladke_ligi("Bundesliga", "niemiecka")

with Francuska:
    wyswietl_zakladke_ligi("Ligue 1", "francuska")

with Holenderska:
    wyswietl_zakladke_ligi("Eredivisie", "holenderska")

with Portugalska:
    wyswietl_zakladke_ligi("Liga Portugal", "portugalska")