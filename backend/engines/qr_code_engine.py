"""
QR Code Phishing Scanner
Extracts URLs from QR codes and analyzes them for phishing before user scans
"""

from typing import Dict
import io
import logging
from PIL import Image

logger = logging.getLogger(__name__)

# Try to import pyzbar
try:
    from pyzbar import pyzbar
    PYZBAR_AVAILABLE = True
except ImportError:
    PYZBAR_AVAILABLE = False
    logger.warning("pyzbar not installed - QR code scanning will be limited")

async def analyze(image_bytes: bytes, mode: str = 'qr') -> Dict:
    """
    Extract QR code content and analyze for phishing.
    
    Args:
        image_bytes: Raw image bytes containing QR code
        mode: Analysis mode
    
    Returns:
        Dict with attack_score, legitimacy_score, findings, extracted_urls
    """
    findings = []
    attack_score = 0.0
    legitimacy_score = 1.0
    extracted_urls = []
    
    try:
        # Load image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Decode QR codes
        if PYZBAR_AVAILABLE:
            try:
                qr_codes = pyzbar.decode(image)
                
                if not qr_codes:
                    return {
                        'engine_name': 'QR Code Engine',
                        'risk_score': 0,
                        'findings': ['No QR code detected in image'],
                        'confidence': 0.3,
                        'attack_score': 0.0,
                        'legitimacy_score': 1.0,
                        'attack_findings': [],
                        'legitimacy_findings': ['No QR code found'],
                        'extracted_urls': []
                    }
                
                # Process each QR code found
                for qr in qr_codes:
                    try:
                        content = qr.data.decode('utf-8')
                        findings.append(f"QR code detected: {content[:100]}")
                        
                        # Check if content is a URL
                        if content.startswith(('http://', 'https://', 'www.')):
                            extracted_urls.append(content)
                            
                            # Analyze URL with URL engine
                            try:
                                from engines.upgraded_url_engine import analyze as url_analyze
                                url_result = await url_analyze(content, content, "url")
                                
                                url_attack = url_result.get("attack_score", 0.0)
                                attack_score = max(attack_score, url_attack)
                                
                                url_findings = url_result.get("attack_findings", [])
                                findings.extend([f"QR URL analysis: {f}" for f in url_findings[:3]])
                                
                            except Exception as e:
                                logger.warning(f"URL analysis of QR content failed: {e}")
                                # Basic URL check
                                if any(sus in content.lower() for sus in ['bit.ly', 'tinyurl', 't.co', 'goo.gl']):
                                    attack_score = max(attack_score, 0.6)
                                    findings.append("QR code contains URL shortener (high risk)")
                        else:
                            # Non-URL content - check for suspicious patterns
                            content_lower = content.lower()
                            if any(kw in content_lower for kw in ['verify', 'login', 'password', 'account', 'suspended']):
                                attack_score = max(attack_score, 0.4)
                                findings.append("QR code contains suspicious keywords")
                                
                    except UnicodeDecodeError:
                        findings.append("QR code content could not be decoded as text")
                    except Exception as e:
                        findings.append(f"Error processing QR code: {str(e)[:50]}")
                
                # If multiple QR codes, increase suspicion
                if len(qr_codes) > 1:
                    attack_score = min(attack_score + 0.1, 1.0)
                    findings.append(f"Multiple QR codes detected ({len(qr_codes)}) - unusual pattern")
                
            except Exception as e:
                logger.error(f"Pyzbar QR decoding failed: {e}")
                findings.append(f"QR code decoding error: {str(e)[:100]}")
        else:
            findings.append("QR code scanner not available (pyzbar not installed)")
            # Fallback: basic image analysis
            width, height = image.size
            if width == height and 200 <= width <= 500:
                findings.append("Image dimensions suggest QR code, but scanner unavailable")
        
        # Normalize scores
        attack_score = min(max(attack_score, 0.0), 1.0)
        legitimacy_score = 1.0 - attack_score if attack_score > 0.5 else 1.0
        
        return {
            'engine_name': 'QR Code Engine',
            'risk_score': int(attack_score * 100),
            'findings': findings or ['QR code appears safe'],
            'confidence': round(attack_score, 2) if attack_score > 0 else 0.5,
            'attack_score': attack_score,
            'legitimacy_score': legitimacy_score,
            'attack_findings': [f for f in findings if 'suspicious' in f.lower() or 'risk' in f.lower() or attack_score > 0.3],
            'legitimacy_findings': ['QR code content appears legitimate'] if attack_score < 0.3 else [],
            'extracted_urls': extracted_urls
        }
        
    except Exception as e:
        logger.error(f"QR code analysis failed: {e}")
        return {
            'engine_name': 'QR Code Engine',
            'risk_score': 0,
            'findings': [f'QR code processing failed: {str(e)[:100]}'],
            'confidence': 0.2,
            'attack_score': 0.0,
            'legitimacy_score': 1.0,
            'attack_findings': [],
            'legitimacy_findings': [],
            'extracted_urls': []
        }
