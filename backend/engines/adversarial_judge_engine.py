"""
PHASE 3: Adversarial Judge Engine
Deterministic verdict logic based on Phase 1 (Threat AI) vs Phase 2 (Defender AI)

Strict Rules (NO RANDOMNESS, NO AVERAGING):
- If attack_score > legitimacy_score => PHISHING
- If legitimacy_score > attack_score => SAFE
- If attack_score == legitimacy_score => SUSPICIOUS

Produces: verdict, confidence (0-100), recommended_action, reasoning
"""

from typing import Dict, List, Tuple


class AdversarialJudge:
    """
    Final deterministic verdict engine.
    Compares Threat AI (attack) vs Defender AI (legitimacy) scores.
    """

    def __init__(self):
        self.PHISHING_THRESHOLD = 0.70
        self.SAFE_THRESHOLD = 0.30
        self.SUSPICIOUS_LOWER = 0.30
        self.SUSPICIOUS_UPPER = 0.70

    def judge(
        self,
        attack_score: float,
        legitimacy_score: float,
        reasoning_attack: List[str],
        reasoning_legitimacy: List[str],
    ) -> Dict:
        """
        Deterministic judge: compare attack vs legitimacy scores.
        
        Returns:
        {
            "verdict": "SAFE" | "SUSPICIOUS" | "PHISHING",
            "confidence": 0-100,
            "attack_score": 0-1,
            "legitimacy_score": 0-1,
            "reasoning": [...],
            "recommended_action": "SAFE_TO_PROCEED" | "VERIFY_SENDER" | "DO_NOT_CLICK",
            "recommendation": "...",
            "suggestion": "...",
            "prevention": [...],
            "correct_result": "..."
        }
        """
        # Normalize scores to [0, 1] if needed
        attack_score = max(0.0, min(1.0, float(attack_score)))
        legitimacy_score = max(0.0, min(1.0, float(legitimacy_score)))

        # Strict deterministic comparison (no averaging, no blending)
        epsilon = 1e-9  # For floating point equality check
        
        if abs(attack_score - legitimacy_score) < epsilon:
            # Equal scores => SUSPICIOUS
            verdict = "SUSPICIOUS"
            confidence = 50
            recommended_action = "VERIFY_SENDER"
            reasoning = [
                "Attack and legitimacy signals are equally balanced.",
                "Manual verification recommended before proceeding.",
            ]
            recommendation = "Do not trust this message automatically. Verify the sender through an official channel before proceeding."
            suggestion = "Contact the organization directly using a known, official phone number or website to confirm any urgent requests."
            prevention = [
                "Always verify sender identity independently",
                "Check official company websites directly instead of clicking links",
                "Be cautious with time-pressure requests",
            ]
            correct_result = "Treat as potentially suspicious until verified through official channels."
        elif attack_score > legitimacy_score:
            # Attacker signals stronger => PHISHING
            verdict = "PHISHING"
            # Confidence based on how much stronger the attack signal is
            score_diff = attack_score - legitimacy_score
            confidence = int(round(70 + (score_diff * 30)))  # 70-100 range
            recommended_action = "DO_NOT_CLICK"
            reasoning = [
                f"Strong attack indicators detected (attack: {attack_score:.2f}, legitimacy: {legitimacy_score:.2f}).",
                "Recommended to treat as phishing.",
            ]
            reasoning.extend(reasoning_attack[:3])  # Top 3 attack reasons
            recommendation = "This message shows strong indicators of a phishing attack. Do not click any links, download attachments, or provide personal information."
            suggestion = "Report this message to the relevant authority or the organization being impersonated. Delete the message after reporting."
            prevention = [
                "Never click links in suspicious emails - type URLs directly in browser",
                "Hover over links to see actual destination before clicking",
                "Look for spelling/grammar errors and suspicious sender addresses",
                "Be wary of urgent requests for passwords or financial information",
                "Enable two-factor authentication on important accounts",
            ]
            correct_result = "The correct action is to DELETE this message and report it as phishing."
        else:
            # Legitimacy signals stronger => SAFE
            verdict = "SAFE"
            # Confidence based on how much stronger the legitimacy signal is
            score_diff = legitimacy_score - attack_score
            confidence = int(round(70 + (score_diff * 30)))  # 70-100 range
            recommended_action = "SAFE_TO_PROCEED"
            reasoning = [
                f"Strong legitimacy indicators detected (legitimacy: {legitimacy_score:.2f}, attack: {attack_score:.2f}).",
                "Message appears safe to interact with.",
            ]
            reasoning.extend(reasoning_legitimacy[:3])  # Top 3 legitimacy reasons
            recommendation = "This message appears to be legitimate and safe. You can proceed with normal interaction."
            suggestion = "Always maintain healthy skepticism - continue to verify sender identity when needed, especially for sensitive transactions."
            prevention = [
                "Even safe-looking messages can be spoofed - verify sender independently if requesting sensitive info",
                "Keep your email filters updated",
                "Regularly review account activity and settings",
                "Use email authentication technologies like SPF, DKIM, and DMARC",
            ]
            correct_result = "The correct action is to proceed normally and interact with this message as expected."

        # Cap confidence at 100
        confidence = min(100, max(0, confidence))

        return {
            "verdict": verdict,
            "confidence": confidence,
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "reasoning": reasoning,
            "recommended_action": recommended_action,
            "recommendation": recommendation,
            "suggestion": suggestion,
            "prevention": prevention,
            "correct_result": correct_result,
        }


def judge_verdict(
    attack_score: float,
    legitimacy_score: float,
    reasoning_attack: List[str] = None,
    reasoning_legitimacy: List[str] = None,
) -> Dict:
    """
    Standalone function for Phase 3 adversarial judgment.
    """
    judge = AdversarialJudge()
    reasoning_attack = reasoning_attack or []
    reasoning_legitimacy = reasoning_legitimacy or []
    return judge.judge(attack_score, legitimacy_score, reasoning_attack, reasoning_legitimacy)
