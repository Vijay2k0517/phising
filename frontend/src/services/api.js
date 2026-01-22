// frontend/src/services/api.js

// Use environment variable with fallback to localhost
const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || "http://127.0.0.1:8000";
const API_BASE_URL = `${BACKEND_URL}/api`;
const WS_BASE_URL = process.env.REACT_APP_WS_URL || BACKEND_URL.replace("http://", "ws://").replace("https://", "wss://");

export async function analyzeMessage(content, mode = "email", email_headers = null) {
  const response = await fetch(`${API_BASE_URL}/analyze/message`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      content,
      mode,
      email_headers
    }),
  });

  if (!response.ok) {
    throw new Error("Backend API error");
  }

  return response.json();
}

export async function analyzeURL(url) {
  const response = await fetch(`${API_BASE_URL}/analyze/url`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      url,
      mode: "url"
    }),
  });

  if (!response.ok) {
    throw new Error("Backend API error");
  }

  return response.json();
}

export async function analyzeImage(imageBase64, url = "") {
  const response = await fetch(`${API_BASE_URL}/analyze/image`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      image_base64: imageBase64,
      url
    }),
  });

  if (!response.ok) {
    throw new Error("Backend API error");
  }

  return response.json();
}

export async function analyzeQRCode(imageBase64, url = "") {
  const response = await fetch(`${API_BASE_URL}/analyze/qr`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      image_base64: imageBase64,
      url
    }),
  });

  if (!response.ok) {
    throw new Error("Backend API error");
  }

  return response.json();
}

export async function getStats() {
  const response = await fetch(`${API_BASE_URL}/stats`);
  if (!response.ok) {
    throw new Error("Failed to fetch stats");
  }
  return response.json();
}

// WebSocket connection for live threat feed
export function createThreatFeedWebSocket(onMessage, onError) {
  const ws = new WebSocket(`${WS_BASE_URL}/ws/threats`);
  
  ws.onopen = () => {
    console.log("WebSocket connected to threat feed");
  };
  
  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage(data);
    } catch (error) {
      console.error("Failed to parse WebSocket message:", error);
    }
  };
  
  ws.onerror = (error) => {
    console.error("WebSocket error:", error);
    if (onError) onError(error);
  };
  
  ws.onclose = () => {
    console.log("WebSocket disconnected");
  };
  
  return ws;
}
