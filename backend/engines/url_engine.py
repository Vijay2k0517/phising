"""
PHASE 1: URL Engine - Threat AI
Detects malicious URLs: lookalike domains, homoglyphs, shortened URLs, unsafe HTTPS,
domain-age heuristics, punycode. No network calls. Deterministic only.
"""

import re
import math
from typing import List, Dict
from urllib.parse import urlparse


class URLEngine:
    def __init__(self):
        self.legitimate_domains = {
            'google.com', 'facebook.com', 'amazon.com', 'paypal.com',
            'microsoft.com', 'apple.com', 'netflix.com', 'linkedin.com',
            'apple.com', 'twitter.com', 'instagram.com', 'github.com',
            'stackoverflow.com', 'reddit.com'
        }

        self.suspicious_tlds = {
            '.tk', '.ml', '.ga', '.cf', '.gq',
            '.xyz', '.top', '.work', '.click', '.zip',
            '.webcam', '.download', '.review', '.accountant'
        }

        self.url_shorteners = {
            'bit.ly', 'tinyurl.com', 't.co',
            'goo.gl', 'ow.ly', 'is.gd', 'short.link',
            'link.shortener', 'turl.ca', 'v.gd', 'tiny.cc',
            'short.st', 'shorte.st', 'clck.ru', 'buff.ly',
            'adf.ly', 'j.mp', 'lnk.co', 'cur.lv', 'linkbucks.com',
            'su.pr', 'tr.im', 'twurl.nl', 'twiturl.de', 'snurl.com',
            'xr.com', 'smallurl.com', 'go2.me', 'fwdurl.net',
            'ur.ly', 'zi.ma', 'zippy.link', 'shrink.me',
        }

        # Common lookalike substitutions
        self.lookalike_patterns = {
            'paypal': ['paypa1', 'paypai', 'paypa11', 'paypa1.com', 'p4yp41'],
            'amazon': ['amaz0n', 'arnazon', 'arnaz0n', 'amzon'],
            'google': ['g00gle', 'gooogle', 'goog1e', 'g0ogle'],
            'microsoft': ['micros0ft', 'rnicrosoft', 'microsot'],
            'apple': ['app1e', 'appl3', 'appel'],
            'facebook': ['fac3book', 'faceb00k', 'fb.com'],
            'instagram': ['instagra1', 'instragam'],
            'twitter': ['tw1tter', 'twiiter'],
        }

        # Homoglyphs: visually similar characters (ASCII-safe, no unicode)
        # Examples: 0 vs O, 1 vs l, 5 vs S, 8 vs B
        self.homoglyph_map = {
            '0': ['o', 'O'],
            '1': ['l', 'I', 'i'],
            '5': ['s', 'S'],
            '8': ['b', 'B'],
        }

    # ============ MAIN ENTRY ============
    async def analyze(self, content: str, mode: str = "general") -> Dict:
        """
        Analyze URLs in content for attacker patterns.
        Returns attack_score (0-1) and findings.
        """
        urls = self._extract_urls(content)
        attack_findings: List[str] = []
        legitimacy_findings: List[str] = []
        attack_score = 0.0
        legitimacy_score = 0.0

        # URL mode but no URL found
        if mode == "url" and not urls:
            attack_score = 0.60
            attack_findings.append("URL mode selected but no valid URL detected")
            return {
                "engine_name": "URL Engine (Phase 1: Threat AI)",
                "attack_score": attack_score,
                "legitimacy_score": 0.0,
                "attack_findings": attack_findings,
                "legitimacy_findings": [],
                "confidence": 0.85,
            }

        if not urls:
            # No URLs = safer (legitimacy score)
            legitimacy_score = 0.20
            legitimacy_findings.append("No suspicious URLs found")
            return {
                "engine_name": "URL Engine (Phase 1: Threat AI)",
                "attack_score": 0.0,
                "legitimacy_score": legitimacy_score,
                "attack_findings": [],
                "legitimacy_findings": legitimacy_findings,
                "confidence": 0.70,
            }

        # Analyze each URL
        for url in urls[:5]:  # Limit to first 5 URLs
            url_attack_score = self._analyze_single_url(url, attack_findings)
            attack_score += url_attack_score

        # Cap attack score at 1.0
        attack_score = min(attack_score / len(urls) if urls else 0, 1.0)

        # Legitimacy: if all URLs pass basic checks
        if attack_score < 0.3:
            legitimacy_score = 0.40
            legitimacy_findings.append("URLs appear legitimate")

        return {
            "engine_name": "URL Engine (Phase 1: Threat AI)",
            "attack_score": round(attack_score, 3),
            "legitimacy_score": round(legitimacy_score, 3),
            "attack_findings": attack_findings,
            "legitimacy_findings": legitimacy_findings,
            "confidence": 0.90,
        }

    # ============ URL EXTRACTION ============
    def _extract_urls(self, content: str) -> List[str]:
        """Extract URLs from content"""
        pattern = r'(https?://[^\s<>"\']+|www\.[^\s<>"\']+)'
        urls = re.findall(pattern, content.lower())
        return list(dict.fromkeys(urls))  # Remove duplicates

    # ============ SINGLE URL ANALYSIS ============
    def _analyze_single_url(self, url: str, findings: List[str]) -> float:
        """Analyze a single URL for attack patterns"""
        score = 0.0

        if not url:
            return 0.0

        # Normalize URL
        if not url.startswith(("http://", "https://")):
            url = "http://" + url

        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
        except Exception:
            return 0.5  # Unparseable URL = suspicious

        if not domain:
            return 0.5

        # ---- IP-based URL ----
        if re.match(r'^\d{1,3}(\.\d{1,3}){3}', domain):
            score += 0.40
            findings.append("IP-based URL detected (high risk)")

        # ---- Suspicious TLD ----
        if any(domain.endswith(tld) for tld in self.suspicious_tlds):
            score += 0.30
            findings.append(f"High-risk TLD detected in {domain}")

        # ---- URL Shortener (CRITICAL - VERY HIGH RISK) ----
        if any(shortener in domain for shortener in self.url_shorteners):
            score += 0.85  # AGGRESSIVE: URL shorteners are extremely suspicious
            findings.append("CRITICAL: URL shortener detected - destination is hidden (classic phishing technique)")
            return min(score, 1.0)  # Return immediately with high score

        # ---- Lookalike Domain Detection ----
        lookalike_score = self._check_lookalike(domain, findings)
        score += lookalike_score

        # ---- Homoglyph Detection ----
        homoglyph_score = self._check_homoglyph(domain, findings)
        score += homoglyph_score

        # ---- Punycode Detection ----
        if 'xn--' in domain:
            score += 0.20
            findings.append("Punycode domain detected (unicode obfuscation)")

        # ---- Excessive Subdomains ----
        subdomain_count = domain.count('.')
        if subdomain_count > 3:
            score += 0.15
            findings.append("Excessive subdomains detected")

        # ---- Hyphen Abuse (machine-generated) ----
        if domain.count('-') >= 3:
            score += 0.20
            findings.append("Hyphen abuse detected (machine-generated pattern)")

        # ---- High Entropy (random-looking) ----
        if self._high_entropy(domain):
            score += 0.25
            findings.append("High entropy domain (AI-generated or randomized)")

        # ---- Unsafe HTTPS (HTTP instead) ----
        if parsed.scheme == 'http' and not domain.startswith('localhost'):
            score += 0.10
            findings.append("Unencrypted HTTP used (no HTTPS)")

        # ---- Domain age heuristic (static, no network) ----
        # New-looking domains are more suspicious
        if self._looks_new_domain(domain):
            score += 0.15
            findings.append("Domain structure suggests recent creation")

        return min(score, 1.0)

    # ============ LOOKALIKE DETECTION ============
    def _check_lookalike(self, domain: str, findings: List[str]) -> float:
        """Detect lookalike domains mimicking legitimate brands"""
        score = 0.0

        for legit_brand, fake_patterns in self.lookalike_patterns.items():
            for fake in fake_patterns:
                if fake in domain:
                    findings.append(
                        f"Look-alike domain detected: '{fake}' mimicking '{legit_brand}'"
                    )
                    return 0.35

        # Check if domain contains legitimate brand but isn't the official domain
        for legit_domain in self.legitimate_domains:
            legit_base = legit_domain.split('.')[0]
            if legit_base in domain and legit_domain not in domain:
                findings.append(f"Domain contains '{legit_base}' but isn't official")
                score += 0.28

        return score

    # ============ HOMOGLYPH DETECTION ============
    def _check_homoglyph(self, domain: str, findings: List[str]) -> float:
        """Detect homoglyph substitutions (0/O, 1/l, 5/S, 8/B)"""
        score = 0.0

        for legit_domain in self.legitimate_domains:
            legit_base = legit_domain.split('.')[0]

            # Check if domain is visually similar to legitimate domain
            if self._is_homoglyph_variant(legit_base, domain.split('.')[0]):
                findings.append(f"Homoglyph variant detected mimicking {legit_domain}")
                return 0.30

        return score

    def _is_homoglyph_variant(self, legit: str, domain_part: str) -> bool:
        """Check if domain_part is a homoglyph variant of legit"""
        if len(legit) != len(domain_part):
            return False

        differences = 0
        for c1, c2 in zip(legit, domain_part):
            if c1 != c2:
                # Check if homoglyph map matches
                if c1 in self.homoglyph_map and c2 in self.homoglyph_map[c1]:
                    differences += 1
                else:
                    return False

        return 0 < differences <= 3  # 1-3 homoglyph substitutions

    # ============ ENTROPY CHECK ============
    def _high_entropy(self, text: str) -> bool:
        """Check if text has high entropy (randomness)"""
        if len(text) < 8:
            return False

        char_counts = {}
        for c in text:
            if c.isalnum() or c == '-':
                char_counts[c] = char_counts.get(c, 0) + 1

        if not char_counts:
            return False

        probabilities = [count / len(text) for count in char_counts.values()]
        entropy = -sum(p * math.log2(p) for p in probabilities if p > 0)

        # High entropy = more random = suspicious
        return entropy > 4.2

    # ============ NEW DOMAIN HEURISTIC ============
    def _looks_new_domain(self, domain: str) -> bool:
        """
        Heuristic: domains that look newly created.
        No network calls - uses only static patterns.
        """
        # Random character sequences, numeric prefixes, etc.
        if re.search(r'^\d+[-]', domain):
            return True
        if re.search(r'[0-9]{4,}', domain):  # Many numbers
            return True
        if len(domain.split('-')) > 4:  # Too many hyphens
            return True
        return False
