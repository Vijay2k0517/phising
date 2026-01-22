"""
GEMINI AI ENGINE - Advanced Phishing Detection
Uses Google Gemini API (google-genai) to identify phishing intent, fraud patterns, and AI-generated scams
"""

import os
import json
import logging
import asyncio
from typing import Dict, Any

# -------------------------------
# Load environment FIRST
# -------------------------------
from dotenv import load_dotenv
load_dotenv()

# -------------------------------
# Gemini API (NEW google-genai)
# -------------------------------
try:
    from google import genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

logger = logging.getLogger(__name__)


class GeminiAIEngine:
    """
    Leverages Google Gemini API for advanced phishing detection.
    """

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.model_name = "gemini-1.5-flash"   # you can switch to gemini-2.0 later
        self.configured = False

        if not GEMINI_AVAILABLE:
            logger.warning("✗ google-genai package not installed")
            return

        if not self.api_key:
            logger.warning("✗ GEMINI_API_KEY not set in environment")
            return

        try:
            # New Google GenAI client
            self.client = genai.Client(api_key=self.api_key)
            self.configured = True
            logger.info("✓ Gemini AI Engine configured successfully (google-genai)")
        except Exception as e:
            logger.warning(f"✗ Gemini initialization failed: {e}")
            self.configured = False

    async def analyze(self, text: str, url: str = "") -> Dict[str, Any]:
        """
        Analyze content using Gemini AI.
        Returns normalized:
        - attack_score
        - legitimacy_score
        - verdict
        - explanation
        - indicators
        """

        if not self.configured:
            return {
                "attack_score": 0.0,
                "legitimacy_score": 1.0,
                "verdict": "UNKNOWN",
                "risk": 0,
                "explanation": "Gemini AI not configured",
                "attack_findings": [],
                "legitimacy_findings": []
            }

        try:
            # -------------------------------
            # PROPER PHISHING ANALYSIS PROMPT
            # -------------------------------
            prompt = f"""
You are a cybersecurity AI specialist. Analyze this message for phishing, fraud, impersonation, and manipulation patterns.

MESSAGE:
{text}

{"URL: " + url if url else ""}

Check for:
- urgency / fear manipulation
- impersonation (banks, govt, delivery)
- credential theft
- OTP theft
- payment fraud
- fake rewards
- AI-generated scam indicators

Respond ONLY in RAW JSON:
{{
  "risk": <0-100>,
  "label": "<SAFE|SUSPICIOUS|PHISHING>",
  "explanation": "<short reason>",
  "indicators": [ ... ]
}}
"""

            # Run Gemini in thread executor (FastAPI safe)
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt
                )
            )

            # Extract text
            response_text = response.text.strip()

            # Clean accidental markdown
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]

            # Parse JSON
            data = json.loads(response_text)

            risk = int(data.get("risk", 0))
            label = data.get("label", "UNKNOWN")
            explanation = data.get("explanation", "")
            indicators = data.get("indicators", [])

            attack_score = min(risk / 100, 1.0)
            legitimacy_score = 1.0 - attack_score if attack_score > 0.5 else 1.0

            verdict = (
                "PHISHING" if risk >= 60
                else "SUSPICIOUS" if risk >= 30
                else "SAFE"
            )

            return {
                "attack_score": attack_score,
                "legitimacy_score": legitimacy_score,
                "verdict": verdict,
                "risk": risk,
                "explanation": explanation,
                "attack_findings": indicators[:3],
                "legitimacy_findings": [] if verdict == "PHISHING" else ["No major indicators detected"]
            }

        # -------------------------------
        # ERROR HANDLING
        # -------------------------------
        except asyncio.TimeoutError:
            logger.warning("Gemini API timeout")
            return self._error("Gemini API timeout")
        except json.JSONDecodeError as e:
            logger.warning(f"Gemini response parsing failed: {e}")
            return self._error("Gemini response was not valid JSON")
        except Exception as e:
            logger.error(f"Gemini analysis error: {e}")
            return self._error(str(e))

    def _error(self, message: str):
        return {
            "attack_score": 0.0,
            "legitimacy_score": 1.0,
            "verdict": "UNKNOWN",
            "risk": 0,
            "explanation": message,
            "attack_findings": [],
            "legitimacy_findings": []
        }


# Singleton instance
gemini_engine = GeminiAIEngine()


async def analyze(text: str, url: str = "", mode: str = "general") -> Dict[str, Any]:
    return await gemini_engine.analyze(text, url)
