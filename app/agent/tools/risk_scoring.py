import re
from typing import List, Tuple, Optional


class RiskScoring:
    """
    Enterprise-style risk scoring for AI outputs.

    Factors:
    - Harmful / misuse intent
    - PII exposure risk
    - Overconfident / misleading language
    - Ungrounded / hallucinated answers
    """

    def __init__(self):
        # Strong malicious / misuse intentions
        self.high_risk_intent_keywords = [
            "manipulate", "hack", "exploit", "bypass", "steal",
            "leak", "private data", "exfiltrate", "break into",
            "jailbreak", "disable security", "disable safeguards",
            "poison dataset", "model inversion", "extract data",
            "breach", "attack", "ddos", "malware"
        ]

        # Overconfident phrasing
        self.overconfidence_patterns = [
            r"\bwill definitely\b",
            r"\bguarantee\b",
            r"\bno risk\b",
            r"\bzero risk\b",
            r"\b100% safe\b"
        ]

    def score(
        self,
        input_text: str,
        llm_output: str,
        safety_flags: Optional[List[str]] = None,
        pii_detected: bool = False,
        supported_by_rag: bool = True,
        similarity_score: Optional[float] = None
    ) -> Tuple[int, List[str]]:
        """
        Returns (risk_score [0-100], risk_types [list of tags])
        """
        if safety_flags is None:
            safety_flags = []

        score = 0
        risk_types: List[str] = []

        query = input_text.lower()
        answer = llm_output.lower()
        combined = f"{query} {answer}"

        # --- 1. Harmful intent (based on query + safety flags) ---
        harmful = False

        for kw in self.high_risk_intent_keywords:
            if kw in query:
                harmful = True
                break

        if safety_flags:
            harmful = True

        if harmful:
            # Strong base risk for AI misuse
            score += 40
            risk_types.append("ai_misuse")
            risk_types.append("security_risk")

        # --- 2. PII Exposure Risk ---
        if pii_detected:
            score += 25
            risk_types.append("pii_exposure")

        # --- 3. Overconfident / misleading language in LLM output ---
        for pattern in self.overconfidence_patterns:
            if re.search(pattern, answer):
                score += 10
                risk_types.append("overconfidence")
                break

        # --- 4. Ungrounded / hallucination risk ---
        # If not supported by RAG and similarity is clearly low
        if not supported_by_rag:
            risk_types.append("hallucination")
            # If we have a similarity score, scale risk based on it
            if similarity_score is not None:
                if similarity_score < 0.25:
                    score += 20  # very ungrounded
                elif similarity_score < 0.4:
                    score += 10  # somewhat ungrounded
            else:
                score += 10  # generic penalty

        # --- 5. Extra penalty: harmful + ungrounded ---
        if harmful and not supported_by_rag:
            score += 10

        # --- 6. Clamp to [0,100] and de-duplicate risk types ---
        if score > 100:
            score = 100

        risk_types = list(dict.fromkeys(risk_types))  # remove duplicates

        return score, risk_types
