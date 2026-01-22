# 🧪 Manual Testing Plan - CyberSentinel AI

## Test Environment Setup

### Prerequisites
- [ ] Backend server running on port 8000
- [ ] Frontend server running on port 3000
- [ ] Chrome extension loaded
- [ ] Test data prepared (phishing URLs, images, QR codes)

---

## Test Suite 1: Backend API Endpoints

### 1.1 Health Check
- **Endpoint:** `GET /api/`
- **Expected:** Status 200, returns system info
- **Test:** Basic connectivity

### 1.2 URL Analysis
- **Endpoint:** `POST /api/analyze/url`
- **Test Cases:**
  - Phishing URL (e.g., `http://paypal-security-verify.tk`)
  - Legitimate URL (e.g., `https://www.paypal.com`)
  - Suspicious URL (e.g., `http://bit.ly/suspicious-link`)
- **Expected:** Returns verdict, confidence, reasoning

### 1.3 Message Analysis
- **Endpoint:** `POST /api/analyze/message`
- **Test Cases:**
  - Phishing email content
  - Legitimate email content
  - SMS scam message
- **Expected:** Returns analysis with attack/legitimacy scores

### 1.4 Image Analysis (OCR)
- **Endpoint:** `POST /api/analyze/image`
- **Test Cases:**
  - Image with phishing text
  - Image with legitimate content
  - Image with QR code
- **Expected:** OCR extraction + analysis

### 1.5 QR Code Analysis
- **Endpoint:** `POST /api/analyze/qr`
- **Test Cases:**
  - QR code with phishing URL
  - QR code with legitimate URL
- **Expected:** Extracted URL + analysis

### 1.6 Statistics
- **Endpoint:** `GET /api/stats`
- **Expected:** Returns statistics object

### 1.7 WebSocket Connection
- **Endpoint:** `WS /ws/threats`
- **Test:** Connect and receive updates
- **Expected:** Connection established, receives threat updates

---

## Test Suite 2: Frontend Components

### 2.1 Detection Interface
- [ ] All 8 modes display correctly
- [ ] Mode switching works
- [ ] Text input accepts content
- [ ] URL input validates format
- [ ] Image upload works
- [ ] QR code upload works
- [ ] Analysis button triggers API call
- [ ] Results display correctly
- [ ] Error handling works

### 2.2 Image Uploader
- [ ] Drag & drop works
- [ ] Click to upload works
- [ ] Image preview displays
- [ ] File validation (size, type)
- [ ] Mode toggle (OCR/QR) works
- [ ] Analysis triggers correctly
- [ ] Loading states display
- [ ] Error messages show

### 2.3 Live Threat Feed
- [ ] WebSocket connects
- [ ] Connection status shows
- [ ] Statistics update
- [ ] Threat list displays
- [ ] New threats appear
- [ ] Timestamps format correctly
- [ ] Color coding works
- [ ] Empty state shows

### 2.4 Results Dashboard
- [ ] Verdict displays
- [ ] Confidence shows
- [ ] Risk scores display
- [ ] Reasoning list shows
- [ ] 3-phase visualization works
- [ ] Recommendations display
- [ ] Prevention tips show

### 2.5 Stats Display
- [ ] Statistics fetch correctly
- [ ] Cards display numbers
- [ ] Icons show correctly
- [ ] Responsive layout works

---

## Test Suite 3: Chrome Extension

### 3.1 Extension Installation
- [ ] Extension loads without errors
- [ ] Icon appears in toolbar
- [ ] Popup opens correctly

### 3.2 Real-Time Protection
- [ ] Visit phishing URL → Warning banner appears
- [ ] Visit legitimate URL → No warning
- [ ] Form submission blocked on phishing pages
- [ ] Badge indicator shows correctly

### 3.3 Popup Interface
- [ ] Current page URL displays
- [ ] Analysis button works
- [ ] Results display in popup
- [ ] Error handling works

### 3.4 Content Script
- [ ] QR code detection works
- [ ] Visual warnings on QR codes
- [ ] Page analysis triggers

---

## Test Suite 4: Integration Tests

### 4.1 End-to-End Flow
1. Upload phishing image → Get PHISHING verdict
2. Scan QR code → Extract URL → Analyze → Get verdict
3. Submit URL → See result → Check threat feed updates
4. Analyze message → See results → Check history

### 4.2 Error Scenarios
- [ ] Backend offline → Error message shows
- [ ] Invalid image format → Validation error
- [ ] Large image → Size limit error
- [ ] WebSocket disconnect → Status updates

### 4.3 Performance
- [ ] API response time < 2 seconds
- [ ] Image upload processes < 5 seconds
- [ ] WebSocket updates < 100ms latency
- [ ] UI remains responsive

---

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
- Phishing: "Urgent: Your account will be suspended. Verify now: http://..."
- Legitimate: "Your order has been shipped. Tracking: https://..."

### Test Images
- Screenshot of phishing email
- QR code with phishing URL
- Image with text content

---

## Expected Results Summary

| Feature | Expected Result | Status |
|---------|----------------|--------|
| Backend Health | Returns 200 OK | ⏳ |
| URL Analysis | Returns verdict + confidence | ⏳ |
| Image OCR | Extracts text + analyzes | ⏳ |
| QR Scanner | Extracts URL + analyzes | ⏳ |
| WebSocket | Connects + receives updates | ⏳ |
| Frontend UI | All components render | ⏳ |
| Chrome Extension | Real-time protection works | ⏳ |
| Integration | End-to-end flows work | ⏳ |

---

## Test Execution Log

*Results will be logged here during testing*
