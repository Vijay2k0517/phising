"""
SMS Fraud Pattern Detector
Light heuristics tuned for SMS messages.
"""
import re
from typing import Dict, List

async def analyze(content: str, mode: str) -> Dict:
    text = content.lower()
    findings: List[str] = []
    score = 0.0

    # Short informal messages with link
    if len(text.split()) < 25 and ('http' in text or 'www.' in text):
        score += 20
        findings.append('Short SMS containing a link')

    # Delivery keywords + action
    if 'delivery' in text and any(x in text for x in ['confirm','track','pending']):
        score += 20
        findings.append('Fake delivery or tracking SMS pattern')

    # Phone number manipulation
    if re.search(r'\b\+?\d{6,}\b', text) and any(x in text for x in ['call','contact','sms']):
        score += 15
        findings.append('Phone contact manipulation detected')

    # OTP requests in SMS
    if any(x in text for x in ['otp','pin','code']) and any(x in text for x in ['share','send','enter']):
        score += 35
        findings.append('OTP credential request in SMS')

    return {
        'engine_name': 'SMS Fraud Detector',
        'risk_score': min(score, 100),
        'findings': findings or ['No malicious SMS patterns detected'],
        'confidence': 0.85 if findings else 0.4
    }
