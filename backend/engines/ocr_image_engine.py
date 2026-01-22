"""
OCR Image Engine - Real Implementation
Extracts text from images using Tesseract OCR and analyzes for phishing indicators
"""

from typing import Dict
import io
import logging
from PIL import Image

logger = logging.getLogger(__name__)

# Try to import pytesseract
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    logger.warning("pytesseract not installed - OCR will be limited")

async def analyze(image_bytes: bytes, mode: str = 'image', url: str = "") -> Dict:
    """
    Analyze image using OCR and extract phishing indicators from text.
    
    Args:
        image_bytes: Raw image bytes (PNG, JPEG, etc.)
        mode: Analysis mode
        url: Optional URL context
    
    Returns:
        Dict with attack_score, legitimacy_score, findings
    """
    findings = []
    attack_score = 0.0
    legitimacy_score = 1.0
    extracted_text = ""
    
    try:
        # Load image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Extract text using OCR
        if TESSERACT_AVAILABLE:
            try:
                extracted_text = pytesseract.image_to_string(image)
                if extracted_text.strip():
                    findings.append(f"OCR extracted {len(extracted_text)} characters")
                    
                    # Analyze extracted text with NLP engine
                    try:
                        from engines.enhanced_nlp_engine import analyze as nlp_analyze
                        nlp_result = await nlp_analyze(extracted_text, url, "general")
                        
                        attack_score = nlp_result.get("attack_score", 0.0) * 0.6
                        legitimacy_score = nlp_result.get("legitimacy_score", 1.0) * 0.6
                        
                        # Add NLP findings
                        nlp_attack_findings = nlp_result.get("attack_findings", [])
                        findings.extend([f"OCR text analysis: {f}" for f in nlp_attack_findings[:3]])
                        
                    except Exception as e:
                        logger.warning(f"NLP analysis of OCR text failed: {e}")
                        # Fallback: basic keyword detection
                        text_lower = extracted_text.lower()
                        phishing_keywords = ["verify", "urgent", "suspended", "click", "password", "account"]
                        matches = [kw for kw in phishing_keywords if kw in text_lower]
                        if matches:
                            attack_score = 0.4
                            findings.append(f"Suspicious keywords in image: {', '.join(matches)}")
                else:
                    findings.append("OCR extracted no text (image may not contain readable text)")
            except Exception as e:
                logger.warning(f"Tesseract OCR failed: {e}")
                findings.append(f"OCR processing error: {str(e)[:100]}")
        else:
            # Fallback: basic image analysis without OCR
            findings.append("OCR not available - using basic image analysis")
            
            # Simple checks: image size, format
            width, height = image.size
            if width < 100 or height < 100:
                findings.append("Very small image - possible obfuscation attempt")
                attack_score = 0.2
        
        # Brand color detection (simple heuristic)
        try:
            # Check for common brand colors (PayPal blue, Amazon orange)
            pixels = list(image.getdata())
            if pixels:
                # Count pixels with PayPal-like blue (#0070BA)
                paypal_blue_count = sum(1 for p in pixels[:1000] if len(p) >= 3 and p[0] < 50 and p[1] > 100 and p[2] > 150)
                if paypal_blue_count > len(pixels[:1000]) * 0.15:  # 15% of sample
                    if not url or "paypal.com" not in url.lower():
                        attack_score = max(attack_score, 0.3)
                        findings.append("PayPal branding colors detected on non-PayPal domain")
        except Exception:
            pass
        
        # Normalize scores
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = min(max(legitimacy_score, 0.0), 1.0)
        
        return {
            'engine_name': 'OCR Image Engine',
            'risk_score': int(attack_score * 100),
            'findings': findings or ['No phishing indicators in image'],
            'confidence': round(attack_score, 2) if attack_score > 0 else 0.3,
            'attack_score': attack_score,
            'legitimacy_score': legitimacy_score,
            'attack_findings': [f for f in findings if 'suspicious' in f.lower() or 'phishing' in f.lower() or attack_score > 0.3],
            'legitimacy_findings': ['Image appears legitimate'] if attack_score < 0.3 else [],
            'extracted_text': extracted_text[:200] if extracted_text else None  # First 200 chars for debugging
        }
        
    except Exception as e:
        logger.error(f"OCR image analysis failed: {e}")
        return {
            'engine_name': 'OCR Image Engine',
            'risk_score': 0,
            'findings': [f'Image processing failed: {str(e)[:100]}'],
            'confidence': 0.2,
            'attack_score': 0.0,
            'legitimacy_score': 1.0,
            'attack_findings': [],
            'legitimacy_findings': []
        }
