# 🚀 Frontend Setup & Configuration

## Environment Variables

Create a `.env` file in the `frontend/` directory:

```env
REACT_APP_BACKEND_URL=http://127.0.0.1:8000
REACT_APP_WS_URL=ws://127.0.0.1:8000
```

**Note:** If you don't create a `.env` file, the app will default to `http://127.0.0.1:8000` for the backend.

## Installation

```bash
cd frontend
npm install
# or
yarn install
```

## Running the Frontend

```bash
npm start
# or
yarn start
```

The app will open at `http://localhost:3000`

## Features

### ✅ Image/OCR Analysis
- Upload images for phishing detection
- OCR text extraction
- Brand color detection

### ✅ QR Code Scanner
- Upload QR code images
- Pre-scan URL analysis
- Visual warnings

### ✅ Live Threat Feed
- Real-time WebSocket updates
- Threat statistics
- Connection status

### ✅ Enhanced Detection Interface
- 8 analysis modes
- URL analysis
- Email/SMS/WhatsApp analysis

## API Integration

All API calls are centralized in `src/services/api.js`:

- `analyzeMessage()` - Text/message analysis
- `analyzeURL()` - URL analysis
- `analyzeImage()` - Image/OCR analysis
- `analyzeQRCode()` - QR code analysis
- `getStats()` - Statistics
- `createThreatFeedWebSocket()` - WebSocket connection

## Troubleshooting

### Backend Connection Issues
- Ensure backend is running on port 8000
- Check `.env` file has correct `REACT_APP_BACKEND_URL`
- Check browser console for CORS errors

### WebSocket Connection Issues
- Ensure backend WebSocket endpoint is accessible
- Check `REACT_APP_WS_URL` in `.env`
- Verify backend supports WebSocket connections

### Image Upload Issues
- Check file size (max 5MB)
- Ensure image format is supported (PNG, JPEG, GIF)
- Check browser console for errors
