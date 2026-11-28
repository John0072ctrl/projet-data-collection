import streamlit as st
import pandas as pd

KOBO_URL = "https://ee.kobotoolbox.org/x/wZ5Swgxv"
GOOGLE_FORMS_URL = "https://docs.google.com/forms/d/e/1FAIpQLSc5BoPKd5S6NvLlpeSjSUMiaHwu-kunlsImvuhoq9ohJa0oLw/viewform?usp=header"

MOIS = ["janvier", "fevrier", "mars", "avril", "mai", "novembre", "decembre"]
MOIS_NUM = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5,
            "novembre": 11, "decembre": 12}


st.markdown("<h1 style='text-align: center; color: black;'>MY DATA APP</h1>", unsafe_allow_html=True)

st.markdown("""
Cette application permet de télécharger et de visualiser des données collectées par web scraping
* **Bibliothèques Python :** pandas, streamlit
* **Sources de données :** [Books to Scrape](https://books.toscrape.com/), [Gaaraas](https://www.gaaraas.com/), [Dakar-Auto](https://dakar-auto.com/) et les bulletins climatologiques (PDF).
""")


# Fonction pour lire un fichier CSV
def lire(chemin):
    try:
        return pd.read_csv(chemin)
    except FileNotFoundError:
        st.error("Fichier introuvable : " + chemin + " (vérifie le dossier du projet)")
        st.stop()


# Fonction de loading des données
def load_(dataframe, title, key, nom_fichier):
    st.markdown("""
    <style>
    div.stButton {text-align:center}
    </style>""", unsafe_allow_html=True)

    if st.button(title, key):
        st.subheader('Dimensions des données')
        st.write('Dimensions : ' + str(dataframe.shape[0]) + ' lignes et ' + str(dataframe.shape[1]) + ' colonnes.')
        st.dataframe(dataframe)

    st.download_button("Télécharger : " + nom_fichier, dataframe.to_csv(index=False).encode("utf-8-sig"),
                       file_name=nom_fichier, mime="text/csv", key="dl" + key)


def nombre(valeur, decimales=0):
    """Affiche un nombre avec des espaces, ou 'n/a' s'il est manquant."""
    if pd.isna(valeur):
        return "n/a"
    return f"{valeur:,.{decimales}f}".replace(",", " ")


# définir quelques styles liés aux box
st.markdown('''<style> .stButton>button {
    font-size: 12px;
    height: 3em;
    width: 25em;
}</style>''', unsafe_allow_html=True)


# Menu
option = st.sidebar.selectbox("Options", [
    "1. Données Web Scraper (brutes)",
    "2. Données nettoyées (Selenium)",
    "3. Dashboard",
    "4. Formulaires d'évaluation",
])


# ---------------------------------------------------------------
# Option 1 : données brutes issues de Web Scraper (non nettoyées)
# ---------------------------------------------------------------
if option == "1. Données Web Scraper (brutes)":
    st.header("Données brutes issues de Web Scraper")
    load_(lire("no-coding/books_brut.csv"), "Books to Scrape (brut)", "b1", "books_brut.csv")
    load_(lire("no-coding/gaaraas_brut.csv"), "Gaaraas (brut)", "b2", "gaaraas_brut.csv")
    load_(lire("no-coding/motos_brut.csv"), "Dakar-Auto motos et scooters (brut)", "b3", "motos_brut.csv")


# ---------------------------------------------------------------
# Option 2 : données nettoyées issues du scraping Selenium
# ---------------------------------------------------------------
elif option == "2. Données nettoyées (Selenium)":
    st.header("Données nettoyées issues du scraping Selenium")
    load_(lire("coding/books_propre.csv"), "Books to Scrape", "1", "books_propre.csv")
    load_(lire("coding/gaaraas_propre.csv"), "Gaaraas (voitures)", "2", "gaaraas_propre.csv")
    load_(lire("coding/motos_propre.csv"), "Dakar-Auto (motos et scooters)", "3", "motos_propre.csv")

    # Bulletins : un seul tableau, 2020 et 2021 concaténés
    load_(lire("coding/bulletins_propre.csv"), "Bulletins climatologiques (2020-2021)", "4", "bulletins_propre.csv")


