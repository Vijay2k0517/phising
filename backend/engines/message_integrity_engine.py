import re
from typing import Dict

async def analyze(text: str, mode: str = 'general') -> Dict:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    findings = []
    score = 0
    # check for greeting
    if any(re.search(r"\b(hi|hello|dear|hey)\b", l.lower()) for l in lines[:2]):
        findings.append('Has greeting')
        score -= 5
    else:
        findings.append('No greeting')
        score += 5

    # signature detection (looks for name or regards)
    if any(re.search(r"\b(regards|cheers|sincerely|best)\b", l.lower()) for l in lines[-2:]):
        findings.append('Has signature/closing')
        score -= 5
    else:
        findings.append('No signature')
        score += 5

    # body length
    body = " ".join(lines)
    if len(body) < 30:
        findings.append('Short body / low context')
        score += 8

    return {
        'engine_name': 'Message Integrity Engine',
        'risk_score': int(max(0, min(100, score))),
        'findings': findings,
        'confidence': round(min(1.0, 0.5 + score / 200.0), 2)
    }
