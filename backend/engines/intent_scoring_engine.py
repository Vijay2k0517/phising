import re
from typing import Dict

INTENTS = {
    'helpful': r"\b(help|assist|please help|support)\b",
    'urgent': r"\b(urgent|immediately|asap|now|act now)\b",
    'manipulative': r"\b(verify|update|confirm|click|provide)\b",
    'aggressive': r"\b(you must|you are required|final notice)\b",
}

async def analyze(text: str, mode: str='general') -> Dict:
    t = text.lower()
    findings = []
    scores = {}
    for name, pat in INTENTS.items():
        if re.search(pat, t):
            scores[name] = 1
            findings.append(f'{name} intent detected')
        else:
            scores[name] = 0
    # manipulative + urgent -> higher risk
    risk = 0
    if scores.get('manipulative') and scores.get('urgent'):
        risk += 40
    if scores.get('aggressive'):
        risk += 20
    return {'engine_name':'Intent Scoring Engine','risk_score':int(min(100,risk)),'findings':findings or ['No clear intent'],'intent_scores':scores,'confidence':0.6}
