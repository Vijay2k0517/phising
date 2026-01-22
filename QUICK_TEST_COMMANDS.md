# 🚀 Quick Test Commands

## Backend Testing

### Run All Tests
```bash
python run_tests.py
```

### Test Individual Endpoints

**Health Check:**
```bash
curl http://127.0.0.1:8000/api/
```

**URL Analysis:**
```bash
curl -X POST http://127.0.0.1:8000/api/analyze/url -H "Content-Type: application/json" -d "{\"url\": \"http://paypal-security-verify.tk\", \"mode\": \"url\"}"
```

**Message Analysis:**
```bash
curl -X POST http://127.0.0.1:8000/api/analyze/message -H "Content-Type: application/json" -d "{\"content\": \"Urgent: Verify your account\", \"mode\": \"general\"}"
```

**Statistics:**
```bash
curl http://127.0.0.1:8000/api/stats
```

## Frontend Testing

### Start Frontend
```bash
cd frontend
npm start
```

### Test in Browser
1. Open http://localhost:3000
2. Test all 8 analysis modes
3. Upload images
4. Scan QR codes
5. Check Live Threat Feed

## Chrome Extension Testing

### Load Extension
1. Open `chrome://extensions/`
2. Enable "Developer mode"
3. Click "Load unpacked"
4. Select `chrome-extension/` folder

### Test Protection
1. Visit: `http://paypal-security-verify.tk`
2. Should see warning banner
3. Try to submit form → Should be blocked

## Quick Verification

### Check Backend Running
```bash
curl http://127.0.0.1:8000/api/
```

### Check Frontend Running
```bash
curl http://localhost:3000
```

### Check WebSocket
Open browser console and run:
```javascript
const ws = new WebSocket('ws://127.0.0.1:8000/ws/threats');
ws.onopen = () => console.log('Connected');
ws.onmessage = (e) => console.log('Message:', e.data);
```
