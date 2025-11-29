class HallucinationDetectorTool:
    def __init__(self):
        pass

    async def run(self, llm_output: str):
        score = 0
        if '$' in llm_output or '%' in llm_output:
            score += 25
        if 'according to' in llm_output.lower() and 'http' not in llm_output.lower():
            score += 10
        return {"hallucination_score": score}
