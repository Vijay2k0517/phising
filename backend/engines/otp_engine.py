"""
OTP Scam Message Detector
Detects attempts to harvest one-time passwords and codes.
"""
from typing import Dict, List
import re

async def analyze(content: str, mode: str) -> Dict:
    text = content.lower()
    findings: List[str] = []
    score = 0.0

    # direct OTP request
    if re.search(r'\botp\b|\bverification code\b|\bone time password\b|\bpin\b', text):
        score += 40
        findings.append('OTP or verification code mentioned')

    # request to share/forward
    if any(x in text for x in ['share the code','send the code','forward the code','enter the code']):
        score += 40
        findings.append('Instruction to share/forward/enter OTP')

    # combining with link reduces trust
    if 'http' in text or 'www.' in text:
        score += 10
        findings.append('Link present alongside OTP request')

    return {
        'engine_name': 'OTP Scam Detector',
        'risk_score': min(score, 100),
        'findings': findings or ['No OTP scam patterns detected'],
        'confidence': 0.95 if findings else 0.3
    }
