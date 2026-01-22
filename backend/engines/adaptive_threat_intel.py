import time
from typing import Dict

# Simple in-memory cache for domain reputation
_cache = {}

async def lookup_domain(domain: str) -> Dict:
    now = time.time()
    if domain in _cache and now - _cache[domain]['ts'] < 3600:
        return _cache[domain]['value']

    # placeholder: in real system query external reputation service
    # heuristics: new domains, suspicious tlds, short lifespan (not implemented here)
    reputation = {
        'domain': domain,
        'reputation_score': 50,
        'blacklisted': False,
        'source': 'local_heuristic'
    }
    _cache[domain] = {'ts': now, 'value': reputation}
    return reputation
