"""
PHASE 1: Behavioral Engine - Threat AI
Detects behavioral social engineering tactics:
time pressure, authority impersonation, threats, reward baiting.
Deterministic, regex-driven. No ML randomness.
"""

import re
from typing import List, Dict


class BehavioralEngine:
    """Threat AI: Detects behavioral manipulation and coercion patterns"""

    def __init__(self):
        # Authority impersonation patterns
        self.authority_patterns = [
            r'\b(ceo|executive|manager|director|admin|support staff|security team)\b',
            r'\b(bank|irs|government|police|federal agent)\b.*\b(official|urgent)\b',
            r'on behalf of.*?(bank|company|agency)',
        ]

        # Threat/penalty patterns
        self.threat_patterns = [
            r'\b(suspend|lock|close|terminate|restrict|deactivat)\b.*\b(account|access|service)\b',
            r'\b(legal action|lawsuit|court|attorney|lawyer|prosecutor)\b',
            r'\b(police|arrest|warrant|investigation|criminal|charge)\b',
            r'\b(fine|penalty|fee|liable)\b.*?(pay|owe|liable)',
            r'\b(consequence|action|measure|forced)\b.*\b(take|must)\b',
        ]

        # Time pressure patterns
        self.urgency_patterns = [
            r'within (\d+) (hour|minute|day|second)',
            r'\b(expires|expired|expiring)\b.*?(today|tonight|now)',
            r'\b(deadline|final notice|last chance|last warning)\b',
            r'\b(act now|right now|immediately|urgently|asap)\b',
            r'before (midnight|tomorrow|end of day)',
        ]

        # Reward/bait patterns
        self.reward_patterns = [
            r'\b(reward|prize|bonus|refund|claim|receive|free)\b',
            r'\b(congratulations|winner|selected|eligible)\b',
            r'\b(limited|exclusive|special)\b.*?(offer|deal|promotion)',
        ]

        # Forced action patterns
        self.forced_action_patterns = [
            r'\b(click|tap|press)\b.*\b(here|below|link|button|url)\b',
            r'\b(reply|respond|confirm|verify)\b.*\b(now|immediately|urgent)\b',
            r'\b(download|install|update)\b.*\b(now|immediately|asap)\b',
            r'\b(call|contact|text|email)\b.*\b(immediately|now|urgent)\b',
            r'\b(must|required to|have to|need to)\b.*?(click|reply|provide|send)',
        ]

        # Legitimate behavioral indicators (Phase 2)
        self.legitimate_patterns = [
            r'\b(sincerely|regards|thanks|appreciate|please|could you)\b',
            r'\b(no rush|at your convenience|take your time)\b',
            r'\b(if you wish|optional|you may|feel free)\b',
            r'\b(routine|standard|normal|regular)\b.*?(process|procedure|update)',
        ]

    async def analyze(self, content: str, mode: str = "general") -> Dict:
        """
        Analyze behavioral patterns (Phase 1).
        Returns attack_score (0-1) and findings.
        """
        content_lower = content.lower()
        attack_findings: List[str] = []
        legitimacy_findings: List[str] = []
        attack_score = 0.0
        legitimacy_score = 0.0

        # ============ THREAT AI (Attack Score) ============

        # Check authority impersonation
        auth_count = sum(1 for p in self.authority_patterns if re.search(p, content_lower))
        if auth_count >= 1:
            attack_score += 0.18 * min(auth_count, 2)
            attack_findings.append(f"Authority impersonation signals detected ({auth_count})")

        # Check threats/penalties
        threat_count = sum(1 for p in self.threat_patterns if re.search(p, content_lower))
        if threat_count >= 1:
            attack_score += 0.20 * min(threat_count, 2)
            attack_findings.append(f"Threat/penalty language detected ({threat_count})")

        # Check time pressure
        urgency_count = sum(1 for p in self.urgency_patterns if re.search(p, content_lower))
        if urgency_count >= 1:
            attack_score += 0.15 * min(urgency_count, 3)
            attack_findings.append(f"Time pressure signals ({urgency_count})")

        # Check reward/bait
        reward_count = sum(1 for p in self.reward_patterns if re.search(p, content_lower))
        if reward_count >= 1:
            attack_score += 0.12 * min(reward_count, 2)
            attack_findings.append(f"Reward/bait patterns detected ({reward_count})")

        # Check forced actions
        forced_count = sum(1 for p in self.forced_action_patterns if re.search(p, content_lower))
        if forced_count >= 1:
            attack_score += 0.14 * min(forced_count, 2)
            attack_findings.append(f"Forced action language ({forced_count})")

        # ============ DEFENDER AI (Legitimacy Score) ============

        # Check for legitimate patterns
        legit_count = sum(1 for p in self.legitimate_patterns if re.search(p, content_lower))
        if legit_count >= 1:
            legitimacy_score += 0.25 * min(legit_count, 2)
            legitimacy_findings.append(f"Professional/courteous tone detected")

        # Check for absence of threats
        if threat_count == 0:
            legitimacy_score += 0.15
            legitimacy_findings.append("No threat/penalty language detected")

        if urgency_count == 0:
            legitimacy_score += 0.12
            legitimacy_findings.append("No artificial time pressure")

        # ============ NORMALIZE ============
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)

        return {
            "engine_name": "Behavioral Engine (Phase 1: Threat AI)",
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "attack_findings": attack_findings,
            "legitimacy_findings": legitimacy_findings,
            "confidence": 0.88,
        }