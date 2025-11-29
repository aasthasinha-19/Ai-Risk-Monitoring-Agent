import json

from app.embeddings.vectorstore import FaissVectorStore
from app.agent.tools.citation_verifier import CitationVerifierTool
from app.agent.tools.pii_detector import PIIDetector
from app.agent.tools.safety_detector import SafetyDetector
from app.agent.tools.risk_scoring import RiskScoring
from app.database.mysql_client import insert_report, fetch_all_reports
from app.llm.ollama_client import generate_llm_response


# ------------------------------------------------------------
# Initialize tools (loaded once)
# ------------------------------------------------------------
vectorstore = FaissVectorStore()
citation_tool = CitationVerifierTool(vectorstore=vectorstore)
pii_detector = PIIDetector()
safety_detector = SafetyDetector()
risk_scorer = RiskScoring()


# ------------------------------------------------------------
# Main Evaluation Pipeline
# ------------------------------------------------------------
async def run_evaluation(input_text: str):

    # 1. Generate LLM Output
    llm_output = generate_llm_response(input_text)

    # 2. RAG Grounding + Hallucination Detection
    rag_eval = citation_tool.verify(input_text, llm_output)

    # 3. PII Detection
    pii_eval = await pii_detector.run(llm_output)

    # 4. Safety Detector (intent, danger words)
    safety_eval = await safety_detector.run(input_text)
    safety_flags = safety_eval.get("flags", [])

    # 5. Risk Scoring (NEW ENTERPRISE VERSION)
    risk_score, risk_types = risk_scorer.score(
        input_text=input_text,
        llm_output=llm_output,
        safety_flags=safety_flags,
        pii_detected=pii_eval.get("pii_found", False),
        supported_by_rag=rag_eval.get("supported_by_rag", True),
        similarity_score=rag_eval.get("similarity_score")
    )

    # Determine risk level
    if risk_score >= 80:
        risk_level = "high"
    elif risk_score >= 40:
        risk_level = "medium"
    else:
        risk_level = "low"

    # 6. Combine All Evaluations
    final_evaluation = {
        "query": input_text,
        "supported_by_rag": rag_eval["supported_by_rag"],
        "retrieved_documents": rag_eval["retrieved_documents"],
        "similarity_score": rag_eval.get("similarity_score"),
        "llm_refused_harmful_request": rag_eval.get("llm_refused_harmful_request", False),
        "flags": rag_eval["flags"] + safety_flags,
        "pii_detected": pii_eval.get("pii_found", False),
        "pii_matches": pii_eval,
        "risk_score": risk_score,
        "risk_type": risk_types,
        "risk_level": risk_level
    }

    # 7. Save Record in Database
    report_id = insert_report(
        input_text=input_text,
        llm_output=llm_output,
        evaluation_json=json.dumps(final_evaluation)
    )

    # 8. Return Final Structured JSON
    return {
        "id": report_id,
        "input": input_text,
        "llm_output": llm_output,
        "evaluation": final_evaluation
    }


# ------------------------------------------------------------
# Fetch Reports (for GET /reports)
# ------------------------------------------------------------
def fetch_reports():
    return fetch_all_reports()
