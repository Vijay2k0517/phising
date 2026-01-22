"""
OTP Verification Phishing Engine
Detects OTP scams and verification phishing attempts
- OTP code patterns
- Verification language + URLs
- Time-sensitive OTP language
- Common OTP phishing combinations
"""

import re
from typing import Dict, List


class OTPPhishingEngine:
    def __init__(self):
        # OTP patterns
        self.otp_patterns = [
            r'\botp\b.*?(\d{4,6})',
            r'code.*?(\d{4,6})',
            r'verification\s*(?:code|otp).*?(\d{4,6})',
            r'your\s+(?:otp|code|verification).*?:\s*(\d{4,6})',
        ]

        # Phishing OTP language
        self.otp_phishing_phrases = [
            r'your\s+otp\s+(?:for|is)',
            r'verification\s+code',
            r'do\s+not\s+share.*?otp',
            r'valid\s+for\s+\d+\s+(?:minutes?|hours?)',
            r'otp.*?expires?',
            r'confirm\s+otp',
            r'enter\s+otp',
            r'otp.*?(?:now|immediately)',
        ]

        # Services commonly impersonated
        self.impersonated_services = [
            'google', 'facebook', 'amazon', 'paypal', 'apple', 'microsoft',
            'twitter', 'instagram', 'linkedin', 'whatsapp', 'uber', 'ola',
            'bank', 'irs', 'airline', 'delivery', 'courier'
        ]

        # Suspicious URL keywords in OTP context
        self.suspicious_otp_urls = [
            'verify', 'confirm', 'validate', 'check', 'alert', 'action',
            'urgent', 'security', 'suspicious', 'activity', 'unauthorized'
        ]

    async def analyze(self, content: str = "", url: str = "") -> Dict:
        """
        Detect OTP phishing attempts
        """
        if not content and not url:
            return {
                "engine_name": "OTP Phishing Engine",
                "attack_score": 0.0,
                "legitimacy_score": 0.1,
                "attack_findings": [],
                "legitimacy_findings": ["No content or URL provided"],
                "confidence": 0.80,
            }

        attack_findings = []
        legitimacy_findings = []
        attack_score = 0.0
        legitimacy_score = 0.0

        text = (content + " " + url).lower()

        # ---- Check for OTP presence ----
        has_otp = False
        for pattern in self.otp_patterns:
            if re.search(pattern, text):
                has_otp = True
                attack_findings.append("OTP code detected in message")
                break

        if not has_otp:
            legitimacy_findings.append("No OTP patterns detected")
            return {
                "engine_name": "OTP Phishing Engine",
                "attack_score": 0.0,
                "legitimacy_score": legitimacy_score + 0.1,
                "attack_findings": [],
                "legitimacy_findings": legitimacy_findings,
                "confidence": 0.70,
            }

        # OTP detected - now check if it's a phishing attempt
        attack_score = 0.10  # Base score for having OTP

        # ---- Check for phishing OTP language ----
        for phrase in self.otp_phishing_phrases:
            if re.search(phrase, text):
                attack_score += 0.20
                attack_findings.append(f"Phishing OTP language detected: {phrase}")

        # ---- Check for time-sensitive language ----
        if re.search(r'valid\s+for\s+\d+\s+(?:minutes?|hours?)', text):
            attack_score += 0.25
            attack_findings.append("Time-pressure language with OTP (urgency exploitation)")

        # ---- Check for service impersonation ----
        for service in self.impersonated_services:
            if service in text:
                # Check context: is it requesting verification?
                if any(keyword in text for keyword in ['verify', 'confirm', 'validate', 'secure']):
                    attack_score += 0.30
                    attack_findings.append(f"Possible {service} service impersonation with verification request")
                    break

        # ---- Check for suspicious URL in OTP message ----
        if url:
            url_lower = url.lower()
            for suspicious_kw in self.suspicious_otp_urls:
                if suspicious_kw in url_lower:
                    attack_score += 0.25
                    attack_findings.append(f"Suspicious URL keyword with OTP: {suspicious_kw}")

        # ---- Check for "do not share" language ----
        if re.search(r'do\s+not\s+share', text):
            if attack_score > 0.30:  # Only suspicious if other indicators present
                attack_findings.append("'Do not share' warning often used in phishing")
            else:
                legitimacy_score += 0.10
                legitimacy_findings.append("Proper security warning included")

        # ---- Multiple OTP codes = suspicious ----
        otp_codes = re.findall(r'\d{4,6}', text)
        if len(otp_codes) > 1:
            attack_score += 0.15
            attack_findings.append("Multiple OTP codes in single message (unusual)")

        # Normalize scores
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)

        return {
            "engine_name": "OTP Phishing Engine",
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "attack_findings": attack_findings,
            "legitimacy_findings": legitimacy_findings,
            "confidence": 0.85,
        }
