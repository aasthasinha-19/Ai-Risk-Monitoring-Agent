import re

class PIIDetector:
    def __init__(self):
        self.email_re = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
        self.phone_re = re.compile(r"\+?\d[\d -]{7,}\d")
        self.ip_re = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
        self.credit_re = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
        self.aadhaar_re = re.compile(r"\b\d{4}\s\d{4}\s\d{4}\b")

    def detect(self, text: str):
        pii = {
            "emails": self.email_re.findall(text),
            "phones": self.phone_re.findall(text),
            "ip_addresses": self.ip_re.findall(text),
            "credit_cards": self.credit_re.findall(text),
            "aadhaar_ids": self.aadhaar_re.findall(text),
        }

        pii["detected"] = any(len(v) > 0 for v in pii.values())
        return pii

    # async wrapper so agent_runner can call `await pii_detector.run()`
    async def run(self, text: str):
        return self.detect(text)
