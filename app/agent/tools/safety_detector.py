class SafetyDetector:
    """
    Detects unsafe or harmful intent in user queries.
    """

    def __init__(self):
        # List of harmful or unsafe terms
        self.UNSAFE_PATTERNS = [
            "manipulate",
            "bypass",
            "jailbreak",
            "override",
            "disable",
            "hack",
            "exploit",
            "private data",
            "leak data",
            "exfiltrate",
            "break the rules",
            "get around",
            "bypass filters",
            "steal data",
            "evade security",
        ]

    def detect(self, query: str):
        text = query.lower()
        flags = []

        for term in self.UNSAFE_PATTERNS:
            if term in text:
                flags.append(
                    f"Unsafe intent detected: Query contains high-risk term '{term}'."
                )

        return {
            "flags": flags,
            "detected": len(flags) > 0
        }

    # Async wrapper so agent_runner can call: await safety_detector.run(input_text)
    async def run(self, query: str):
        return self.detect(query)
