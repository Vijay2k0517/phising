"""
Hard Rules Phishing Engine
Definitive rules that indicate phishing with 100% certainty
These are non-negotiable indicators that MUST result in PHISHING verdict
"""

import re
from typing import Dict, List
from urllib.parse import urlparse


class HardRulesEngine:
    def __init__(self):
        # Absolute phishing indicators (score = 1.0 immediately)
        self.absolute_phishing_rules = [
            # URL Shorteners
            (r'bit\.ly|tinyurl|t\.co|is\.gd|ow\.ly|goo\.gl|short\.link|adf\.ly', "URL shortener detected"),
            
            # IP-based URLs
            (r'http[s]?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', "IP-based URL detected"),
            
            # Punycode domains
            (r'xn--', "Punycode domain (unicode obfuscation)"),
            
            # Demo/Test domains with verification
            (r'demo.*?(?:portal|app|service).*?(?:verify|confirm|secure)', "Demo domain with verification"),
            (r'test.*?(?:portal|app|service)', "Test domain detected"),
            (r'staging.*?(?:portal|app|service)', "Staging domain detected"),
            
            # Fake service indicators
            (r'safehazard.*detection|alert.*demo|demo.*alert', "Fake service indicator"),
            
            # Excessive hyphenation
            (r'[\w-]{30,}', "Excessively complex domain (obfuscation)"),
        ]

        # Strong phishing indicators (score = 0.9)
        self.strong_phishing_rules = [
            # Verification + urgent + URL
            (r'(?:verify|confirm|validate).*(?:urgent|immediately|now).*(?:http|link)', "Urgent verification request with link"),
            
            # Account suspension threats
            (r'(?:account|service).*(?:suspend|lock|block).*(?:verify|confirm)', "Account suspension threat"),
            
            # Multiple action requests
            (r'(?:click|tap|verify|confirm).*(?:now|immediately).*(?:or|else)', "Forced immediate action"),
            
            # Credential requests
            (r'(?:password|pin|cvv|ssn|credit card).*(?:verify|confirm|enter)', "Credential request detected"),
        ]

        # Definitive legitimate indicators (score = 0.0 for this engine)
        self.definitive_legitimate = [
            r'https://(?:www\.)?paypal\.com',
            r'https://(?:www\.)?amazon\.com',
            r'https://(?:www\.)?google\.com',
            r'https://(?:www\.)?microsoft\.com',
            r'https://(?:www\.)?apple\.com',
            r'https://(?:www\.)?facebook\.com',
        ]

    async def analyze(self, content: str = "", url: str = "") -> Dict:
        """
        Apply hard rules to determine definitive phishing verdict
        Returns extremely high attack scores for confirmed phishing
        Returns 0.0 for confirmed legitimate
        """
        text = (content + " " + url).lower()

        attack_findings = []
        legitimacy_findings = []
        attack_score = 0.0
        legitimacy_score = 0.0

        # ---- Check definitive legitimate indicators ----
        for legit_pattern in self.definitive_legitimate:
            if re.search(legit_pattern, text):
                legitimacy_score = 0.95
                legitimacy_findings.append("Verified official domain detected")
                return {
                    "engine_name": "Hard Rules Engine",
                    "attack_score": 0.0,
                    "legitimacy_score": legitimacy_score,
                    "attack_findings": [],
                    "legitimacy_findings": legitimacy_findings,
                    "confidence": 0.99,
                }

        # ---- Check absolute phishing rules ----
        for pattern, description in self.absolute_phishing_rules:
            if re.search(pattern, text):
                attack_score = 1.0  # MAXIMUM PHISHING CONFIDENCE
                attack_findings.append(f"ABSOLUTE PHISHING RULE: {description}")
                
                return {
                    "engine_name": "Hard Rules Engine",
                    "attack_score": attack_score,
                    "legitimacy_score": 0.0,
                    "attack_findings": attack_findings,
                    "legitimacy_findings": [],
                    "confidence": 0.99,
                }

        # ---- Check strong phishing rules ----
        for pattern, description in self.strong_phishing_rules:
            if re.search(pattern, text):
                attack_score = max(attack_score, 0.85)
                attack_findings.append(f"STRONG PHISHING RULE: {description}")

        # ---- Check for demo/fake service patterns ----
        fake_service_patterns = [
            (r'demo[\-\.].*(?:portal|service|app)', "Demo service portal"),
            (r'.*demo.*alert.*', "Demo alert system"),
            (r'preview\?id=\d+', "Preview endpoint with ID tracking"),
            (r'user/preview\?id=', "User preview tracking endpoint"),
        ]

        for pattern, description in fake_service_patterns:
            if re.search(pattern, text):
                attack_score = max(attack_score, 0.80)
                attack_findings.append(f"FAKE SERVICE DETECTED: {description}")

        # ---- Check for combination of red flags ----
        red_flag_count = 0
        if re.search(r'(?:verify|confirm)', text):
            red_flag_count += 1
        if re.search(r'(?:urgent|immediately|now)', text):
            red_flag_count += 1
        if re.search(r'(?:otp|code|password)', text):
            red_flag_count += 1
        if url and not url.startswith('https'):
            red_flag_count += 1
        if re.search(r'http.*?[a-z0-9]{8,}', url.lower() if url else ""):
            red_flag_count += 1

        if red_flag_count >= 3:
            attack_score = max(attack_score, 0.75)
            attack_findings.append(f"Multiple red flags detected ({red_flag_count})")

        # Normalize
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)

        return {
            "engine_name": "Hard Rules Engine",
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "attack_findings": attack_findings,
            "legitimacy_findings": legitimacy_findings,
            "confidence": 0.92 if attack_findings else 0.70,
        }
