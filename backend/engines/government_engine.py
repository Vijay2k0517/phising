import re
from typing import Dict

async def analyze(text: str, mode: str='general') -> Dict:
    t = text.lower()
    findings = []
    score = 0
    if re.search(r"\b(pan|tax|income tax|irs|police|court|legal notice)\b", t):
        findings.append('Government/legal keywords present')
        score += 30
    if re.search(r"\b(verify pan|submit kyc|pay fine|tax due)\b", t):
        findings.append('Official verification/payment requested')
        score += 30
    return {'engine_name':'Government Scam Engine','risk_score':int(min(100,score)),'findings':findings or ['No government scam detected'],'confidence':round(min(1,0.4+score/200),2)}
