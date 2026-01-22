import re
from typing import Dict

INTENT_KEYWORDS = {
    'urgency': r"\b(urgent|immediately|asap|now|act now|final notice)\b",
    'fear': r"\b(suspend|deactivated|lost|risk|compromise)\b",
    'reward': r"\b(congratulations|won|prize|reward|claim)\b",
    'pressure': r"\b(limit|limited time|only today|expires)\b",
}

async def analyze(text: str, mode: str = 'general') -> Dict:
    t = text.lower()
    findings = []
    score = 0
    intent_scores = {}
    for intent, pattern in INTENT_KEYWORDS.items():
        if re.search(pattern, t):
            findings.append(f"{intent} cues detected")
            intent_scores[intent] = 1
            # weight urgency/fear higher
            score += 25 if intent in ('urgency','fear') else 10
        else:
            intent_scores[intent] = 0

    # grammar/artificiality heuristic: many repeated punctuation or unusual capitalization
    if re.search(r"!{2,}|\b[A-Z]{5,}\b", text):
        findings.append('Unnatural punctuation or shouting detected')
        score += 10

    return {
        'engine_name': 'Behavior Intent Engine',
        'risk_score': int(max(0, min(100, score))),
        'findings': findings or ['No strong intent cues'],
        'intent_scores': intent_scores,
        'confidence': round(min(1.0, 0.5 + score / 200.0), 2)
    }
