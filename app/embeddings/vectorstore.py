import faiss
import json
import numpy as np
import os
from sentence_transformers import SentenceTransformer

FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "./faiss_index.faiss")
DOC_STORE_PATH = os.getenv("DOC_STORE_PATH", "./doc_store.json")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


class FaissVectorStore:
    def __init__(self):
        self.model = SentenceTransformer(EMBEDDING_MODEL)

        # Load FAISS index
        if os.path.exists(FAISS_INDEX_PATH):
            self.index = faiss.read_index(FAISS_INDEX_PATH)
        else:
            dim = 384  # MiniLM embedding size
            self.index = faiss.IndexFlatL2(dim)

        # Load document metadata
        if os.path.exists(DOC_STORE_PATH):
            with open(DOC_STORE_PATH, "r", encoding="utf-8") as f:
                self.doc_store = json.load(f)
        else:
            self.doc_store = []

    # -------------------------------------------------------
    # Add a SINGLE document
    # -------------------------------------------------------
    def add_document(self, content: str, metadata=None):
        if metadata is None:
            metadata = {}

        embedding = self.model.encode([content]).astype(np.float32)

        # Add embedding to FAISS
        self.index.add(embedding)

        # Add metadata
        entry = {"content": content}
        entry.update(metadata)
        self.doc_store.append(entry)

        # Save everything
        self._save()

    # -------------------------------------------------------
    # Add MULTIPLE documents
    # -------------------------------------------------------
    def add_documents(self, documents):
        texts = [doc["content"] for doc in documents]
        embeddings = self.model.encode(texts).astype(np.float32)

        # Add to FAISS
        self.index.add(embeddings)

        # Update doc store
        self.doc_store.extend(documents)

        # Save everything
        self._save()

    # -------------------------------------------------------
    # Save FAISS + Doc Store
    # -------------------------------------------------------
    def _save(self):
        faiss.write_index(self.index, FAISS_INDEX_PATH)
        with open(DOC_STORE_PATH, "w", encoding="utf-8") as f:
            json.dump(self.doc_store, f, indent=2)

    # -------------------------------------------------------
    # Search
    # -------------------------------------------------------
    def search(self, query: str, top_k: int = 5):
        if len(self.doc_store) == 0:
            return []

        q_emb = self.model.encode([query]).astype(np.float32)

        distances, indices = self.index.search(q_emb, top_k)

        results = []
        for idx in indices[0]:
            if 0 <= idx < len(self.doc_store):
                results.append(self.doc_store[idx])

        return results
