import json
from app.embeddings.vectorstore import FaissVectorStore

DOC_STORE_PATH = "doc_store.json"

# Load RAG documents dynamically from doc_store.json
with open(DOC_STORE_PATH, "r", encoding="utf-8") as f:
    docs = json.load(f)

store = FaissVectorStore()

# Reset FAISS + Document Store
store.add_documents(docs)

print(f"Indexed {len(docs)} documents from doc_store.json successfully.")
