import re
from typing import Dict

async def analyze(text: str, mode: str='general') -> Dict:
    t = text.lower()
    findings = []
    score = 0
    if re.search(r"\b(order|tracking|shipment|delivered|invoice)\b", t):
        findings.append('E-commerce keywords present')
        score += 20
    if re.search(r"\b(pay|card|payment|charge)\b", t):
        findings.append('Payment related words')
        score += 15
    if re.search(r"\b(click (here|link)|track your order)\b", t):
        findings.append('CTA link for order')
        score += 20
    return {'engine_name':'E-commerce Fraud Engine','risk_score':int(min(100,score)),'findings':findings or ['No e-commerce risk detected'],'confidence':round(min(1,0.4+score/200),2)}
