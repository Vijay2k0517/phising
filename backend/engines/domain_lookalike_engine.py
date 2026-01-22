import re
from typing import Dict

HOMOGLYPHS = {'0':'o','1':'l','3':'e','@':'a','5':'s','7':'t','8':'b','$':'s'}

def normalize_domain(d: str) -> str:
    for a,b in HOMOGLYPHS.items():
        d = d.replace(a,b)
    return d

async def analyze(domain: str, mode: str='url') -> Dict:
    d = domain.lower()
    findings = []
    score = 0
    norm = normalize_domain(d)
    # simple checks
    if norm != d:
        findings.append('Domain contains homoglyphs or replacements')
        score += 40
    if re.search(r"\d", d) and any(c.isalpha() for c in d):
        findings.append('Mixed digits and letters in domain')
        score += 15
    if len(d.split('-'))>1:
        findings.append('Hyphenated domain (possible lookalike)')
        score += 10
    return {'engine_name':'Domain Lookalike Engine','risk_score':int(min(100,score)),'findings':findings or ['No lookalike detected'],'confidence':round(min(1, (score/100)+0.3),2)}
