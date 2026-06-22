import chromadb
from chromadb.utils import embedding_functions
import os

# On crée une base de données vectorielle locale (stockée sur ton disque)
client_db = chromadb.PersistentClient(path="./ma_base_vectorielle")

# La fonction qui transforme du texte en vecteurs (la "traduction" en sens)
fonction_embedding = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

# On crée (ou récupère si elle existe déjà) une "collection" — comme une table
collection = client_db.get_or_create_collection(
    name="documents_gouvernance",
    embedding_function=fonction_embedding
)

# On lit tous les fichiers .txt du dossier documents/ et on les ajoute à la base
dossier_documents = "./documents"
fichiers = [f for f in os.listdir(dossier_documents) if f.endswith(".txt")]

for fichier in fichiers:
    chemin_complet = os.path.join(dossier_documents, fichier)
    with open(chemin_complet, "r", encoding="utf-8") as f:
        contenu = f.read()
    
    # On ajoute le document à la collection
    # Chaque document a besoin d'un identifiant unique (ici, le nom du fichier)
    collection.add(
        documents=[contenu],
        ids=[fichier]
    )
    print(f"✓ Document ajouté : {fichier}")

print(f"\nTotal de documents dans la base : {collection.count()}")

# Maintenant on teste : on pose une question et on cherche les documents pertinents
question = "Quelles sont les règles concernant les données personnelles ?"

resultats = collection.query(
    query_texts=[question],
    n_results=2  # on veut les 2 documents les plus pertinents
)

print(f"\nQuestion posée : {question}")
print("\nDocuments les plus pertinents trouvés :")
for i, doc_id in enumerate(resultats["ids"][0]):
    print(f"\n{i+1}. {doc_id}")
    print(f"   Extrait : {resultats['documents'][0][i][:100]}...")