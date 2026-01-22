import requests
from urllib.parse import urljoin
from typing import Dict

async def analyze(url: str, mode: str='url') -> Dict:
    findings = []
    score = 0
    try:
        # synchronous requests used as a simple implementation; in production use aiohttp
        r = requests.head(url, allow_redirects=True, timeout=3)
        chain = [resp.url for resp in r.history] + [r.url]
        if len(chain) > 1:
            findings.append(f'Redirection chain length: {len(chain)}')
            score += min(30, (len(chain)-1)*10)
        # check final domain
        final = chain[-1]
        findings.append(f'Final URL: {final}')
        return {'engine_name':'URL Redirection Engine','risk_score':int(min(100,score)),'findings':findings,'confidence':round(1 - score/150,2)}
    except Exception:
        return {'engine_name':'URL Redirection Engine','risk_score':0,'findings':['Redirect analysis failed'],'confidence':0.5}
