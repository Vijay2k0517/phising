"""
URL Deep Inspection Engine
Performs lookalike detection, redirect/shortener checks and structural analysis.
"""
import re
from typing import Dict, List
from urllib.parse import urlparse

KNOWN_SHORTENERS = {'bit.ly','tinyurl.com','t.co','goo.gl','ow.ly','is.gd'}

async def analyze(content: str, mode: str) -> Dict:
    findings: List[str] = []
    score = 0.0

    # extract urls
    urls = re.findall(r'https?://[^\s]+', content)
    if not urls:
        return {
            'engine_name': 'URL Deep Inspection',
            'risk_score': 0,
            'findings': ['No URL present for deep inspection'],
            'confidence': 0.3
        }

    for url in urls[:3]:
        try:
            p = urlparse(url)
            domain = p.netloc.lower()

            # shortener
            if any(s in domain for s in KNOWN_SHORTENERS):
                score += 30
                findings.append(f'URL shortener used: {domain}')

            # suspicious characters
            if re.search(r'[^a-z0-9.\-]', domain):
                score += 20
                findings.append('Non-standard characters in domain')

            # redirect chain heuristic (query params heavy)
            if p.query and len(p.query) > 30:
                score += 15
                findings.append('Long query string - possible redirect/track')

            # lookalike simple: repeated characters and digit substitution
            if re.search(r'\d', domain) or re.search(r'(rn|vv|0l|1l)', domain):
                score += 20
                findings.append('Possible lookalike / substitution in domain')

        except Exception:
            findings.append('Failed to parse URL for deep inspection')

    return {
        'engine_name': 'URL Deep Inspection',
        'risk_score': min(score, 100),
        'findings': findings or ['URL appears normal on deep inspection'],
        'confidence': 0.85 if findings else 0.5
    }
