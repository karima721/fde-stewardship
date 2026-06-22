import anthropic
import json
from dotenv import load_dotenv
load_dotenv()



client = anthropic.Anthropic()

# On demande à Claude d'analyser une colonne de données
# et de répondre en JSON structuré — c'est la base de l'agent
prompt = """Tu es un expert en gouvernance de données.

Analyse cette colonne de base de données et retourne UNIQUEMENT un objet JSON
(sans texte avant ni après, sans balises markdown) avec cette structure exacte :

{
  "nom_colonne": "le nom donné",
  "description": "ce que contient cette colonne en une phrase",
  "type_donnee": "texte / nombre / date / booléen / identifiant",
  "est_pii": true ou false,
  "raison_pii": "pourquoi c'est une donnée personnelle, ou null si ce n'est pas le cas",
  "règle_qualite": "une règle de validation simple à appliquer"
}

Colonne à analyser : "date_naissance_patient"
"""

message = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=500,
    messages=[
        {"role": "user", "content": prompt}
    ]
)

# Extraire le texte de la réponse
texte_reponse = message.content[0].text

# Parser le JSON
try:
    resultat = json.loads(texte_reponse)
    print("✓ Réponse reçue et parsée avec succès\n")
    print(json.dumps(resultat, ensure_ascii=False, indent=2))
except json.JSONDecodeError as e:
    print(f"Erreur de parsing JSON : {e}")
    print("Réponse brute :", texte_reponse)

  