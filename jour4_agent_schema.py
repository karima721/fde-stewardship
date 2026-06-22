import anthropic
import json
import csv
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()


def analyser_colonne(nom_colonne, exemple_valeur):
    """
    Reprend exactement la logique du jour 1, mais comme fonction réutilisable.
    On l'appellera une fois par colonne.
    """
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
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    texte_reponse = message.content[0].text

    try:
        return json.loads(texte_reponse)
    except json.JSONDecodeError:
        return {"nom_colonne": nom_colonne, "erreur": "réponse non parsable"}


def analyser_schema_complet(chemin_csv):
    """
    Lit le fichier CSV contenant le schéma, et appelle analyser_colonne()
    pour chaque ligne. C'est la boucle qui fait le travail d'un vrai agent.
    """
    resultats = []

    with open(chemin_csv, "r", encoding="utf-8") as f:
        lecteur = csv.DictReader(f)
        for ligne in lecteur:
            nom_colonne = ligne["nom_colonne"]
            exemple_valeur = ligne["exemple_valeur"]

            print(f"Analyse de : {nom_colonne}...")
            resultat = analyser_colonne(nom_colonne, exemple_valeur)
            resultats.append(resultat)

    return resultats


# --- Exécution ---
resultats = analyser_schema_complet("schema_patients.csv")

print("\n" + "=" * 60)
print("RAPPORT DE GOUVERNANCE — SCHÉMA ANALYSÉ")
print("=" * 60)

nb_pii = sum(1 for r in resultats if r.get("est_pii") == True)
print(f"\nTotal colonnes analysées : {len(resultats)}")
print(f"Colonnes contenant des PII : {nb_pii}\n")

for r in resultats:
    print(json.dumps(r, ensure_ascii=False, indent=2))
    print("-" * 40)

# Sauvegarde du rapport complet dans un fichier JSON
with open("rapport_gouvernance.json", "w", encoding="utf-8") as f:
    json.dump(resultats, f, ensure_ascii=False, indent=2)

print("\n✓ Rapport sauvegardé dans rapport_gouvernance.json")