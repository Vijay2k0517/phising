from typing import List, Dict
from .ensemble_scorer import EnsembleScorer

try:
    from .contrastive_logic import decide as contrastive_decide
except Exception:
    contrastive_decide = None

es = EnsembleScorer()


def calculate_risk_score(engine_results: List[Dict]) -> Dict:
    # base ensemble
    base = es.calculate_risk_score(engine_results)

    # extract good vs bad engine estimates
    safe_engine = next((e for e in engine_results if e.get('engine_name', '').lower().find('safe') != -1 or e.get('engine_name', '').lower().find('legitimacy') != -1), None)
    phish_engine = next((e for e in engine_results if e.get('engine_name', '').lower().find('phish') != -1), None)

    safe_score = 0
    phish_score = base.get('risk_score', 0)
    if safe_engine:
        safe_score = int(safe_engine.get('legitimacy_score', round(safe_engine.get('confidence', 0) * 100)))
    if phish_engine:
        phish_score = max(phish_score, int(phish_engine.get('risk_score', phish_engine.get('confidence', 0) * 100)))

    explain = None
    final_conf = base.get('confidence', 0.5)
    final_verdict = base.get('verdict')

    if contrastive_decide:
        res = contrastive_decide(phish_score, safe_score, {'engines': engine_results})
        final_verdict = res.get('verdict', final_verdict)
        explain = res.get('explanation')
        final_conf = res.get('confidence', final_conf)
    else:
        # simple contrast: if phishing > safe -> escalate
        if phish_score > safe_score and phish_score >= 60:
            final_verdict = 'HIGH RISK' if phish_score >= 85 else 'SUSPICIOUS'
            explain = f"Contrastive decision: phishing {phish_score} vs legitimacy {safe_score}"
            final_conf = max(final_conf, min(0.99, abs(phish_score - safe_score) / 100 + 0.5))
        else:
            final_verdict = 'SAFE'
            explain = f"Contrastive decision: legitimacy {safe_score} vs phishing {phish_score}"
            final_conf = max(final_conf, min(0.99, abs(safe_score - phish_score) / 100 + 0.5))

    # attach additional fields
    base['final_verdict'] = final_verdict
    base['final_confidence'] = round(final_conf, 2)
    if explain:
        base.setdefault('reasons', [])
        base['reasons'].append(explain)
        base['explanation'] = explain

    return base
