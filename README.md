# AI Risk Monitoring Agent — FAISS RAG version

This repository is the FAISS-updated version of the AI Compliance & Risk Monitoring Agent. It uses SentenceTransformers (all-MiniLM-L6-v2) for embeddings and FAISS for local vector search — Windows-friendly and lightweight.

## Quick Start (Windows)
1. Install Python 3.10 or 3.11 and create a venv:

```powershell
py -3.10 -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and update values (MYSQL password etc.)
3. Start Ollama and pull model: `ollama serve` and `ollama pull llama3.1`
4. Create MySQL DB and table: `mysql -u root -p < infra/mysql_schema.sql`
5. Add docs (creates FAISS index): `python scripts/add_docs.py`
6. Run backend: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
7. Serve frontend: `cd frontend && python -m http.server 5173`
8. Open `http://localhost:5173` in browser

## Notes
- `scripts/add_docs.py` shows how to add documents to the FAISS store. Replace with your own documents (earnings transcripts, policies).
- FAISS index path and document store are configured via `.env` variables.
- For production, use async DB pooling and a proper web server.
