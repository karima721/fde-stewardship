import chromadb
from chromadb.utils import embedding_functions
import anthropic
from dotenv import load_dotenv

load_dotenv()

import os
print("Clé détectée :", os.environ.get("ANTHROPIC_API_KEY"))

# --- Partie 1 : reconnecter la base vectorielle du jour 2 ---
client_db = chromadb.PersistentClient(path="./ma_base_vectorielle")

fonction_embedding = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = client_db.get_or_create_collection(
    name="documents_gouvernance",
    embedding_function=fonction_embedding
)

# --- Partie 2 : le client Claude ---
client_claude = anthropic.Anthropic()


def repondre_avec_rag(question, nombre_documents=2):
    """
    Cette fonction fait tout le travail du RAG :
    1. Cherche les documents pertinents dans la base vectorielle
    2. Les insère dans un prompt
    3. Envoie ce prompt à Claude
    4. Retourne la réponse
    """
    
    # Étape 1 — recherche dans la base vectorielle (ce que tu as fait au jour 2)
    resultats = collection.query(
        query_texts=[question],
        n_results=nombre_documents
    )
    
    documents_trouves = resultats["documents"][0]
    ids_documents = resultats["ids"][0]
    
    # Étape 2 — on assemble les documents trouvés en un seul bloc de texte
    contexte = ""
    for i, doc in enumerate(documents_trouves):
        contexte += f"--- Extrait du document '{ids_documents[i]}' ---\n{doc}\n\n"
    
    # Étape 3 — on construit le prompt avec le contexte + la question
    prompt = f"""Voici des extraits de documents internes sur la gouvernance de données :

{contexte}

En te basant UNIQUEMENT sur ces extraits, réponds à la question suivante de façon claire et concise.
Si les extraits ne contiennent pas l'information demandée, dis-le clairement plutôt que d'inventer une réponse.

Question : {question}
"""
    
    # Étape 4 — appel à Claude
    message = client_claude.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return message.content[0].text, ids_documents


# --- Test du pipeline complet ---
question = "Quelles sont les obligations concernant les données de santé ?"

reponse, sources = repondre_avec_rag(question)

print(f"Question : {question}\n")
print(f"Réponse de Claude :\n{reponse}\n")
print(f"Sources utilisées : {', '.join(sources)}")