"""
Advanced NLP Manipulation Detector
Lightweight heuristics to detect AI-like phrasing and advanced manipulation.
"""
import re
from typing import Dict, List

async def analyze(content: str, mode: str) -> Dict:
    text = content.lower()
    findings: List[str] = []
    score = 0.0

    # Over-polished or repetitive phrasing
    if len(text.split()) > 60 and text.count(',') > 5:
        score += 15
        findings.append('Overly verbose / over-polished phrasing')

    # Repeated sentence patterns (possible AI templating)
    sentences = re.split(r'[\.\n!\?]+', text)
    repeats = len(sentences) - len(set(s.strip() for s in sentences if s.strip()))
    if repeats >= 2:
        score += 15
        findings.append('Repetitive sentence structures')

    # High ratio of call-to-action phrases
    cta = sum(1 for w in ['click here','tap here','follow link','verify now','confirm'] if w in text)
    if cta >= 2:
        score += 20
        findings.append('Excessive call-to-action phrases')

    # Politeness + urgency mix (often in scams)
    if 'dear' in text and any(w in text for w in ['urgent','immediately','act now']):
        score += 10
        findings.append('Politeness + urgency mix')

    return {
        'engine_name': 'Advanced NLP Manipulation Detector',
        'risk_score': min(score, 100),
        'findings': findings or ['No advanced NLP manipulation detected'],
        'confidence': 0.8 if findings else 0.35
    }
