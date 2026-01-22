"""
PHASE 1: NLP Engine - Threat AI (Attacker Simulation)
Detects psychological manipulation, coercive language, urgency, social engineering.
Deterministic, regex-driven. No ML randomness. No network calls.
"""

import re
from typing import List, Dict


class NLPEngine:
    """Threat AI: Detects attacker patterns and psychological manipulation"""

    def __init__(self):
        # URGENCY PATTERNS: force immediate action
        self.urgency_patterns = [
            r'\b(urgent|immediately|asap|act now|final notice|do not delay)\b',
            r'\b(expires|expires today|limited time|time sensitive|only today|hurry|quick)\b',
            r'\b(now|this hour|this minute|right now|today|tonight|tomorrow morning)\b',
            r'must.*?(act|click|verify|confirm|provide).*?(now|immediately|urgently)',
            r'\b(action required|immediate action|respond quickly|act fast|rush)\b',
            r'(in \d+ hours?|within \d+ days?|before \d+)',
        ]

        # FEAR & THREAT PATTERNS: exploit anxiety/loss aversion
        self.fear_patterns = [
            r'\b(suspend|suspended|lock|locked|block|blocked|deactivat|restrict|restrict)\b.*\b(account|access|service)\b',
            r'\b(unauthorized|suspicious|unusual|irregular|abnormal)\s+(activity|access|transaction|login)',
            r'\b(compromise|compromised|breach|hacked|stolen|lost|risk)\b.*?\b(data|identity|account)\b',
            r'\b(danger|alert|warning|critical|emergency|urgent threat)\b',
            r'your.*(account|access|payment).*?(at risk|compromised|suspended)',
            r'\b(verify|confirm|validate).*?\b(before|or|immediately|now)\b.*?\b(suspended|locked|disabled)\b',
            r'(immediate action|verify now|confirm now|update now) (or|to avoid|prevent)',
        ]

        # REWARD/BAIT PATTERNS: false promises
        self.reward_patterns = [
            r'\b(congratulations|won|winner|prize|reward|bonus|gift|free|claim)\b',
            r'\b(exclusive|special|offer|limited|selected)\b.*?\b(you|offer|deal|just for you)\b',
            r'\b(refund|reimburs|cashback|money back|receive|get paid|paid out)\b',
            r'\b(lottery|sweepstake|drawing|giveaway|jackpot)\b',
            r'\b(click here|tap here|claim now|get now|collect now)\b.*?\b(free|reward|bonus|prize)\b',
            r'(doubled|double your|triple|multiply) (money|earnings|returns)',
        ]

        # AUTHORITY IMPERSONATION: pretend to be trusted entity
        self.authority_patterns = [
            r'\b(bank|paypal|amazon|apple|microsoft|google|facebook|instagram)\b.*\b(support|security|team|urgent)\b',
            r'\b(irs|government|tax|police|federal|admin|ceo|executive|dear customer)\b.*\b(require|urgent|action)\b',
            r'from.*?(bank|paypal|amazon|irs|support|security|admin)',
            r'\b(we ask|we require|we need|we must|this is required|official)\b.*?\b(verify|confirm|provide|update)\b',
            r'\b(dear (customer|user|valued customer|sir|madam))\b',
        ]

        # COERCIVE PATTERNS: pressure, threats, consequences
        self.coercive_patterns = [
            r'(fail|refuse|ignore|delay).*?(will|shall|must).*?(result in|lead to|cause)',
            r'\b(consequence|penalty|fine|charge|liable|responsible|lawsuit|legal action)\b',
            r'\b(must comply|required to|forced to|obligation|mandatory|compulsory)\b',
            r'(or else|otherwise|if not|fail to|refuse to)',
            r'(not verify|not confirm|not update).*?(will result|lead to|consequence)',
        ]

        # GRAMMAR MANIPULATION: poor grammar, excessive punctuation
        self.grammar_patterns = [
            r'!{2,}',  # Multiple exclamation marks
            r'\?{2,}',  # Multiple question marks
            r'[A-Z]{5,}',  # Excessive caps (URGENT, ALERT, etc)
            r'(\s[A-Z]){3,}',  # Excessive individual caps (U R G E N T)
            r'\.{2,}',  # Ellipsis abuse
        ]

        # LEGITIMATE INTENT PATTERNS: absence of threats
        self.legitimacy_patterns = [
            r'\b(sincerely|regards|best|thank you|appreciate|kindly)\b',
            r'\b(please|could you|would you|can you)\b.*?(help|assist)',
            r'\b(no rush|take your time|at your convenience)\b',
            r'\b(we recommend|we suggest|optional|if you wish)\b',
            r'\b(standard practice|normal process|routine)\b',
        ]

    async def analyze(self, content: str, mode: str = "general") -> Dict:
        """
        Analyze content for attack patterns (Phase 1).
        Returns attack_score (0-1) and reasoning.
        """
        content_lower = content.lower()
        attack_findings: List[str] = []
        legitimacy_findings: List[str] = []
        attack_score = 0.0
        legitimacy_score = 0.0

        # ============ THREAT AI (Attack Score) ============

        # Check urgency patterns
        urgency_count = 0
        for pattern in self.urgency_patterns:
            if re.search(pattern, content_lower):
                urgency_count += 1
        if urgency_count >= 1:
            attack_score += 0.10 * min(urgency_count, 3)
            attack_findings.append(f"Urgency patterns detected ({urgency_count})")

        # Check fear patterns
        fear_count = 0
        for pattern in self.fear_patterns:
            if re.search(pattern, content_lower):
                fear_count += 1
        if fear_count >= 1:
            attack_score += 0.15 * min(fear_count, 3)
            attack_findings.append(f"Fear/threat language detected ({fear_count})")

        # Check reward/bait patterns
        reward_count = 0
        for pattern in self.reward_patterns:
            if re.search(pattern, content_lower):
                reward_count += 1
        if reward_count >= 1:
            attack_score += 0.12 * min(reward_count, 3)
            attack_findings.append(f"Reward/bait patterns detected ({reward_count})")

        # Check authority impersonation
        authority_count = 0
        for pattern in self.authority_patterns:
            if re.search(pattern, content_lower):
                authority_count += 1
        if authority_count >= 1:
            attack_score += 0.18 * min(authority_count, 2)
            attack_findings.append(f"Authority impersonation signals ({authority_count})")

        # Check coercive patterns
        coercive_count = 0
        for pattern in self.coercive_patterns:
            if re.search(pattern, content_lower):
                coercive_count += 1
        if coercive_count >= 1:
            attack_score += 0.14 * min(coercive_count, 2)
            attack_findings.append(f"Coercive/threatening language ({coercive_count})")

        # Check grammar manipulation
        grammar_issues = 0
        for pattern in self.grammar_patterns:
            if re.search(pattern, content):
                grammar_issues += 1
        if grammar_issues >= 1:
            attack_score += 0.08
            attack_findings.append(f"Unnatural punctuation/capitalization")

        # ============ DEFENDER AI (Legitimacy Score) ============

        # Check for legitimate patterns
        legitimacy_count = 0
        for pattern in self.legitimacy_patterns:
            if re.search(pattern, content_lower):
                legitimacy_count += 1
        if legitimacy_count >= 1:
            legitimacy_score += 0.20 * min(legitimacy_count, 2)
            legitimacy_findings.append(f"Professional/courteous language detected")

        # Check for neutral tone (absence of manipulation)
        if not any(re.search(p, content_lower) for p in self.urgency_patterns):
            legitimacy_score += 0.10
            legitimacy_findings.append("No urgency pressure detected")

        if not any(re.search(p, content_lower) for p in self.fear_patterns):
            legitimacy_score += 0.10
            legitimacy_findings.append("No threat/fear language detected")

        if not any(re.search(p, content_lower) for p in self.coercive_patterns):
            legitimacy_score += 0.08
            legitimacy_findings.append("No coercive language detected")

        # ============ FINALIZE ============

        # Normalize scores to [0, 1]
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)

        return {
            "engine_name": "NLP Engine (Phase 1: Threat AI)",
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "attack_findings": attack_findings,
            "legitimacy_findings": legitimacy_findings,
            "confidence": 0.92,
        }
