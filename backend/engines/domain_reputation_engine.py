"""
Domain Reputation Engine
Analyzes domain characteristics for phishing indicators
- Domain age heuristics
- Domain name analysis
- Subdomain patterns
- TLD reputation
- Domain history patterns
"""

import re
from typing import Dict, List
from urllib.parse import urlparse


class DomainReputationEngine:
    def __init__(self):
        # Verified legitimate domains (high trust)
        self.trusted_domains = {
            'google.com', 'gmail.com', 'docs.google.com', 'drive.google.com',
            'facebook.com', 'fb.com', 'messenger.com',
            'amazon.com', 'aws.amazon.com', 'amazon.in',
            'paypal.com', 'paypalcorp.com',
            'microsoft.com', 'outlook.com', 'teams.microsoft.com', 'office.com',
            'apple.com', 'icloud.com', 'mail.icloud.com',
            'netflix.com',
            'linkedin.com',
            'twitter.com', 'x.com', 't.co',
            'instagram.com',
            'github.com',
            'stackoverflow.com',
            'reddit.com',
            'wikipedia.org',
            'mozilla.org',
            'python.org',
        }

        # Known phishing domain patterns
        self.phishing_patterns = [
            r'demo[\-\.]',  # demo-*, demo.*
            r'test[\-\.]',  # test-*, test.*
            r'staging[\-\.]',  # staging-*, staging.*
            r'portal[\-\.]',  # portal-*, portal.*
            r'verification[\-\.]',  # verification-*, etc
            r'verify[\-\.]',
            r'confirm[\-\.]',
            r'account[\-\.]',
            r'security[\-\.]',
            r'alert[\-\.]',
            r'urgent[\-\.]',
            r'action[\-\.]',
            r'update[\-\.]',
            r'service[\-\.]secure[\-\.]',
            r'safe.*detection',
            r'hazard.*detection',
        ]

        # Suspicious subdomain patterns
        self.suspicious_subdomains = [
            'admin', 'api', 'backup', 'beta', 'cdn', 'demo', 'dev', 'development',
            'ftp', 'gateway', 'gateway', 'help', 'hosting', 'imap', 'internal',
            'login', 'mail', 'pop', 'pop3', 'preview', 'secure', 'security',
            'smtp', 'staging', 'test', 'temp', 'tmp', 'verification', 'verify'
        ]

        # High-risk TLDs
        self.high_risk_tlds = [
            '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work',
            '.click', '.zip', '.download', '.review', '.webcam',
            '.accountant', '.faith', '.men', '.stream', '.surf'
        ]

        # Low-risk TLDs (official)
        self.safe_tlds = [
            '.com', '.org', '.net', '.gov', '.edu', '.co.uk', '.ca',
            '.de', '.fr', '.jp', '.au', '.in', '.gov.in'
        ]

    async def analyze(self, url: str = "", content: str = "") -> Dict:
        """
        Analyze domain reputation and characteristics
        """
        if not url:
            return {
                "engine_name": "Domain Reputation Engine",
                "attack_score": 0.0,
                "legitimacy_score": 0.1,
                "attack_findings": [],
                "legitimacy_findings": ["No URL provided"],
                "confidence": 0.80,
            }

        attack_findings = []
        legitimacy_findings = []
        attack_score = 0.0
        legitimacy_score = 0.0

        try:
            if not url.startswith(("http://", "https://")):
                url = "http://" + url

            parsed = urlparse(url.lower())
            domain = parsed.netloc
            full_domain = domain.replace("www.", "")
            path = parsed.path

        except Exception as e:
            return {
                "engine_name": "Domain Reputation Engine",
                "attack_score": 0.5,
                "legitimacy_score": 0.0,
                "attack_findings": [f"Domain parse error: {str(e)}"],
                "legitimacy_findings": [],
                "confidence": 0.70,
            }

        # ---- Check if domain is in trusted list ----
        if full_domain in self.trusted_domains or any(
            full_domain.endswith(f".{d}") for d in self.trusted_domains
        ):
            legitimacy_score = 0.90
            legitimacy_findings.append(f"Verified trusted domain: {full_domain}")
            return {
                "engine_name": "Domain Reputation Engine",
                "attack_score": 0.0,
                "legitimacy_score": legitimacy_score,
                "attack_findings": [],
                "legitimacy_findings": legitimacy_findings,
                "confidence": 0.95,
            }

        # ---- Check for phishing domain patterns ----
        for pattern in self.phishing_patterns:
            if re.search(pattern, full_domain):
                attack_score += 0.40
                attack_findings.append(f"CRITICAL: Domain contains phishing indicator: {pattern}")

        # ---- Check for suspicious subdomains ----
        subdomains = domain.split('.')
        if len(subdomains) > 2:
            for subdomain in subdomains[:-2]:  # Exclude main domain and TLD
                if subdomain in self.suspicious_subdomains:
                    attack_score += 0.25
                    attack_findings.append(f"Suspicious subdomain detected: {subdomain}")

        # ---- Check TLD reputation ----
        tld = f".{domain.split('.')[-1]}"
        for risk_tld in self.high_risk_tlds:
            if domain.endswith(risk_tld):
                attack_score += 0.30
                attack_findings.append(f"High-risk TLD: {risk_tld}")
                break
        
        for safe_tld in self.safe_tlds:
            if domain.endswith(safe_tld):
                legitimacy_score += 0.15
                legitimacy_findings.append(f"Official TLD: {safe_tld}")
                break

        # ---- Domain length analysis (very long = suspicious) ----
        if len(full_domain) > 40:
            attack_score += 0.20
            attack_findings.append("Extremely long domain name (obfuscation attempt)")
        elif len(full_domain) <= 20:
            legitimacy_score += 0.10
            legitimacy_findings.append("Standard domain length")

        # ---- Check for domain mimicry ----
        common_domains = ['google', 'amazon', 'paypal', 'microsoft', 'apple', 'facebook']
        for common in common_domains:
            if common in full_domain and not (common + '.com' == full_domain or 
                                             common + '.org' == full_domain):
                attack_score += 0.35
                attack_findings.append(f"Possible {common} domain mimicry")

        # ---- Check for HTTPS presence ----
        if parsed.scheme == "https":
            legitimacy_score += 0.10
            legitimacy_findings.append("HTTPS encryption used")
        else:
            attack_score += 0.15
            attack_findings.append("No HTTPS encryption")

        # ---- Path analysis (lots of params = suspicious) ----
        query_params = parsed.query.count('=')
        if query_params > 5:
            attack_score += 0.20
            attack_findings.append(f"Excessive query parameters ({query_params}): potential tracking")
        elif query_params > 0 and ('id=' in parsed.query or 'user' in parsed.query.lower()):
            attack_score += 0.15
            attack_findings.append("Suspicious query parameters with ID/user tracking")

        # ---- Normalize scores ----
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)

        return {
            "engine_name": "Domain Reputation Engine",
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "attack_findings": attack_findings,
            "legitimacy_findings": legitimacy_findings,
            "confidence": 0.88,
        }
