"""
UPGRADED URL ENGINE - Advanced URL Phishing Detection
Detects shorteners, homoglyphs, IP addresses, malicious TLDs, redirect chains, etc.
"""

import re
import logging
from urllib.parse import urlparse
from typing import Dict, Any

logger = logging.getLogger(__name__)


class UpgradedURLEngine:
    """
    Advanced URL analysis for phishing detection
    """
    
    def __init__(self):
        # URL SHORTENERS (guaranteed phishing)
        self.shorteners = {
            "bit.ly", "tinyurl.com", "short.link", "ow.ly", "is.gd",
            "goo.gl", "adf.ly", "t.co", "ent.ly", "youtu.be",
            "lnkd.in", "surl.hu", "tiny.cc", "waa.ai", "s.id",
            "buff.ly", "clk.im", "tr.im", "short.st", "shortened.me",
            "amzn.to", "bitly", "shortened", "shorten", "link",
        }
        
        # MALICIOUS TLDS
        self.malicious_tlds = {
            ".tk", ".ml", ".ga", ".cf", ".top", ".click", ".download",
            ".stream", ".win", ".site", ".online", ".space", ".host",
            ".monster", ".loan", ".date", ".review", ".trade",
            ".xyz", ".date", ".review", ".church", ".dev", ".pw",
        }
        
        # SAFE/TRUSTED TLDS
        self.safe_tlds = {
            ".com", ".org", ".net", ".gov", ".edu", ".co.uk", ".co",
            ".io", ".ac", ".mil", ".info", ".biz", ".us", ".ca", ".de",
        }
        
        # VERIFIED DOMAINS
        self.verified_domains = {
            "paypal.com", "amazon.com", "google.com", "facebook.com",
            "microsoft.com", "apple.com", "instagram.com", "twitter.com",
            "linkedin.com", "github.com", "stackoverflow.com", "reddit.com",
            "wikipedia.org", "youtube.com", "gmail.com", "outlook.com",
        }
        
        # PHISHING INDICATORS IN URLs
        self.phishing_url_patterns = [
            r"(?:verify|confirm|validate|check|alert|action|urgent|security)",
            r"(?:user|login|signin|account|profile|verify|authenticate)",
            r"(?:update|confirm|validate|reactivate|reset|recovery)",
            r"(?:suspended|blocked|locked|flagged|limited|restricted)",
            r"(?:payment|billing|invoice|card|transaction|account)",
            r"(?:click|tap|press|select|go|download|install)",
        ]

    def is_shortened_url(self, url: str) -> bool:
        """Check if URL is a shortener"""
        domain = urlparse(url).netloc.lower().replace("www.", "")
        return any(shortener in domain for shortener in self.shorteners)

    def is_ip_url(self, url: str) -> bool:
        """Check if URL uses IP address instead of domain"""
        return bool(re.search(r"\d+\.\d+\.\d+\.\d+", url))

    def has_homoglyph(self, domain: str) -> bool:
        """Detect homoglyph/lookalike characters"""
        homoglyphs = {
            "l": ["1", "I", "|"],
            "o": ["0"],
            "a": ["@"],
            "e": ["3"],
            "s": ["5"],
            "b": ["8"],
            "g": ["q"],
        }
        
        for char, lookalikes in homoglyphs.items():
            if any(lookalike in domain for lookalike in lookalikes):
                return True
        return False

    def check_punycode(self, domain: str) -> bool:
        """Detect punycode/unicode attacks"""
        return "xn--" in domain or any(ord(c) > 127 for c in domain)

    def count_subdomains(self, domain: str) -> int:
        """Count number of subdomains"""
        return domain.count(".") - 1

    async def analyze(self, text: str, url: str = "", mode: str = "url") -> Dict[str, Any]:
        """
        Analyze URL for phishing indicators
        """
        attack_score = 0.0
        findings = []
        
        # Extract URL from text if not provided
        if not url and mode == "general":
            url_match = re.search(r"https?://\S+", text)
            url = url_match.group(0) if url_match else ""
        
        if not url:
            return {
                "attack_score": 0.0,
                "legitimacy_score": 1.0,
                "attack_findings": [],
                "legitimacy_findings": ["No URL to analyze"]
            }
        
        url_lower = url.lower()
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace("www.", "")
        
        # 1. URL SHORTENER DETECTION (HARD RULE)
        if self.is_shortened_url(url):
            attack_score += 0.95
            findings.append(f"URL shortener detected: {domain} - HIGH RISK")
        
        # 2. IP-ADDRESS URL (HARD RULE)
        elif self.is_ip_url(url):
            attack_score += 0.90
            findings.append("IP-based URL detected (instead of domain name) - HIGH RISK")
        
        # 3. PUNYCODE/UNICODE ATTACK (HARD RULE)
        elif self.check_punycode(domain):
            attack_score += 0.85
            findings.append("Punycode/Unicode domain detected - HIGH RISK")
        
        # 4. MALICIOUS TLD
        else:
            tld = "." + domain.split(".")[-1]
            if tld in self.malicious_tlds:
                attack_score += 0.35
                findings.append(f"Malicious TLD detected: {tld}")
            elif tld in self.safe_tlds:
                attack_score -= 0.10  # Legitimacy boost
        
        # 5. VERIFIED DOMAIN CHECK
        if domain in self.verified_domains or any(domain.endswith(vd) for vd in self.verified_domains):
            attack_score -= 0.20
            findings.append(f"Verified domain: {domain}")
        
        # 6. SUBDOMAIN ANALYSIS
        subdomain_count = self.count_subdomains(domain)
        if subdomain_count > 3:
            attack_score += 0.15
            findings.append(f"Excessive subdomains detected ({subdomain_count})")
        
        # 7. HOMOGLYPH/LOOKALIKE DETECTION
        if self.has_homoglyph(domain):
            attack_score += 0.25
            findings.append("Homoglyph/lookalike characters detected")
        
        # 8. DEMO/TEST/STAGING DOMAIN
        if re.search(r"(?:demo|test|staging|preview|dev|sandbox|fake|sample)", domain):
            attack_score += 0.40
            findings.append("Demo/Test/Staging domain detected")
        
        # 9. SUSPICIOUS PATH PATTERNS
        if parsed.path:
            suspicious_paths = [
                r"/(?:verify|confirm|validate|update|check)",
                r"/(?:login|signin|account|user|admin)",
                r"/(?:payment|billing|card|transaction)",
                r"/(?:alert|action|urgent|security)",
                r"/(?:user|preview|id)=\d+",  # Tracking IDs
            ]
            for pattern in suspicious_paths:
                if re.search(pattern, parsed.path, re.IGNORECASE):
                    attack_score += 0.12
                    findings.append(f"Suspicious URL path detected: {parsed.path[:50]}")
                    break
        
        # 10. EXCESSIVE QUERY PARAMETERS
        if parsed.query:
            param_count = parsed.query.count("&") + 1
            if param_count > 5:
                attack_score += 0.15
                findings.append(f"Excessive query parameters ({param_count})")
            
            # Check for tracking/redirect parameters
            if re.search(r"(?:redirect|url|link|goto|return|ref|source)", parsed.query, re.IGNORECASE):
                attack_score += 0.12
                findings.append("Redirect/tracking parameters detected")
        
        # 11. HTTPS CHECK
        if not url.startswith("https://"):
            attack_score += 0.10
            findings.append("Non-HTTPS URL (no encryption)")
        
        # 12. DOMAIN LENGTH (very long domains suspicious)
        if len(domain) > 50:
            attack_score += 0.12
            findings.append(f"Unusually long domain ({len(domain)} chars)")
        
        # 13. SPECIAL CHARACTERS
        if "@" in url and not url.startswith("mailto:"):
            attack_score += 0.30
            findings.append("@ symbol in URL (phishing technique)")
        
        # 14. NUMERIC DOMAIN
        if domain.replace(".", "").isdigit():
            attack_score += 0.25
            findings.append("Numeric-only domain")
        
        # Normalize score
        attack_score = max(0.0, min(attack_score, 1.0))
        legitimacy_score = 1.0 - attack_score if attack_score <= 0.5 else 0.0
        
        if not findings:
            findings.append("URL structure appears normal")
            legitimacy_score = 0.95
        
        return {
            "attack_score": attack_score,
            "legitimacy_score": legitimacy_score,
            "attack_findings": findings[:4],
            "legitimacy_findings": [] if attack_score > 0.3 else ["URL passes basic validation"]
        }


# Singleton instance
url_engine = UpgradedURLEngine()


async def analyze(text: str, url: str = "", mode: str = "general") -> Dict[str, Any]:
    """
    Public interface for upgraded URL analysis
    """
    return await url_engine.analyze(text, url, mode)
