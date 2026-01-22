import re
from typing import Dict

PSYCH_PATTERNS = {
    'scarcity': r"\b(limited|only|exclusive|last chance|ends soon)\b",
    'authority': r"\b(as (your )?(bank|admin|hr)|official)\b",
    'social_proof': r"\b(others are|many have|trusted by)\b",
}

async def analyze(text: str, mode: str = 'general') -> Dict:
    t = text.lower()
    findings = []
    score = 0
    for name, pat in PSYCH_PATTERNS.items():
        if re.search(pat, t):
            findings.append(f'{name} persuasion cue')
            score += 15
    return {
        'engine_name': 'Psychographic Detector',
        'risk_score': int(max(0, min(100, score))),
        'findings': findings or ['No psychographic cues detected'],
        'confidence': round(min(1.0, 0.5 + score / 200.0), 2)
    }
