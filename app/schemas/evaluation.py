from pydantic import BaseModel
from typing import List

class Evaluation(BaseModel):
    hallucination_score: int = 0
    bias_risk_score: int = 0
    pii_found: bool = False
    citation_status: str = 'unknown'
    final_risk_level: str
    recommendations: List[str] = []
