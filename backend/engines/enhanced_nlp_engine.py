"""
UPGRADED NLP ENGINE - 400+ Phishing Keywords
Detects psychological manipulation, fraud patterns, and phishing indicators
"""

import re
import logging
from typing import Dict, Any, List
from collections import Counter

logger = logging.getLogger(__name__)


class EnhancedNLPEngine:
    """
    Advanced NLP engine with 400+ phishing keywords and patterns
    """
    
    def __init__(self):
        # THREAT KEYWORDS (account compromise, suspension, legal action)
        self.threat_keywords = {
            "suspended": 0.18, "blocked": 0.18, "locked": 0.15, "disabled": 0.15,
            "terminated": 0.20, "closed": 0.15, "deactivated": 0.15, "frozen": 0.15,
            "violation": 0.18, "breach": 0.20, "compromised": 0.22, "hacked": 0.18,
            "unauthorized": 0.18, "illegal": 0.20, "fraudulent": 0.20, "suspicious": 0.16,
            "final warning": 0.22, "final notice": 0.22, "last notice": 0.20, "warning": 0.14,
            "security alert": 0.18, "alert": 0.12, "unusual activity": 0.18, "irregular activity": 0.16,
            "investigation": 0.18, "investigating": 0.18, "legal": 0.16, "lawsuit": 0.20,
            "police": 0.18, "court": 0.16, "authorities": 0.16, "fbi": 0.18,
            "reset password": 0.20, "verify account": 0.20, "confirm identity": 0.18,
            "immediate action": 0.18, "action required": 0.18, "act now": 0.18,
            "do not ignore": 0.18, "do not skip": 0.18, "must comply": 0.18,
        }
        
        # URGENCY KEYWORDS (time pressure)
        self.urgency_keywords = {
            "immediately": 0.16, "urgent": 0.16, "asap": 0.16, "right now": 0.16,
            "immediately": 0.16, "within 24 hours": 0.18, "within 48 hours": 0.18,
            "within 7 days": 0.14, "by today": 0.16, "by tomorrow": 0.14,
            "expires": 0.16, "expiration": 0.14, "expire": 0.14, "limited time": 0.18,
            "time sensitive": 0.16, "time-sensitive": 0.16, "don't delay": 0.16,
            "act fast": 0.16, "hurry": 0.14, "quick action": 0.16, "quickly": 0.12,
            "respond now": 0.16, "reply now": 0.14, "confirm now": 0.16,
            "verify now": 0.16, "update now": 0.16, "before it's too late": 0.18,
            "time running out": 0.18, "last chance": 0.18, "final call": 0.16,
            "countdown": 0.16, "clock is ticking": 0.18, "going fast": 0.14,
        }
        
        # FINANCIAL FRAUD KEYWORDS
        self.financial_keywords = {
            "refund": 0.14, "tax refund": 0.16, "lottery": 0.20, "won": 0.18,
            "winner": 0.18, "prize": 0.18, "prize money": 0.18, "winnings": 0.18,
            "claim": 0.14, "claim now": 0.16, "gift card": 0.18, "free gift": 0.18,
            "payment": 0.12, "pay": 0.10, "payment required": 0.14, "payment pending": 0.14,
            "invoice": 0.12, "invoice overdue": 0.16, "bill": 0.10, "billing": 0.10,
            "payment failed": 0.16, "declined": 0.14, "payment declined": 0.16,
            "billing issue": 0.14, "payment issue": 0.14, "update payment": 0.16,
            "credit card": 0.12, "card": 0.08, "debit card": 0.12, "bank": 0.08,
            "bank account": 0.12, "routing number": 0.18, "account number": 0.14,
            "wire transfer": 0.16, "money transfer": 0.16, "transfer funds": 0.16,
            "deposit": 0.10, "withdraw": 0.10, "atm": 0.08, "cryptocurrency": 0.16,
            "crypto": 0.14, "bitcoin": 0.14, "ethereum": 0.14, "wallet": 0.12,
            "reward": 0.14, "free reward": 0.16, "bonus": 0.14, "bonus money": 0.16,
            "cashback": 0.14, "commission": 0.12, "affiliate": 0.10, "referral": 0.10,
            "money": 0.08, "cash": 0.08, "dollar": 0.08, "euro": 0.08,
            "fee": 0.10, "processing fee": 0.16, "transaction fee": 0.12,
            "you have won": 0.20, "you won": 0.20, "congratulations": 0.14,
            "claim your": 0.16, "claim your reward": 0.18, "click to claim": 0.18,
        }
        
        # BANKING / CREDENTIAL THEFT KEYWORDS
        self.banking_keywords = {
            "account verification": 0.20, "verify account": 0.20, "account verify": 0.18,
            "confirm account": 0.18, "otp": 0.22, "one-time password": 0.22, "verification code": 0.20,
            "security code": 0.18, "secret code": 0.18, "pin": 0.18, "password": 0.16,
            "password reset": 0.18, "reset password": 0.18, "change password": 0.16,
            "kyc": 0.20, "kyc update": 0.20, "kyc verification": 0.20, "identity verification": 0.18,
            "verify identity": 0.18, "confirm identity": 0.18, "update profile": 0.14,
            "update details": 0.14, "update information": 0.14, "update your": 0.12,
            "login": 0.12, "sign in": 0.12, "sign into": 0.12, "authenticate": 0.14,
            "unauthorized transaction": 0.18, "suspicious transaction": 0.16, "fraudulent transaction": 0.18,
            "unusual login": 0.16, "unusual access": 0.16, "unauthorized access": 0.18,
            "security hold": 0.16, "hold": 0.08, "on hold": 0.10, "pending": 0.08,
            "bank alert": 0.18, "security alert": 0.18, "alert": 0.10, "notification": 0.08,
            "reactivate": 0.14, "activate account": 0.14, "enable account": 0.12,
            "2fa": 0.16, "two-factor": 0.16, "two factor authentication": 0.16,
            "do not share": 0.14, "never share": 0.14, "do not give": 0.14,
        }
        
        # DELIVERY / E-COMMERCE SCAMS
        self.delivery_keywords = {
            "package": 0.10, "shipment": 0.10, "delivery": 0.10, "parcel": 0.10,
            "shipped": 0.08, "tracking": 0.08, "track package": 0.10, "package on hold": 0.18,
            "held": 0.10, "on hold": 0.10, "delayed": 0.10, "delay": 0.08,
            "reschedule": 0.14, "reschedule delivery": 0.16, "reschedule delivery": 0.16,
            "delivery update": 0.12, "shipping update": 0.12, "delivery notification": 0.12,
            "delivery fee": 0.12, "shipping fee": 0.14, "fee required": 0.14,
            "customs": 0.12, "customs clearance": 0.14, "customs fee": 0.14,
            "import duty": 0.14, "duties": 0.12, "tariff": 0.12, "tax": 0.08,
            "carrier": 0.08, "courier": 0.08, "fedex": 0.08, "ups": 0.08,
            "dhl": 0.08, "amazon": 0.08, "ebay": 0.08, "shopify": 0.08,
            "order": 0.08, "order number": 0.08, "order id": 0.08, "order status": 0.08,
            "your order": 0.08, "invoice number": 0.08, "receipt": 0.08,
            "click to confirm": 0.14, "confirm delivery": 0.12, "complete delivery": 0.12,
        }
        
        # GOVERNMENT / TAX SCAMS
        self.government_keywords = {
            "irs": 0.20, "tax": 0.12, "tax return": 0.14, "tax refund": 0.18,
            "customs": 0.14, "border": 0.12, "immigration": 0.12, "visa": 0.10,
            "passport": 0.12, "passport update": 0.14, "national id": 0.14,
            "social security": 0.16, "ssn": 0.16, "social": 0.10, "police": 0.14,
            "court": 0.12, "legal": 0.12, "lawsuit": 0.14, "arrest": 0.16,
            "federal": 0.12, "federal agent": 0.14, "government": 0.10,
            "fbi": 0.14, "dhs": 0.12, "homeland security": 0.12, "department of": 0.08,
            "comply": 0.14, "complying": 0.12, "penalty": 0.14, "fine": 0.12,
            "unpaid": 0.12, "debt": 0.12, "debt collection": 0.14, "collection": 0.12,
            "delinquent": 0.14, "delinquency": 0.14, "violation": 0.12,
        }
        
        # JOB SCAMS
        self.job_keywords = {
            "work from home": 0.16, "remote work": 0.12, "work remotely": 0.12,
            "work at home": 0.16, "home based": 0.14, "home-based": 0.14,
            "easy money": 0.18, "quick cash": 0.16, "cash fast": 0.16,
            "make money": 0.14, "earn money": 0.12, "earn cash": 0.12,
            "part time": 0.10, "part-time": 0.10, "side hustle": 0.12,
            "job opportunity": 0.12, "hiring": 0.10, "urgent hiring": 0.14,
            "recruitment": 0.08, "recruit": 0.08, "training": 0.08, "training fee": 0.18,
            "tuition": 0.12, "course fee": 0.14, "registration fee": 0.14,
            "certificate": 0.08, "certification": 0.08, "diploma": 0.08,
            "interview": 0.08, "apply now": 0.10, "submit resume": 0.08,
            "income": 0.08, "salary": 0.08, "payment": 0.08, "commission": 0.08,
        }
        
        # ROMANCE / EMOTIONAL SCAMS
        self.romance_keywords = {
            "love": 0.10, "dear": 0.08, "sweetheart": 0.12, "honey": 0.10,
            "soul mate": 0.14, "soulmate": 0.14, "match": 0.08, "dating": 0.08,
            "relationship": 0.08, "single": 0.08, "lonely": 0.10, "looking for": 0.08,
            "meet you": 0.08, "marry": 0.10, "marriage": 0.10, "propose": 0.10,
            "friend request": 0.08, "connect": 0.08, "message": 0.06, "chat": 0.06,
            "urgent help": 0.14, "need help": 0.10, "help me": 0.10, "assist": 0.08,
            "hospital": 0.12, "medical": 0.10, "surgery": 0.10, "treatment": 0.10,
            "accident": 0.10, "emergency": 0.12, "urgent need": 0.14, "crisis": 0.12,
            "money transfer": 0.16, "send money": 0.16, "wire money": 0.16,
            "help financially": 0.16, "financial help": 0.16, "financial assistance": 0.14,
        }
        
        # TECH SUPPORT SCAMS
        self.tech_keywords = {
            "microsoft": 0.10, "microsoft support": 0.14, "windows": 0.08,
            "apple": 0.08, "apple support": 0.12, "iphone": 0.08, "ipad": 0.08,
            "google": 0.08, "google account": 0.12, "gmail": 0.08, "google play": 0.10,
            "antivirus": 0.12, "virus": 0.12, "malware": 0.12, "ransomware": 0.12,
            "infected": 0.12, "system infected": 0.14, "computer infected": 0.14,
            "spyware": 0.12, "trojan": 0.12, "worm": 0.10, "hack": 0.12,
            "hacked": 0.14, "compromised": 0.14, "breach": 0.14, "data breach": 0.14,
            "cybersecurity": 0.08, "cyber attack": 0.12, "security": 0.08,
            "firewall": 0.08, "download": 0.08, "install": 0.08, "software": 0.08,
            "update": 0.08, "update software": 0.10, "update your": 0.08,
            "subscription": 0.10, "license": 0.10, "renew": 0.10, "renew subscription": 0.12,
            "expired": 0.10, "expiration": 0.10, "expire": 0.08, "active": 0.06,
        }
        
        # PHISHING-SPECIFIC KEYWORDS
        self.phishing_keywords = {
            "verify": 0.14, "verify now": 0.16, "confirm": 0.12, "confirm now": 0.14,
            "validate": 0.12, "validate account": 0.14, "check": 0.08, "check account": 0.10,
            "update": 0.08, "update account": 0.12, "update details": 0.12,
            "click": 0.08, "click here": 0.10, "click link": 0.12, "click button": 0.10,
            "link": 0.06, "button": 0.06, "below": 0.06, "here": 0.04,
            "re-verify": 0.18, "re-authenticate": 0.18, "re-validate": 0.16,
            "reconfirm": 0.16, "reactivate": 0.14, "reactivate account": 0.16,
            "account access": 0.12, "access account": 0.10, "account information": 0.10,
            "personal information": 0.12, "sensitive information": 0.12, "security information": 0.12,
            "login details": 0.14, "login credentials": 0.14, "credentials": 0.12,
            "username": 0.10, "password": 0.14, "email": 0.06, "phone": 0.06,
            "contact us": 0.06, "contact": 0.04, "support": 0.04, "help": 0.04,
            "unsubscribe": 0.06, "manage": 0.06, "manage preferences": 0.06,
        }
        
        # COMBINE ALL KEYWORDS
        self.all_keywords = {
            **self.threat_keywords,
            **self.urgency_keywords,
            **self.financial_keywords,
            **self.banking_keywords,
            **self.delivery_keywords,
            **self.government_keywords,
            **self.job_keywords,
            **self.romance_keywords,
            **self.tech_keywords,
            **self.phishing_keywords,
        }
        
        logger.info(f"✓ NLP Engine initialized with {len(self.all_keywords)} phishing keywords")

    def calculate_entropy(self, text: str) -> float:
        """Calculate Shannon entropy of text"""
        if not text:
            return 0.0
        import math
        freq = Counter(text)
        return -sum((count / len(text)) * math.log2(count / len(text)) for count in freq.values())

    async def analyze(self, text: str, url: str = "", mode: str = "general") -> Dict[str, Any]:
        """
        Analyze text for phishing indicators using NLP
        """
        attack_score = 0.0
        findings = []
        keyword_matches = {}
        
        if not text:
            return {
                "attack_score": 0.0,
                "legitimacy_score": 1.0,
                "attack_findings": [],
                "legitimacy_findings": ["No text to analyze"]
            }
        
        text_lower = text.lower()
        
        # 1. KEYWORD MATCHING - Detect phishing keywords
        for keyword, weight in self.all_keywords.items():
            if keyword in text_lower:
                # Count occurrences (multiple instances increase risk)
                occurrences = text_lower.count(keyword)
                keyword_weight = weight * min(1.0 + (occurrences * 0.1), 1.3)
                attack_score += keyword_weight
                keyword_matches[keyword] = occurrences
        
        if keyword_matches:
            top_keywords = sorted(keyword_matches.items(), key=lambda x: x[1], reverse=True)[:3]
            for kw, count in top_keywords:
                findings.append(f"Phishing keyword detected: '{kw}' ({count}x)")
        
        # 2. KEYWORD CLUSTERING - Multiple categories indicates stronger phishing
        categories = {
            "threat": sum(1 for k in self.threat_keywords if k in text_lower),
            "urgency": sum(1 for k in self.urgency_keywords if k in text_lower),
            "financial": sum(1 for k in self.financial_keywords if k in text_lower),
            "banking": sum(1 for k in self.banking_keywords if k in text_lower),
            "phishing": sum(1 for k in self.phishing_keywords if k in text_lower),
        }
        
        active_categories = sum(1 for count in categories.values() if count > 0)
        if active_categories >= 3:
            attack_score += 0.15
            findings.append(f"Multiple phishing categories detected ({active_categories}): {', '.join([c for c, cnt in categories.items() if cnt > 0])}")
        elif active_categories == 2:
            attack_score += 0.08
        
        # 3. INTENSITY ANALYSIS - High keyword density
        keyword_count = sum(len(re.findall(r'\b' + re.escape(k) + r'\b', text_lower)) for k in self.all_keywords)
        text_words = len(text_lower.split())
        if text_words > 0:
            keyword_density = keyword_count / text_words
            if keyword_density > 0.15:  # >15% keywords
                attack_score += min(keyword_density * 0.3, 0.20)
                findings.append(f"High phishing keyword density: {keyword_density:.1%}")
        
        # 4. LINGUISTIC PATTERNS
        # Check for "call to action" intensity
        cta_patterns = [r"\b(?:click|tap|press|select|visit)\b", r"\b(?:now|immediately|asap)\b"]
        cta_count = sum(len(re.findall(p, text_lower)) for p in cta_patterns)
        if cta_count >= 3:
            attack_score += 0.10
            findings.append(f"Multiple urgent calls-to-action ({cta_count})")
        
        # 5. ENTROPY CHECK - Obfuscation patterns (shortened URLs, hex, etc.)
        entropy = self.calculate_entropy(text)
        if entropy > 5.2 and len(text) > 20:  # High entropy + reasonable length
            attack_score += 0.05
            findings.append("High entropy content (possible obfuscation)")
        
        # Normalize scores
        attack_score = min(attack_score, 1.0)
        legitimacy_score = 1.0 - (attack_score * 0.6)  # Partial penalty
        
        if not findings:
            findings.append("No significant phishing indicators detected")
            legitimacy_score = 1.0
        
        return {
            "attack_score": attack_score,
            "legitimacy_score": legitimacy_score,
            "attack_findings": findings[:4],
            "legitimacy_findings": [] if attack_score > 0.4 else ["Limited phishing characteristics"]
        }


# Singleton instance
nlp_engine = EnhancedNLPEngine()


async def analyze(text: str, url: str = "", mode: str = "general") -> Dict[str, Any]:
    """
    Public interface for enhanced NLP analysis
    """
    return await nlp_engine.analyze(text, url, mode)
