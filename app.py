
import streamlit as st
import pandas as pd

from database import (
    ajouter_depense,
    recuperer_depenses,
    supprimer_depense
)

# Familles déjà créées en interne
familles = {
    "Ace/Seb/Arthur/Jeanne": 4,
    "Monique/JY": 2,
    "Béné/Gaël/Garance/Mattéo": 4,
    "JP/Lulu": 2,
    "Youn/Natacha/Lou/Nina": 2,
    "Alan/Julie/Camille/Liam": 3,
    "Christiane/Philipe": 2,
    "Anaïs/Charles/Swann": 2,
    "Quentin/Camille": 2
}

# Titre de l'application
st.title("🎄 Dépenses de Noël")

# --------------------------------
# AJOUTER UNE DÉPENSE
# --------------------------------

st.subheader("Ajouter une dépense")

titre = st.text_input("Intitulé de la dépense")

famille = st.selectbox(
    "Famille ayant payé",
    familles.keys()
)

montant = st.number_input(
    "Montant (€)",
    min_value=0.01,
    step=1.0
)

if st.button("Ajouter la dépense"):

    if titre.strip():

        ajouter_depense(titre, montant, famille)

        st.success("Dépense ajoutée !")
        st.rerun()

    else:
        st.error("Veuillez renseigner un intitulé.")


# --------------------------------
# AFFICHER LES DÉPENSES
# --------------------------------

st.subheader("Liste des dépenses")

# Récupérer les dépenses depuis Supabase
depenses = recuperer_depenses()

# Transformer les données en tableau
donnees = []

for depense in depenses:
    donnees.append({
        "Titre": depense["description"],
        "Famille": depense["famille"],
        "Montant (€)": float(depense["montant"])
    })

# Créer le DataFrame
df = pd.DataFrame(
    donnees,
    columns=["Titre", "Famille", "Montant (€)"]
)

# Afficher le tableau
st.dataframe(df, use_container_width=True)

st.subheader("💸 Qui doit rembourser qui ?")

# 1. Calcul des dépenses payées par chaque famille
depenses_payees = {famille: 0 for famille in familles}

for depense in depenses:
    depenses_payees[depense["famille"]] += float(depense["montant"])

# 2. Calcul de la dépense totale et du nombre de personnes
total_depenses = sum(depenses_payees.values())
total_personnes = sum(familles.values())

# 3. Calcul de la part que doit payer chaque famille
soldes = {}

for famille, nb_personnes in familles.items():
    part_a_payer = total_depenses * nb_personnes / total_personnes

    # Positif : la famille doit recevoir de l'argent
    # Négatif : la famille doit rembourser
    soldes[famille] = round(depenses_payees[famille] - part_a_payer, 2)

# 4. Répartition des remboursements entre les familles
debiteurs = [[f, -s] for f, s in soldes.items() if s < 0]
crediteurs = [[f, s] for f, s in soldes.items() if s > 0]

st.write(f"Total des dépenses : **{total_depenses:.2f} €**")

for debiteur in debiteurs:
    for crediteur in crediteurs:
        montant = min(debiteur[1], crediteur[1])

        if montant > 0:
            st.write(
                f"➡️ **{debiteur[0]}** doit rembourser "
                f"**{montant:.2f} €** à **{crediteur[0]}**"
            )

            debiteur[1] = round(debiteur[1] - montant, 2)
            crediteur[1] = round(crediteur[1] - montant, 2)

# --------------------------------
# SUPPRIMER UNE DÉPENSE
# --------------------------------

st.subheader("Supprimer une dépense")

for depense in depenses:

    col1, col2 = st.columns([4, 1])

    with col1:
        st.write(
            f'{depense["description"]} - '
            f'{float(depense["montant"]):.2f} € - '
            f'{depense["famille"]}'
        )

    with col2:
        if st.button(
            "Supprimer",
            key=f'supprimer_{depense["id"]}'
        ):

            supprimer_depense(depense["id"])

            st.success("Dépense supprimée !")
            st.rerun()
