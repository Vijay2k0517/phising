# 🚀 CyberSentinel AI - Implementation Guide

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt

# Install Tesseract OCR (system-level)
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
# macOS: brew install tesseract
# Linux: sudo apt-get install tesseract-ocr
```

### 2. Set Up Environment

Create `.env` file in `backend/`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Start Backend

```bash
cd backend
uvicorn server:app --reload --port 8000
```

### 4. Load Chrome Extension

1. Open Chrome → `chrome://extensions/`
2. Enable "Developer mode"
3. Click "Load unpacked"
4. Select the `chrome-extension/` folder
5. Extension icon should appear in toolbar

### 5. Test Real-Time Protection

1. Visit a suspicious URL (e.g., `http://paypal-security-verify.tk`)
2. Watch for **red warning banner** at top of page
3. Try to submit a form → **blocked**
4. Click extension icon → see analysis

---

## New Features Implemented

### ✅ Real-Time Browser Phishing Shield

**Location:** `chrome-extension/background.js`

**Features:**
- Automatic page analysis on navigation
- Red warning banner injection
- Form submission blocking
- Badge indicators

**How it works:**
1. `webNavigation.onCompleted` listener triggers on page load
2. URL sent to backend `/api/analyze/url`
3. If phishing detected → inject warning banner
4. Block form submissions to prevent credential theft

---

### ✅ Visual Phishing Detection (OCR)

**Location:** `backend/engines/ocr_image_engine.py`

**Features:**
- Text extraction from images using Tesseract
- Brand color detection (PayPal, Amazon)
- NLP analysis of extracted text

**API Endpoint:**
```bash
POST /api/analyze/image
{
  "image_base64": "data:image/png;base64,...",
  "url": "optional_url_context"
}
```

**Usage:**
```python
from engines.ocr_image_engine import analyze
result = await analyze(image_bytes, "image", url)
```

---

### ✅ QR Code Phishing Scanner

**Location:** `backend/engines/qr_code_engine.py`

**Features:**
- QR code detection and decoding
- Pre-scan URL analysis
- Multiple QR code detection

**API Endpoint:**
```bash
POST /api/analyze/qr
{
  "image_base64": "data:image/png;base64,...",
  "url": "optional_url_context"
}
```

**Chrome Extension:**
- Automatically scans page images for QR codes
- Highlights suspicious QR codes with red border

---

### ✅ WebSocket Live Threat Feed

**Location:** `backend/server.py` (WebSocket endpoint)

**Features:**
- Real-time threat updates
- Multiple client support
- Threat history (last 100)

**Connect:**
```javascript
const ws = new WebSocket('ws://127.0.0.1:8000/ws/threats');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'threat_update') {
    console.log('New threat:', data.data);
  }
};
```

**Message Format:**
```json
{
  "type": "threat_update",
  "data": {
    "verdict": "PHISHING",
    "confidence": 85,
    "url": "http://suspicious-site.com",
    "timestamp": "2024-01-01T12:00:00Z",
    "reasoning": ["Suspicious TLD detected", "URL shortener found"]
  }
}
```

---

## Architecture Overview

```
Chrome Extension
├── background.js      → Real-time page analysis
├── content.js         → Page interaction, QR scanning
└── popup.js           → User interface

Backend (FastAPI)
├── server.py          → Main API + WebSocket
├── engines/
│   ├── ocr_image_engine.py    → OCR + visual detection
│   ├── qr_code_engine.py       → QR code scanning
│   └── ... (42 other engines)
└── models.py          → Request/Response schemas
```

---

## Testing

### Test OCR Engine

```python
from engines.ocr_image_engine import analyze
import requests

# Download test image
img_url = "https://example.com/phishing-email.png"
img_bytes = requests.get(img_url).content

result = await analyze(img_bytes, "image", "")
print(result)
```

### Test QR Scanner

```python
from engines.qr_code_engine import analyze

# Load QR code image
with open("test_qr.png", "rb") as f:
    img_bytes = f.read()

result = await analyze(img_bytes, "qr")
print(f"Extracted URLs: {result['extracted_urls']}")
```

### Test Real-Time Protection

1. Start backend
2. Load Chrome extension
3. Visit: `http://paypal-security-verify.tk`
4. Should see red warning banner
5. Check browser console for logs

---

## Troubleshooting

### OCR Not Working

**Problem:** `pytesseract.image_to_string()` fails

**Solution:**
1. Install Tesseract system package
2. Set path in code (if needed):
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```

### QR Scanner Not Working

**Problem:** `pyzbar.decode()` returns empty

**Solution:**
1. Install system dependencies:
   - Windows: Install zbar DLLs
   - macOS: `brew install zbar`
   - Linux: `sudo apt-get install libzbar0`

### Chrome Extension Not Loading

**Problem:** Extension shows errors

**Solution:**
1. Check `chrome://extensions/` for errors
2. Ensure backend is running on `http://127.0.0.1:8000`
3. Check CORS settings in `server.py`

### WebSocket Connection Fails

**Problem:** Frontend can't connect to WebSocket

**Solution:**
1. Ensure backend is running
2. Check WebSocket URL: `ws://127.0.0.1:8000/ws/threats`
3. Check browser console for errors

---

## Next Steps

1. **Add Database** - Replace in-memory threat history with SQLite/PostgreSQL
2. **Enhance Visual Detection** - Add logo recognition using ML
3. **Mobile App** - Extend QR scanner to mobile
4. **Training Mode** - Implement phishing simulation chatbot
5. **Analytics Dashboard** - Build React dashboard with WebSocket integration

---

## Demo Checklist

Before presenting:

- [ ] Backend running on port 8000
- [ ] Chrome extension loaded and active
- [ ] Test URLs ready (phishing + legitimate)
- [ ] Test images ready (phishing email screenshot, QR code)
- [ ] WebSocket dashboard open (if showing live feed)
- [ ] Backup plan if internet fails (local mode)

---

## Performance Notes

- **OCR Processing:** ~1-2 seconds per image
- **QR Scanning:** ~0.5 seconds per image
- **URL Analysis:** ~200-500ms
- **WebSocket Latency:** <50ms

For production, consider:
- Image caching
- Async processing queue
- CDN for static assets
- Database indexing

---

## Security Considerations

1. **Image Size Limits:** Max 5MB per image
2. **Rate Limiting:** 10 requests/minute per IP
3. **Input Sanitization:** All inputs sanitized
4. **CORS:** Restricted to localhost (update for production)

---

## Support

For issues or questions:
1. Check `HACKATHON_ENHANCEMENT_PLAN.md` for detailed feature docs
2. Review code comments in engine files
3. Check backend logs: `uvicorn server:app --log-level debug`

Good luck with your hackathon! 🚀
