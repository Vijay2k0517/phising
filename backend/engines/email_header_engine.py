"""
PHASE 1: Email Header Engine - Threat AI
Detects email spoofing and header manipulation.
Heuristic SPF/DKIM/DMARC checks (no network calls).
Deterministic, regex-driven only.
"""

import re
from typing import List, Dict, Optional


class EmailHeaderEngine:
    """Threat AI: Detects email spoofing and authentication failures"""

    def __init__(self):
        self.legitimate_domains = {
            'google.com', 'facebook.com', 'amazon.com', 'paypal.com',
            'microsoft.com', 'apple.com', 'linkedin.com', 'github.com'
        }

    async def analyze(
        self, content: str, mode: str = "general", headers: Optional[Dict[str, str]] = None
    ) -> Dict:
        """
        Analyze email headers for spoofing (Phase 1).
        Returns attack_score (0-1) and findings.
        Safe fallback if headers missing.
        """
        attack_findings: List[str] = []
        legitimacy_findings: List[str] = []
        attack_score = 0.0
        legitimacy_score = 0.0

        # If not email mode or no headers, return neutral
        if mode != "email" or not headers:
            legitimacy_findings.append("Email headers not available (not applicable)")
            return {
                "engine_name": "Email Header Engine (Phase 1: Threat AI)",
                "attack_score": 0.0,
                "legitimacy_score": 0.10,
                "attack_findings": [],
                "legitimacy_findings": legitimacy_findings,
                "confidence": 0.50,
            }

        headers_lower = {k.lower(): v.lower() for k, v in headers.items()}

        # ============ THREAT AI (Attack Score) ============

        # Check SPF/DKIM/DMARC heuristically
        auth_score, auth_findings = self._check_authentication_heuristic(headers_lower)
        attack_score += auth_score
        attack_findings.extend(auth_findings)

        # Check sender domain spoofing
        spoofing_score, spoofing_findings = self._check_sender_spoofing(headers_lower)
        attack_score += spoofing_score
        attack_findings.extend(spoofing_findings)

        # Check reply-to mismatch
        reply_score, reply_findings = self._check_reply_to_mismatch(headers_lower)
        attack_score += reply_score
        attack_findings.extend(reply_findings)

        # Check routing anomalies
        routing_score, routing_findings = self._check_routing_anomalies(headers_lower)
        attack_score += routing_score
        attack_findings.extend(routing_findings)

        # ============ DEFENDER AI (Legitimacy Score) ============

        # If all auth checks pass, boost legitimacy
        if len(auth_findings) == 0:
            legitimacy_score += 0.25
            legitimacy_findings.append("Email authentication checks passed")

        if len(spoofing_findings) == 0:
            legitimacy_score += 0.20
            legitimacy_findings.append("No sender domain spoofing detected")

        if len(reply_findings) == 0:
            legitimacy_score += 0.15
            legitimacy_findings.append("Reply-To address is consistent")

        if len(routing_findings) == 0:
            legitimacy_score += 0.10
            legitimacy_findings.append("Routing appears normal")

        # ============ NORMALIZE ============
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)

        return {
            "engine_name": "Email Header Engine (Phase 1: Threat AI)",
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "attack_findings": attack_findings,
            "legitimacy_findings": legitimacy_findings,
            "confidence": 0.85,
        }

    def _check_authentication_heuristic(self, headers: Dict[str, str]) -> tuple:
        """
        Heuristic SPF/DKIM/DMARC checks (no network lookup).
        Returns (score, findings).
        """
        findings: List[str] = []
        score = 0.0

        spf = headers.get("spf", "").lower()
        dkim = headers.get("dkim", "").lower()
        dmarc = headers.get("dmarc", "").lower()
        authentication_results = headers.get("authentication-results", "").lower()

        # SPF check
        if "fail" in spf or "softfail" in spf:
            score += 0.18
            findings.append("SPF check indicates authentication issue")
        elif "pass" in spf:
            # SPF passed, good sign
            pass

        # DKIM check
        if "fail" in dkim or "error" in dkim:
            score += 0.18
            findings.append("DKIM signature verification issue detected")
        elif "pass" in dkim:
            # DKIM passed
            pass

        # DMARC check
        if "fail" in dmarc or "quarantine" in dmarc:
            score += 0.15
            findings.append("DMARC policy check failed")
        elif "pass" in dmarc:
            # DMARC passed
            pass

        # General authentication-results
        if "fail" in authentication_results and len(findings) == 0:
            score += 0.10
            findings.append("General authentication failure indicated")

        return score, findings

    def _check_sender_spoofing(self, headers: Dict[str, str]) -> tuple:
        """
        Check for sender domain spoofing.
        Returns (score, findings).
        """
        findings: List[str] = []
        score = 0.0

        from_header = headers.get("from", "")
        return_path = headers.get("return-path", "")
        sender = headers.get("sender", "")

        from_domain = self._extract_domain(from_header)
        return_domain = self._extract_domain(return_path)
        sender_domain = self._extract_domain(sender)

        # Domain mismatch
        if from_domain and return_domain and from_domain != return_domain:
            score += 0.15
            findings.append("From and Return-Path domains don't match")

        if from_domain and sender_domain and from_domain != sender_domain:
            score += 0.12
            findings.append("From and Sender domains don't match")

        # Lookalike/spoofing of legitimate domains
        for legit_domain in self.legitimate_domains:
            legit_base = legit_domain.split('.')[0]
            if from_domain and legit_base in from_domain and legit_domain not in from_domain:
                score += 0.20
                findings.append(
                    f"From domain mimics legitimate domain: {from_domain}"
                )
                break

        return score, findings

    def _check_reply_to_mismatch(self, headers: Dict[str, str]) -> tuple:
        """
        Check for Reply-To address mismatch with From.
        Returns (score, findings).
        """
        findings: List[str] = []
        score = 0.0

        from_header = headers.get("from", "")
        reply_to = headers.get("reply-to", "")

        if not reply_to:
            # No Reply-To is generally safe
            return 0.0, []

        from_domain = self._extract_domain(from_header)
        reply_domain = self._extract_domain(reply_to)

        if from_domain and reply_domain and from_domain != reply_domain:
            score += 0.12
            findings.append("Reply-To domain differs from From domain")

        return score, findings

    def _check_routing_anomalies(self, headers: Dict[str, str]) -> tuple:
        """
        Check for routing anomalies (hops, countries).
        Returns (score, findings).
        """
        findings: List[str] = []
        score = 0.0

        received = headers.get("received", "")
        x_originating_ip = headers.get("x-originating-ip", "")

        # Count Received hops (simple count)
        hop_count = received.count("from ") if received else 0
        if hop_count > 15:
            score += 0.10
            findings.append(f"Excessive routing hops ({hop_count})")

        # Check for TOR/Proxy indicators in headers
        if any(term in received for term in ["tor", "proxy", "vpn"]):
            score += 0.15
            findings.append("Email routed through anonymizer/proxy")

        # Check X-Originating-IP for suspicious IPs (simple heuristic)
        if x_originating_ip and re.match(r'(\d+\.\d+\.\d+\.\d+)', x_originating_ip):
            # Any public IP is suspicious (should ideally check private ranges)
            if not any(
                x_originating_ip.startswith(prefix)
                for prefix in ["192.168.", "10.", "172."]
            ):
                score += 0.08
                findings.append("Originating from suspicious IP address")

        return score, findings

    def _extract_domain(self, email_or_header: str) -> str:
        """Extract domain from email address or header string"""
        if not email_or_header:
            return ""
        # Try to extract domain from email address
        match = re.search(r'@([\w.-]+)', email_or_header)
        if match:
            return match.group(1)
        # Try to extract hostname from header
        match = re.search(r'\[([\w.-]+)\]', email_or_header)
        if match:
            return match.group(1)
        return ""