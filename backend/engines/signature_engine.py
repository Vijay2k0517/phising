"""
Signature Engine (Dataset-driven)
Matches messages against a curated dataset of phishing phrases and templates.
"""
import json
from pathlib import Path
from typing import Dict, List
import re

_BASE = Path(__file__).resolve().parents[1] / 'data'

try:
    with open(_BASE / 'phishing_signatures.json', 'r', encoding='utf-8') as f:
        SIGNATURES = [s.lower() for s in json.load(f)]
except Exception:
    SIGNATURES = []

try:
    with open(_BASE / 'lookalike_subs.json', 'r', encoding='utf-8') as f:
        LOOKALIKES = json.load(f).get('substitutions', {})
except Exception:
    LOOKALIKES = {}

# load additional datasets if present
try:
    with open(_BASE / 'financial_phrases.json', 'r', encoding='utf-8') as f:
        SIGNATURES += [s.lower() for s in json.load(f)]
except Exception:
    pass

try:
    with open(_BASE / 'sms_patterns.json', 'r', encoding='utf-8') as f:
        SIGNATURES += [s.lower() for s in json.load(f)]
except Exception:
    pass


def _match_templates(text: str) -> List[str]:
    hits = []
    t = text.lower()
    for sig in SIGNATURES:
        if sig in t:
            hits.append(sig)
    return hits


def _match_lookalikes(domain: str) -> List[str]:
    hits = []
    d = domain.lower()
    for legit, subs in LOOKALIKES.items():
        for s in subs:
            if s in d:
                hits.append(f"{d} looks like {legit} via {s}")
    return hits


async def analyze(content: str, mode: str) -> Dict:
    findings: List[str] = []
    score = 0.0
    text = content.lower()

    # template matches
    tmpl_hits = _match_templates(text)
    if tmpl_hits:
        findings.append(f"Signature matches: {tmpl_hits}")
        score += min(len(tmpl_hits) * 12, 60)

    # detect domains and run lookalike
    domains = re.findall(r'https?://([^/\s]+)', content)
    for d in domains:
        la = _match_lookalikes(d)
        if la:
            findings.extend(la)
            score += 30

    # small heuristic: lots of signatures + urgency
    if tmpl_hits and any(w in text for w in ['urgent','immediately','act now']):
        score += 15
        findings.append('Signature + urgency escalation')

    return {
        'engine_name': 'Signature Engine (Dataset)',
        'risk_score': min(score, 100),
        'findings': findings or ['No signature matches'],
        'confidence': 0.95 if findings else 0.2
    }
