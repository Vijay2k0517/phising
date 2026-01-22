"""
Financial Fraud Keywords Detector
Detects money requests, payment traps, and crypto lure language.
"""
from typing import Dict, List

MONEY_KEYWORDS = ['pay','payment','transfer','fee','wire','invoice','bank','account number','upi','bitcoin','crypto','wallet']

async def analyze(content: str, mode: str) -> Dict:
    text = content.lower()
    findings: List[str] = []
    score = 0.0

    hits = [k for k in MONEY_KEYWORDS if k in text]
    if hits:
        # base impact per hit
        score += min(10 * len(hits), 60)
        findings.append(f'Financial keywords detected: {hits}')

    # Payment urgency
    if any(x in text for x in ['immediately pay','pay now','complete payment','transfer now']):
        score += 20
        findings.append('Immediate payment demanded')

    # Request for specific rails
    if any(x in text for x in ['upi','account number','card number','cvv']):
        score += 25
        findings.append('Sensitive financial detail requested')

    return {
        'engine_name': 'Financial Fraud Detector',
        'risk_score': min(score, 100),
        'findings': findings or ['No financial fraud keywords detected'],
        'confidence': 0.9 if findings else 0.35
    }
