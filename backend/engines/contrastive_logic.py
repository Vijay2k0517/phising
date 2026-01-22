from typing import Dict

def decide(phishing_score: int, legitimacy_score: int, details: Dict = None) -> Dict:
    details = details or {}
    explanation = ""
    if phishing_score > legitimacy_score:
        verdict = 'DANGEROUS' if phishing_score >= 85 else 'SUSPICIOUS'
        explanation = f"Phishing score ({phishing_score}) > legitimacy ({legitimacy_score})."
    else:
        verdict = 'SAFE'
        explanation = f"Legitimacy score ({legitimacy_score}) >= phishing ({phishing_score})."

    # add nuance
    confidence = max(0.1, min(0.99, abs(phishing_score - legitimacy_score) / 100.0 + 0.5))

    return {
        'verdict': verdict,
        'explanation': explanation,
        'confidence': round(confidence, 2),
        'phishing_score': int(phishing_score),
        'legitimacy_score': int(legitimacy_score),
        'details': details
    }
