import re
from urllib.parse import urlparse
from typing import Dict

# Comprehensive whitelist - verified legitimate domains
WHITELIST = [
    "google.com", "www.google.com", "gmail.com", "docs.google.com",
    "amazon.com", "amazon.in", "gov.in", "fb.com", "facebook.com",
    "paypal.com", "microsoft.com", "apple.com", "netflix.com",
    "linkedin.com", "twitter.com", "instagram.com", "github.com",
    "outlook.com", "teams.microsoft.com", "aws.amazon.com",
    "icloud.com", "wikipedia.org", "stackoverflow.com"
]

# URL Shortener domains - ALWAYS PHISHING
URL_SHORTENERS = [
    'bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly', 'is.gd',
    'short.link', 'turl.ca', 'v.gd', 'tiny.cc', 'short.st',
    'adf.ly', 'j.mp', 'lnk.co', 'cur.lv', 'linkbucks.com'
]

SUSPICIOUS_TLDS = [
    '.xyz', '.tk', '.ml', '.ga', '.cf', '.top', '.click', '.zip',
    '.download', '.review', '.work', '.webcam', '.accountant'
]

# Brands commonly impersonated in phishing
PROTECTED_BRANDS = [
    'paypal', 'amazon', 'google', 'microsoft', 'apple', 'facebook',
    'twitter', 'instagram', 'netflix', 'bank', 'irs', 'chase'
]

# Phishing URL patterns
PHISHING_PATTERNS = [
    r'verify[\w-]*account',
    r'confirm[\w-]*identity',
    r'update[\w-]*payment',
    r'reset[\w-]*password',
    r'-verify-',
    r'-confirm-',
    r'-login-',
]

async def analyze(url: str, mode: str = 'url') -> Dict:
    """
    Enhanced URL trust analysis with aggressive phishing detection
    CRITICAL: URL shorteners = PHISHING
    """
    findings = []
    attack_findings = []
    legitimacy_findings = []
    score = 0
    attack_score = 0.0
    legitimacy_score = 0.0
    
    try:
        if not url.startswith(("http://", "https://")):
            url = "http://" + url
            
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        full_url = f"{domain}{parsed.path}".lower()

        # ---- CRITICAL: Check for URL shorteners (INSTANT PHISHING) ----
        for shortener in URL_SHORTENERS:
            if shortener in domain:
                attack_score = 0.95  # EXTREMELY HIGH
                attack_findings.append(f'CRITICAL: URL shortener {shortener} detected - classic phishing technique')
                return {
                    'engine_name': 'URL Trust Engine',
                    'attack_score': attack_score,
                    'legitimacy_score': 0.0,
                    'attack_findings': attack_findings,
                    'legitimacy_findings': [],
                    'findings': attack_findings,
                    'risk_score': 95,
                    'confidence': 0.98,
                }

        # ---- Whitelist check (high legitimacy) ----
        is_whitelisted = False
        for w in WHITELIST:
            if domain == w or domain.endswith(f".{w}"):
                is_whitelisted = True
                legitimacy_score = 0.90
                legitimacy_findings.append(f'Whitelisted domain: {domain}')
                break
        
        if is_whitelisted:
            return {
                'engine_name': 'URL Trust Engine',
                'attack_score': 0.0,
                'legitimacy_score': legitimacy_score,
                'attack_findings': [],
                'legitimacy_findings': legitimacy_findings,
                'findings': legitimacy_findings,
                'risk_score': 0,
                'confidence': 0.95,
            }

        # ---- Suspicious TLD ----
        for tld in SUSPICIOUS_TLDS:
            if domain.endswith(tld):
                attack_score += 0.40
                attack_findings.append(f'High-risk TLD: {tld}')

        # ---- IP-based URL ----
        if re.search(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", domain):
            attack_score += 0.50
            attack_findings.append('IP-based URL (bypasses domain reputation)')

        # ---- Brand impersonation ----
        for brand in PROTECTED_BRANDS:
            if brand in domain:
                # Check if it's likely impersonation (not exact match)
                if domain != f"{brand}.com" and not domain.endswith(f".{brand}.com"):
                    attack_score += 0.35
                    attack_findings.append(f'Possible {brand} impersonation detected')
                else:
                    legitimacy_score += 0.25
                    legitimacy_findings.append(f'Verified {brand} domain')

        # ---- Phishing URL patterns ----
        for pattern in PHISHING_PATTERNS:
            if re.search(pattern, full_url):
                attack_score += 0.25
                attack_findings.append(f'Phishing pattern detected: {pattern}')

        # ---- Unencrypted HTTP ----
        if parsed.scheme == 'http':
            attack_score += 0.15
            attack_findings.append('Unencrypted HTTP (no HTTPS)')

        # ---- Long URL (obfuscation attempt) ----
        if len(url) > 100:
            attack_score += 0.15
            attack_findings.append('Extremely long URL (possible obfuscation)')

        # Normalize scores
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)
        risk_score = max(0, min(100, int(attack_score * 100)))
        
        return {
            'engine_name': 'URL Trust Engine',
            'attack_score': attack_score,
            'legitimacy_score': legitimacy_score,
            'risk_score': int(risk_score),
            'findings': attack_findings or legitimacy_findings or ['Clean URL detected'],
            'attack_findings': attack_findings,
            'legitimacy_findings': legitimacy_findings,
            'confidence': 0.90,
        }
    except Exception as e:
        return {
            'engine_name': 'URL Trust Engine',
            'attack_score': 0.50,
            'legitimacy_score': 0.0,
            'risk_score': 50,
            'findings': [f'URL analysis failed: {str(e)}'],
            'attack_findings': [f'Error analyzing URL: {str(e)}'],
            'legitimacy_findings': [],
            'confidence': 0.60
        }
