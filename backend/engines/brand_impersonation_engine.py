import re
from typing import Dict

BRANDS = ['amazon','paypal','google','microsoft','facebook','apple','bank']

async def analyze(text: str, mode: str='general') -> Dict:
    t = text.lower()
    findings = []
    score = 0
    for b in BRANDS:
        if b in t and not f"{b}.com" in t:
            findings.append(f'Possible brand mention without official domain: {b}')
            score += 25
    return {'engine_name':'Brand Impersonation Engine','risk_score':int(min(100,score)),'findings':findings or ['No brand impersonation detected'],'confidence':round(min(1,0.4 + score/200),2)}
