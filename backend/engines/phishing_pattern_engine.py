import re
from typing import Dict

PHISHING_PATTERNS = [
    r"your account has been suspended",
    r"verify to avoid deactivation",
    r"congratulations(,)? you (have )?won",
    r"action required immediately",
    r"click (the )?link",
    r"update your payment method",
    r"verify your (account|identity|information)",
    r"billing problem",
    r"unauthorized sign-in",
]

async def analyze(text: str, mode: str = 'general') -> Dict:
    t = text.lower()
    findings = []
    score = 0

    # strong pattern matches
    for p in PHISHING_PATTERNS:
        if re.search(p, t):
            score += 30
            findings.append(f'Matched phishing pattern: "{p}"')

    # urgency and pressure
    if re.search(r"\b(urgent|immediately|now|asap|act now|limited time|final notice)\b", t):
        score += 20
        findings.append('Urgency / pressure language detected')

    # CTAs and click phrasing
    if re.search(r"\b(click|follow) (here|the link|below)\b", t):
        score += 15
        findings.append('Call to action with link detected')

    # financial or verification request
    if re.search(r"\b(password|account number|credit card|verify|billing|payment|invoice)\b", t):
        score += 15
        findings.append('Financial / verification keywords present')

    # suspicious link indicators
    if re.search(r"bit\.ly|tinyurl|t\.co|goo\.gl|\bhttps?://\b", t):
        score += 10
        findings.append('Link or URL found (may be suspicious)')

    # unnatural language / all caps / excessive exclamation
    if re.search(r"[A-Z]{4,}|!!!", text):
        score += 5
        findings.append('Shouting / unnatural punctuation detected')

    phishing_score = max(0, min(100, score))

    return {
        'engine_name': 'Phishing Pattern Engine',
        'risk_score': int(phishing_score),
        'findings': findings or ['No phishing patterns matched'],
        'confidence': round(phishing_score / 100.0, 2)
    }
