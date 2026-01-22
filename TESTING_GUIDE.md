# 🧪 Testing Guide - CyberSentinel AI

## Quick Start Testing

### 1. Start Backend Server

```bash
cd backend
uvicorn server:app --reload --port 8000
```

### 2. Run Automated Tests

```bash
# From project root
python run_tests.py
```

### 3. Manual Testing Checklist

#### Backend API Tests

**Health Check:**
```bash
curl http://127.0.0.1:8000/api/
```

**URL Analysis:**
```bash
curl -X POST http://127.0.0.1:8000/api/analyze/url \
  -H "Content-Type: application/json" \
  -d '{"url": "http://paypal-security-verify.tk", "mode": "url"}'
```

**Message Analysis:**
```bash
curl -X POST http://127.0.0.1:8000/api/analyze/message \
  -H "Content-Type: application/json" \
  -d '{"content": "Urgent: Verify your account", "mode": "general"}'
```

**Statistics:**
```bash
curl http://127.0.0.1:8000/api/stats
```

#### Frontend Tests

1. **Start Frontend:**
   ```bash
   cd frontend
   npm start
   ```

2. **Test Detection Interface:**
   - [ ] All 8 modes display
   - [ ] Text input works
   - [ ] URL analysis works
   - [ ] Image upload works
   - [ ] QR code upload works
   - [ ] Results display correctly

3. **Test Live Threat Feed:**
   - [ ] WebSocket connects
   - [ ] Statistics update
   - [ ] Threats appear in real-time

4. **Test Image Uploader:**
   - [ ] Drag & drop works
   - [ ] File validation works
   - [ ] OCR analysis works
   - [ ] QR scanning works

#### Chrome Extension Tests

1. **Load Extension:**
   - Open `chrome://extensions/`
   - Enable "Developer mode"
   - Click "Load unpacked"
   - Select `chrome-extension/` folder

2. **Test Real-Time Protection:**
   - [ ] Visit phishing URL → Warning appears
   - [ ] Visit legitimate URL → No warning
   - [ ] Form submission blocked

3. **Test Popup:**
   - [ ] Click extension icon
   - [ ] Analysis button works
   - [ ] Results display

## Expected Results

### Backend
- Health check returns 200 OK
- URL analysis returns verdict + confidence
- Message analysis works
- Image/QR analysis works
- Statistics endpoint works

### Frontend
- All components render
- API calls succeed
- WebSocket connects
- UI is responsive

### Chrome Extension
- Extension loads without errors
- Real-time protection works
- Popup interface works

## Troubleshooting

### Backend Not Starting
- Check Python version (3.8+)
- Install dependencies: `pip install -r requirements.txt`
- Check port 8000 is available

### Frontend Not Connecting
- Check backend is running
- Verify `.env` file has correct URL
- Check CORS settings

### WebSocket Not Connecting
- Verify backend WebSocket endpoint
- Check firewall settings
- Verify `REACT_APP_WS_URL` in `.env`

## Test Data

### Phishing URLs
- `http://paypal-security-verify.tk`
- `http://amazon-account-update.xyz`
- `http://bit.ly/suspicious-link`

### Legitimate URLs
- `https://www.paypal.com`
- `https://www.amazon.com`
- `https://www.google.com`

### Test Messages
- Phishing: "Urgent: Your account will be suspended..."
- Legitimate: "Your order has been shipped..."
