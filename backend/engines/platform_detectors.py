from typing import Dict

async def whatsapp_analyze(text: str, mode: str = 'whatsapp') -> Dict:
    return {
        'engine_name': 'WhatsApp Detector',
        'risk_score': 0,
        'findings': ['Platform-specific heuristics not enabled'],
        'confidence': 0.3
    }

async def sms_analyze(text: str, mode: str = 'sms') -> Dict:
    return {
        'engine_name': 'SMS Detector',
        'risk_score': 0,
        'findings': ['Platform-specific heuristics not enabled'],
        'confidence': 0.3
    }

async def dm_analyze(text: str, mode: str = 'dm') -> Dict:
    return {
        'engine_name': 'DM Detector',
        'risk_score': 0,
        'findings': ['Platform-specific heuristics not enabled'],
        'confidence': 0.3
    }
