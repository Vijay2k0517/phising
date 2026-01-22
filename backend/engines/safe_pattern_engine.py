import re
from typing import Dict

async def analyze(text: str, mode: str = 'general') -> Dict:
    text_norm = text.lower()
    findings = []
    score = 50  # legitimacy score (higher = more likely human/legit)

    # friendly greetings
    if re.search(r"\b(hi|hello|hey|dear)\b", text_norm):
        score += 10
        findings.append('Contains greeting')

    # name patterns e.g., "John," or "- John"
    if re.search(r"\b[A-Z][a-z]{1,20},?$", text.splitlines()[-1].strip() if text.splitlines() else ''):
        score += 8
        findings.append('Ends with name-like signature')

    # conversational markers
    if re.search(r"\b(thanks|thank you|regards|cheers|sent from my)\b", text_norm):
        score += 8
        findings.append('Conversational closing or thanks present')

    # ongoing conversation markers
    if re.search(r"\b(as discussed|as we talked|following up|per our conversation)\b", text_norm):
        score += 10
        findings.append('Appears to be part of an ongoing conversation')

    # absence of urgency or CTAs reduces risk
    if not re.search(r"\b(urgent|immediately|asap|action required|click (the )?link)\b", text_norm):
        score += 10
        findings.append('No urgency/CTA language detected')

    # absence of financial words
    if not re.search(r"\b(card|account|password|bank|invoice|payment|billing|ssn|security|verify|verify your)\b", text_norm):
        score += 8
        findings.append('No financial / verification keywords found')

    # absence of suspicious links
    if not re.search(r"https?://|bit\.ly|tinyurl|t\.co|goo\.gl", text_norm):
        score += 6
        findings.append('No shortened/suspicious links detected')

    # small penalties for overly short messages that look like broadcast
    if len(text.strip()) < 20:
        score -= 8
        findings.append('Very short message; may be low context')

    # clamp
    legitimacy = max(0, min(100, score))

    return {
        'engine_name': 'Safe Pattern Engine',
        'risk_score': int(max(0, 100 - legitimacy)),
        'legitimacy_score': int(legitimacy),
        'findings': findings or ['No strong safe cues found'],
        'confidence': round(legitimacy / 100.0, 2)
    }
