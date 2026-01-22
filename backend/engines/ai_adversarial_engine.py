"""
AI-ADVERSARIAL ENGINE - Detects AI-Generated Phishing Patterns
Identifies synthetic phishing tone, overly-clean grammar, template-like scam writing
"""

import re
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


class AIAdversarialEngine:
    """
    Detects AI-generated phishing patterns and synthetic scam writing
    """
    
    def __init__(self):
        # AI-generated phishing markers
        self.ai_phishing_patterns = [
            r"(?:i (?:am|'m) writing to|i (?:am|'m) reaching out|i (?:am|'m) contacting you)\b",
            r"(?:please|kindly) (?:be|allow me to be|find) (?:advised|informed|notified|aware)",
            r"(?:it (?:has|'s) (?:come|been brought) to|please (?:be )?note that)",
            r"(?:we (?:regret|apologize for) to inform|we (?:must|have to) inform)",
            r"(?:as per|as mentioned|as stated|as specified|as per our records)",
            r"(?:in accordance with|in compliance with|in line with)",
            r"(?:to ensure|to verify|to validate|to confirm|to authenticate)",
            r"(?:at your earliest convenience|at your earliest|at your soonest)",
            r"(?:regarding your (?:account|profile|subscription)|concerning your)",
            r"(?:the undersigned|we hereby|we are hereby)",
            r"(?:your attention is required|your immediate attention)",
            r"(?:failed authentication|security breach|unusual activity detected|abnormal login)",
            r"(?:kindly provide|please furnish|please share|please supply)",
            r"(?:within 24 hours|within 48 hours|within a week)",
            r"(?:failure to|if (?:you )?do not|if you fail to)",
            r"(?:will result in|may cause|could lead to|may result in)",
            r"(?:account (?:suspension|termination|closure|lockout)|profile (?:lock|suspension))",
            r"(?:thank you|we appreciate|we value)",
            r"(?:sincerely|regards|best regards|respectfully)",
        ]
        
        # Synthetic writing markers (overly formal, template-like)
        self.synthetic_markers = [
            (r"\b(?:hereby|therein|thereof|hereunder|aforementioned|aforementioned)\b", 0.15),
            (r"(?:we are pleased to|we are happy to|we are proud to) (?:inform|notify|announce)", 0.12),
            (r"(?:as your trusted|as your valued|as your loyal) (?:provider|service|partner)", 0.10),
            (r"(?:to proceed|to continue|to maintain|to preserve|to protect)", 0.08),
            (r"(?:please click|please tap|please select) (?:below|here|the (?:link|button))", 0.10),
            (r"(?:failure to|if you do not|if you fail to) (?:act|respond|comply)", 0.15),
            (r"(?:unauthorized|suspicious|fraudulent) (?:activity|access|login)", 0.12),
            (r"(?:re-?(?:verify|authenticate|validate|confirm))", 0.14),
            (r"(?:account (?:recovery|verification|update))", 0.08),
            (r"(?:security (?:check|alert|notice|reminder))", 0.10),
        ]
        
        # Manipulation tone patterns (emotional, coercive)
        self.manipulation_patterns = [
            (r"(?:act now|urgent|immediately|asap|do not delay)", 0.20),
            (r"(?:final warning|last notice|final notification)", 0.18),
            (r"(?:will be (?:blocked|suspended|terminated|closed))", 0.15),
            (r"(?:your account (?:has been|is being) (?:blocked|suspended))", 0.16),
            (r"(?:(?:do|will|may) lose (?:access|funds|data|account))", 0.14),
            (r"(?:you have (?:\d+) (?:hour|minute|day)s? to)", 0.15),
            (r"(?:verify (?:now|immediately)|confirm (?:now|immediately))", 0.13),
            (r"(?:click (?:below|here)|tap (?:below|here)|follow (?:below|here))", 0.10),
            (r"(?:congratulations|you (?:have|are the lucky|won))", 0.12),
            (r"(?:claim (?:your|this|your reward))", 0.12),
        ]
        
        # Template structure patterns (indicates generated content)
        self.template_patterns = [
            (r"^(?:dear |hello |hi |greetings )?(?:user|customer|member|valued (?:user|customer))", 0.08),
            (r"(?:subject:|re:|message|body):", 0.06),
            (r"(?:\[)?(?:link|url|click here|verify|confirm)(?:\])?", 0.08),
            (r"(?:sincerely|regards|best regards|yours truly),?\s*(?:\[)?(?:team|support|admin)(?:\])?", 0.10),
            (r"(?:this is (?:an? )?(?:automated|system|generated) message)", 0.04),
        ]

    async def analyze(self, text: str, url: str = "", mode: str = "general") -> Dict[str, Any]:
        """
        Detect AI-generated phishing patterns
        """
        score = 0.0
        findings = []
        
        if not text:
            return {
                "attack_score": 0.0,
                "legitimacy_score": 1.0,
                "attack_findings": [],
                "legitimacy_findings": []
            }
        
        text_lower = text.lower()
        
        # Check AI phishing patterns (strong indicator)
        for pattern in self.ai_phishing_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += 0.08
                findings.append("AI-generated phishing phrase detected")
                break
        
        # Check synthetic writing markers
        synthetic_hits = 0
        for pattern, weight in self.synthetic_markers:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += weight
                synthetic_hits += 1
        
        if synthetic_hits >= 3:
            findings.append(f"Overly formal/synthetic tone detected ({synthetic_hits} markers)")
        
        # Check manipulation patterns
        manipulation_hits = 0
        for pattern, weight in self.manipulation_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += weight
                manipulation_hits += 1
        
        if manipulation_hits >= 2:
            findings.append(f"Emotional manipulation patterns detected ({manipulation_hits} markers)")
        
        # Check template structure
        for pattern, weight in self.template_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                score += weight
        
        # Check for condensed/dense information (AI characteristic)
        sentences = text.split('.')
        if len(sentences) > 0:
            avg_sentence_length = len(text) / len(sentences)
            if avg_sentence_length > 80 and avg_sentence_length < 150:
                score += 0.05
                findings.append("Dense, condensed message structure (AI indicator)")
        
        # Check for multiple call-to-action (template pattern)
        cta_patterns = [
            r"\b(?:click|tap|press|select|confirm|verify|validate)\b",
            r"\b(?:now|immediately|today|asap|urgent)\b",
            r"\b(?:link|button|here|below)\b"
        ]
        cta_count = sum(len(re.findall(p, text_lower)) for p in cta_patterns)
        if cta_count >= 4:
            score += 0.10
            findings.append(f"Multiple calls-to-action detected (AI characteristic)")
        
        # Normalize score
        attack_score = min(score, 1.0)
        legitimacy_score = 1.0 - (attack_score * 0.5)  # Partial penalty
        
        if not findings:
            legitimacy_score = 1.0
            findings.append("No AI-generated phishing patterns detected")
        
        return {
            "attack_score": attack_score,
            "legitimacy_score": legitimacy_score,
            "attack_findings": findings[:3],
            "legitimacy_findings": [] if attack_score > 0.3 else ["Natural language patterns observed"]
        }


# Singleton instance
ai_adversarial_engine = AIAdversarialEngine()


async def analyze(text: str, url: str = "", mode: str = "general") -> Dict[str, Any]:
    """
    Public interface for AI-Adversarial analysis
    """
    return await ai_adversarial_engine.analyze(text, url, mode)
