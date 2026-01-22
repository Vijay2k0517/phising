import re
from typing import Dict

PATTERNS = {
    'delivery': [r"\b(delivery|shipment|order|tracking)\b"],
    'payment': [r"\b(payment|invoice|billing|update payment)\b"],
    'bureaucracy': [r"\b(donor|government|notice|claim|tax)\b"],
    'impersonation': [r"\b(official|support|admin|security team)\b"],
}

async def analyze(text: str, mode: str = 'general') -> Dict:
    t = text.lower()
    findings = []
    score = 0
    matched = []
    for cls, patterns in PATTERNS.items():
        for p in patterns:
            if re.search(p, t):
                findings.append(f"Matches {cls} pattern")
                matched.append(cls)
                score += 20
    return {
        'engine_name': 'Social Engineering Classifier',
        'risk_score': int(max(0, min(100, score))),
        'findings': findings or ['No social-engineering patterns detected'],
        'matched_classes': matched,
        'confidence': round(min(1.0, 0.5 + score / 200.0), 2)
    }
