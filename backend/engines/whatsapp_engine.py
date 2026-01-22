"""
WhatsApp Scam Pattern Detector
Channel-specific heuristics for WhatsApp-style messages.
"""
import re
from typing import Dict, List

async def analyze(content: str, mode: str) -> Dict:
    text = content.lower()
    findings: List[str] = []
    score = 0.0

    # Common WhatsApp markers
    if 'whatsapp' in text or 'wa.me' in text:
        score += 5
        findings.append('WhatsApp related link or mention')

    # Link + short informal language + request for OTP
    if ('http' in text or 'wa.me' in text) and any(x in text for x in ['otp','code','verify']):
        score += 35
        findings.append('WhatsApp link with OTP or verification request')

    # Voice / missed call trick
    if any(x in text for x in ['missed call','voicemail','call back']) and any(x in text for x in ['urgent','now','immediately']):
        score += 20
        findings.append('Missed call / callback pressure pattern')

    # Use of shortened wa.me links
    if 'wa.me' in text and 'http' in text:
        score += 15
        findings.append('Direct wa.me link detected')

    return {
        'engine_name': 'WhatsApp Scam Detector',
        'risk_score': min(score, 100),
        'findings': findings or ['No WhatsApp-specific scam patterns detected'],
        'confidence': 0.8 if findings else 0.4
    }
