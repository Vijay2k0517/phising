class EnsembleScorer:
    """
    Final Verdict Gate
    Produces combined score, verdict, confidence and reasons.
    """

    DEFAULT_WEIGHTS = {
        'Hard Rule': 2.5,
        'Advance Fee Scam': 2.0,
        'Scam Pattern Engine': 2.0,
        'URL Intelligence': 1.8,
        'URL Intelligence (Senior)': 1.8,
        'URL Deep Inspection': 1.9,
        'Behavioral Analysis': 1.6,
        'NLP Engine': 1.5,
        'Advanced NLP Manipulation Detector': 1.6,
        'Machine Learning Engine (Safe)': 0.8,
        'OriginEngine': 0.6,
        'AI-generated Estimator': 0.9,
        'Signature Engine (Dataset)': 2.2,
        'Email Header Analysis': 2.0,
        'ThreatProfileEngine': 1.5,
        'Threat Profile Engine': 1.5,
        'Financial Fraud Detector': 1.7,
        'OTP Scam Detector': 2.0,
        'WhatsApp Scam Detector': 1.6,
        'SMS Fraud Detector': 1.6,
        'Marketplace Scam Engine': 1.4
    }

    def calculate_risk_score(self, engine_results):
        # engine_results: list of dicts with at least 'engine_name' and 'risk_score'
        total_weight = 0.0
        weighted_sum = 0.0
        breakdown = {}
        reasons = []
        confidences = []

        for r in engine_results:
            name = r.get('engine_name') or r.get('engine') or 'unknown'
            score = float(r.get('risk_score', 0))
            conf = float(r.get('confidence', 0.5))

            weight = self.DEFAULT_WEIGHTS.get(name, 1.0)
            weighted_sum += score * weight
            total_weight += weight

            breakdown[name] = round(score, 1)
            if r.get('findings'):
                reasons.extend(r.get('findings'))
            confidences.append(conf)

        if total_weight == 0:
            avg = 0.0
        else:
            avg = weighted_sum / total_weight

        # Confidence: average reported confidences weighted by weight
        avg_conf = sum(confidences) / len(confidences) if confidences else 0.5

        # Final decision thresholds
        final_score = min(max(avg, 0.0), 100.0)

        if final_score >= 85:
            verdict = 'HIGH RISK'
        elif final_score >= 60:
            verdict = 'SUSPICIOUS'
        else:
            verdict = 'SAFE'

        recommendations = self._recommend(verdict)

        return {
            'risk_score': round(final_score, 1),
            'verdict': verdict,
            'confidence': round(avg_conf, 2),
            'reasons': reasons[:8],
            'breakdown': breakdown,
            'recommendations': recommendations
        }

    def _recommend(self, verdict):
        if verdict == 'HIGH RISK':
            return [
                'Do NOT click links',
                'Block sender and domain',
                'Report to IT/security',
                'Change passwords if you interacted'
            ]
        if verdict == 'SUSPICIOUS':
            return [
                'Verify sender via official channels',
                'Avoid clicking links until verified',
                'Do not provide credentials or OTPs'
            ]

        return [
            'No immediate action required',
            'Remain cautious and verify suspicious requests'
        ]
