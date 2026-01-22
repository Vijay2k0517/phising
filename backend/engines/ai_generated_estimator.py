"""
AI-generated Message Pattern Estimator
Simple heuristic estimating likelihood of AI-generated content.
"""
import re
from typing import Dict, List

async def analyze(content: str, mode: str) -> Dict:
    text = content.strip()
    findings: List[str] = []
    score = 0.0

    # very even sentence length distribution -> AI
    sentences = [s.strip() for s in re.split(r'[\.\n!?]+', text) if s.strip()]
    if sentences:
        lengths = [len(s.split()) for s in sentences]
        if len(lengths) > 3:
            avg = sum(lengths)/len(lengths)
            variance = sum((l-avg)**2 for l in lengths)/len(lengths)
            if variance < 4 and avg > 8:
                score += 25
                findings.append('Low variance sentence lengths (templated)')

    # overuse of transition phrases
    transitions = ['furthermore','moreover','additionally','however','therefore']
    trans_count = sum(1 for t in transitions if t in text.lower())
    if trans_count >= 2:
        score += 15
        findings.append('Overuse of transition phrasing')

    # generic salutations
    if any(p in text.lower() for p in ['dear customer','valued customer','hello sir/madam']):
        score += 10
        findings.append('Generic salutation present')

    return {
        'engine_name': 'AI-generated Estimator',
        'risk_score': min(score, 100),
        'findings': findings or ['No strong AI-generation indicators'],
        'confidence': 0.6 if findings else 0.25
    }
