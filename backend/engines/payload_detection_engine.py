from typing import Dict

async def analyze(attachment_meta: dict, mode: str='attachment') -> Dict:
    findings = []
    score = 0
    if not attachment_meta:
        return {'engine_name':'Payload Detection Engine','risk_score':0,'findings':['No attachment metadata'],'confidence':0.2}
    fn = attachment_meta.get('filename','').lower()
    if fn.endswith('.html') or fn.endswith('.htm'):
        findings.append('HTML attachment (possible login page)')
        score += 40
    if fn.endswith('.exe') or fn.endswith('.js'):
        findings.append('Executable or script attachment')
        score += 50
    if fn.endswith('.pdf') and attachment_meta.get('size',0) > 5_000_000:
        findings.append('Large PDF attachment (needs analysis)')
        score += 10
    return {'engine_name':'Payload Detection Engine','risk_score':int(min(100,score)),'findings':findings or ['No suspicious payload detected'],'confidence':round(min(1,0.4+score/200),2)}