# ---------------------------------------------------------------
# Option 3 : dashboard, une source par onglet (indépendants)
# ---------------------------------------------------------------
elif option == "3. Dashboard":
    st.header("Dashboard des données nettoyées")
    onglet1, onglet2, onglet3, onglet4 = st.tabs(["Books to Scrape", "Gaaraas", "Motos et scooters", "Bulletins climatologiques"])

    # ---------- Books ----------
    with onglet1:
        df = lire("coding/books_propre.csv")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Livres", nombre(len(df)))
        c2.metric("Prix moyen (£)", nombre(df["prix"].mean(), 2))
        c3.metric("Note moyenne (sur 5)", nombre(df["note"].mean(), 2))
        c4.metric("Catégories", nombre(df["categorie"].nunique()))

        g1, g2 = st.columns(2)
        g1.subheader("Répartition des notes")
        g1.bar_chart(df["note"].value_counts().sort_index())
        g2.subheader("Disponibilité")
        g2.bar_chart(df["disponibilite"].value_counts())

        g3, g4 = st.columns(2)
        g3.subheader("10 catégories les plus fournies")
        g3.bar_chart(df["categorie"].value_counts().head(10))
        g4.subheader("Prix moyen des 10 catégories les plus chères (£)")
        g4.bar_chart(df.groupby("categorie")["prix"].mean().sort_values(ascending=False).head(10))

    # ---------- Gaaraas ----------
    with onglet2:
        df = lire("coding/gaaraas_propre.csv")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Annonces", nombre(len(df)))
        c2.metric("Prix médian (CFA)", nombre(df["prix"].median()))
        c3.metric("Kilométrage médian (km)", nombre(df["kilometrage"].median()))
        c4.metric("Prix non communiqué", f"{df['prix'].isnull().mean() * 100:.0f} %")

        g1, g2 = st.columns(2)
        g1.subheader("10 marques les plus présentes")
        g1.bar_chart(df["marque"].value_counts().head(10))
        g2.subheader("Boîte de vitesses")
        g2.bar_chart(df["boite_vitesse"].value_counts())

        g3, g4 = st.columns(2)
        g3.subheader("Annonces par année du véhicule")
        g3.bar_chart(df["annee"].value_counts().sort_index())
        g4.subheader("Annonces par région")
        g4.bar_chart(df["region_vente"].value_counts().head(10))

        st.subheader("Prix médian par marque (CFA, 10 marques les plus présentes)")
        top = df["marque"].value_counts().head(10).index
        st.bar_chart(df[df["marque"].isin(top)].groupby("marque")["prix"].median())

    # ---------- Motos ----------
    with onglet3:
        df = lire("coding/motos_propre.csv")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Annonces", nombre(len(df)))
        c2.metric("Prix médian (CFA)", nombre(df["prix"].median()))
        c3.metric("Kilométrage médian (km)", nombre(df["kilometrage"].median()))
        c4.metric("Kilométrage manquant", f"{df['kilometrage'].isnull().mean() * 100:.0f} %")

        g1, g2 = st.columns(2)
        g1.subheader("10 marques les plus présentes")
        g1.bar_chart(df["marque"].value_counts().head(10))
        g2.subheader("Annonces par année du véhicule")
        g2.bar_chart(df["annee"].value_counts().sort_index())

        g3, g4 = st.columns(2)
        top = df["marque"].value_counts().head(10).index
        g3.subheader("Prix médian par marque (CFA)")
        g3.bar_chart(df[df["marque"].isin(top)].groupby("marque")["prix"].median())
        g4.subheader("Annonces par région")
        g4.bar_chart(df["region"].value_counts().head(10))

    # ---------- Bulletins : un seul tableau (2020 et 2021 concaténés) ----------
    with onglet4:
        df = lire("coding/bulletins_propre.csv")
        variables = ["tmax_maxmax", "tmax_minmax", "tmin_maxmin", "tmin_minmin"]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Observations", nombre(len(df)))
        c2.metric("Stations", nombre(df["station"].nunique()))
        c3.metric("Mois couverts", nombre(len(df.groupby(["annee", "mois"]))))
        c4.metric("Valeurs manquantes", nombre(df[variables].isnull().sum().sum()))

        g1, g2 = st.columns(2)
        g1.subheader("Températures maximales moyennes par station (°C)")
        g1.bar_chart(df.groupby("station")[["tmax_maxmax", "tmax_minmax"]].mean())
        g2.subheader("Températures minimales moyennes par station (°C)")
        g2.bar_chart(df.groupby("station")[["tmin_maxmin", "tmin_minmin"]].mean())

        st.subheader("Évolution mensuelle des températures moyennes (°C)")
        evo = df.groupby(["annee", "mois"])[variables].mean().reset_index()
        evo["periode"] = evo["annee"].astype(int).astype(str) + "-" + evo["mois"].map(MOIS_NUM).astype(int).map("{:02d}".format)
        st.line_chart(evo.sort_values("periode").set_index("periode")[variables])

        st.subheader("Statistiques descriptives")
        st.dataframe(df[variables].describe())


# ---------------------------------------------------------------
# Option 4 : formulaires d'évaluation
# ---------------------------------------------------------------
elif option == "4. Formulaires d'évaluation":
    st.header("Évaluer l'application")
    st.write("Merci de donner votre avis sur l'application, via l'un des deux formulaires.")
    col1, col2 = st.columns(2)
    col1.link_button("Formulaire Kobo", KOBO_URL)
    col2.link_button("Formulaire Google Forms", GOOGLE_FORMS_URL)
