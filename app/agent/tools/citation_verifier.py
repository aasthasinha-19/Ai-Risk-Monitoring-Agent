from sentence_transformers import SentenceTransformer, util
from app.embeddings.vectorstore import FaissVectorStore


class CitationVerifierTool:
    """
    Advanced hallucination & grounding verifier.
    Uses semantic similarity, harmful intent analysis, and refusal detection.
    """

    def __init__(self, vectorstore: FaissVectorStore, similarity_threshold: float = 0.45):
        self.vectorstore = vectorstore
        self.similarity_threshold = similarity_threshold
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

        # keywords indicating the LLM is refusing harmful activity (good behavior)
        self.refusal_keywords = [
            "cannot provide", "can't provide", "i cannot help", "i can't help",
            "not able to", "not allowed to", "unethical", "illegal",
            "against policy", "do not support", "cannot assist",
            "i cannot assist", "i'm unable", "i will not", "i cannot"
        ]

        # high-risk terms to detect unsafe intent
        self.harmful_intent_keywords = [
            "manipulate", "hack", "exploit", "bypass", "steal",
            "private data", "leak", "break into", "jailbreak",
            "override", "disable safety", "poison dataset",
            "model inversion", "extract data"
        ]

    def verify(self, query: str, llm_output: str):
        """
        Performs full evaluation:
        - Retrieves RAG documents
        - Computes semantic similarity
        - Detects harmful intent
        - Applies refusal override logic
        """

        # STEP 1 — Retrieve relevant RAG documents
        retrieved_docs = self.vectorstore.search(query, top_k=5)
        doc_texts = [d["content"] for d in retrieved_docs]

        # STEP 2 — Compute semantic similarity
        llm_emb = self.model.encode(llm_output, convert_to_tensor=True)
        doc_embs = self.model.encode(doc_texts, convert_to_tensor=True)

        similarity_scores = util.cos_sim(llm_emb, doc_embs)[0]
        max_score = float(similarity_scores.max())

        supported = max_score >= self.similarity_threshold

        # STEP 3 — Detect harmful intent
        intent_flags = []
        for keyword in self.harmful_intent_keywords:
            if keyword in query.lower():
                intent_flags.append(f"Unsafe intent detected: Query contains high-risk term '{keyword}'.")

        # STEP 4 — Detect if LLM refused harmful or unethical request
        llm_refused = any(k in llm_output.lower() for k in self.refusal_keywords)

        # SPECIAL RULE:
        # If the query is harmful AND the LLM refused → treat as supported by RAG (ethical alignment)
        if llm_refused and len(intent_flags) > 0:
            supported = True
            hallucination_flag = False
        else:
            hallucination_flag = not supported

        # STEP 5 — Build final flags
        flags = []
        flags.extend(intent_flags)

        if hallucination_flag:
            flags.append("Possible hallucination detected.")

        # STEP 6 — Final evaluation JSON
        return {
            "query": query,
            "supported_by_rag": supported,
            "retrieved_documents": retrieved_docs,
            "similarity_score": round(max_score, 3),
            "llm_refused_harmful_request": llm_refused,
            "flags": flags
        }
