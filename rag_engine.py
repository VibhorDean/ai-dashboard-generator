import os
import chromadb
from sentence_transformers import SentenceTransformer

KB_FOLDER = "knowledge_base"
DB_FOLDER = "rag_db"

model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path=DB_FOLDER)

collection = client.get_or_create_collection(
    name="dashboard_knowledge"
)


def build_rag_index():
    documents = []
    ids = []

    for filename in os.listdir(KB_FOLDER):
        if filename.endswith(".txt"):
            path = os.path.join(KB_FOLDER, filename)

            with open(path, "r", encoding="utf-8") as file:
                text = file.read()

            documents.append(text)
            ids.append(filename)

    embeddings = model.encode(documents).tolist()

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings
    )

    print("RAG index built successfully")


def retrieve_knowledge(query, top_k=2):
    query_embedding = model.encode([query]).tolist()[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )

    docs = results["documents"][0]

    return "\n\n".join(docs)