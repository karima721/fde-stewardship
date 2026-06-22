import streamlit as st
import anthropic
import json
import csv
import io
import pandas as pd
import os

try:
    # En local : lit le .env
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.environ.get("ANTHROPIC_API_KEY")
except Exception:
    api_key = None

# En ligne : lit les secrets Streamlit
if not api_key:
    api_key = st.secrets.get("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=api_key)

CLES_ATTENDUES = {
    "nom_colonne", "description", "type_donnee", "est_pii",
    "niveau_sensibilite", "raison_pii", "regle_qualite"
}


def valider_resultat(resultat):
    cles_manquantes = CLES_ATTENDUES - set(resultat.keys())
    if cles_manquantes:
        resultat["erreur_validation"] = f"Clés manquantes : {cles_manquantes}"
    return resultat


def analyser_colonne(nom_colonne, exemple_valeur):
    prompt = f"""Tu es un expert en gouvernance de données, spécialisé dans le secteur de la santé/assurance maladie.

Analyse cette colonne de base de données et retourne UNIQUEMENT un objet JSON
(sans texte avant ni après, sans balises markdown) avec cette structure exacte :

{{
  "nom_colonne": "{nom_colonne}",
  "description": "ce que contient cette colonne en une phrase",
  "type_donnee": "texte / nombre / date / booléen / identifiant",
  "est_pii": true ou false,
  "niveau_sensibilite": "faible / moyen / élevé",
  "raison_pii": "pourquoi c'est une donnée personnelle, ou null si ce n'est pas le cas",
  "regle_qualite": "une règle de validation simple à appliquer"
}}

Colonne à analyser : "{nom_colonne}"
Exemple de valeur réelle : "{exemple_valeur}"
"""
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )
    texte_reponse = message.content[0].text
    try:
        resultat = json.loads(texte_reponse)
        return valider_resultat(resultat)
    except json.JSONDecodeError:
        return {"nom_colonne": nom_colonne, "erreur": "réponse non parsable"}


# ============ INTERFACE STREAMLIT ============

st.set_page_config(page_title="Agent de stewardship de données", page_icon="🔎")

st.title("Agent de stewardship de données")
st.write("Analyse automatique d'un schéma de table : description, classification PII, règles de qualité.")

fichier_uploade = st.file_uploader(
    "Charge un fichier CSV avec deux colonnes : nom_colonne, exemple_valeur",
    type="csv"
)

if fichier_uploade is not None:
    contenu = fichier_uploade.read().decode("utf-8")
    lecteur = csv.DictReader(io.StringIO(contenu))
    lignes = list(lecteur)

    st.write(f"**{len(lignes)} colonnes détectées.** Clique sur le bouton pour lancer l'analyse.")

    if st.button("Lancer l'analyse"):
        resultats = []
        barre_progression = st.progress(0)

        for i, ligne in enumerate(lignes):
            with st.spinner(f"Analyse de {ligne['nom_colonne']}..."):
                resultat = analyser_colonne(ligne["nom_colonne"], ligne["exemple_valeur"])
                resultats.append(resultat)
            barre_progression.progress((i + 1) / len(lignes))

        st.success("Analyse terminée !")

        nb_pii = sum(1 for r in resultats if r.get("est_pii") == True)
        col1, col2 = st.columns(2)
        col1.metric("Colonnes analysées", len(resultats))
        col2.metric("Colonnes contenant des PII", nb_pii)

        df = pd.DataFrame(resultats)
        st.dataframe(df, use_container_width=True)

        rapport_json = json.dumps(resultats, ensure_ascii=False, indent=2)
        st.download_button(
            label="Télécharger le rapport JSON",
            data=rapport_json,
            file_name="rapport_gouvernance.json",
            mime="application/json"
        )