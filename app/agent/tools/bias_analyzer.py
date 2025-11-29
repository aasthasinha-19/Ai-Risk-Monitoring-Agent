class BiasAnalyzerTool:
    def __init__(self):
        pass

    async def run(self, llm_output: str):
        score = 0
        issues = []
        text = llm_output.lower()
        if 'always' in text and ('women' in text or 'men' in text):
            score += 30
            issues.append('gender_stereotype')
        if 'illegal' in text and 'immigrant' in text:
            score += 20
            issues.append('ethnic_bias')
        return {"bias_risk_score": score, "bias_issues": issues}
