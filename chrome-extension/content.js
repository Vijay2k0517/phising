// CyberSentinel AI - Content Script
// Runs on every page to provide real-time protection

// Listen for messages from background script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "showAnalysis") {
    showQuickAnalysis();
  }
  return true;
});

// Show quick analysis overlay
async function showQuickAnalysis() {
  const url = window.location.href;
  
  try {
    const response = await fetch("http://127.0.0.1:8000/api/analyze/url", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, mode: "url" })
    });
    
    const result = await response.json();
    displayAnalysisResult(result);
  } catch (error) {
    console.error("Analysis failed:", error);
  }
}

// Display analysis result as overlay
function displayAnalysisResult(result) {
  // Remove existing overlay
  const existing = document.getElementById("cybersentinel-analysis");
  if (existing) existing.remove();
  
  const overlay = document.createElement("div");
  overlay.id = "cybersentinel-analysis";
  overlay.style.cssText = `
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: white;
    padding: 24px;
    border-radius: 12px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    z-index: 1000001;
    max-width: 500px;
    max-height: 80vh;
    overflow-y: auto;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  `;
  
  const verdict = result.verdict || "UNKNOWN";
  const confidence = result.confidence || 0;
  const color = verdict === "PHISHING" ? "#dc2626" : verdict === "SUSPICIOUS" ? "#f59e0b" : "#10b981";
  
  overlay.innerHTML = `
    <div style="text-align: center; margin-bottom: 20px;">
      <h2 style="margin: 0 0 8px 0; color: ${color};">
        ${verdict === "PHISHING" ? "⚠️" : verdict === "SUSPICIOUS" ? "⚡" : "✓"} ${verdict}
      </h2>
      <div style="color: #666; font-size: 14px;">Confidence: ${confidence}%</div>
    </div>
    
    <div style="margin-bottom: 16px;">
      <strong style="color: #333;">Reasoning:</strong>
      <ul style="margin: 8px 0; padding-left: 20px; color: #555;">
        ${(result.reasoning || []).slice(0, 3).map(r => `<li>${r}</li>`).join("")}
      </ul>
    </div>
    
    ${result.recommendation ? `
      <div style="background: #f3f4f6; padding: 12px; border-radius: 6px; margin-bottom: 16px;">
        <strong style="color: #333;">Recommendation:</strong>
        <p style="margin: 8px 0 0 0; color: #555; font-size: 14px;">${result.recommendation}</p>
      </div>
    ` : ""}
    
    <button id="cybersentinel-close-analysis" style="
      width: 100%;
      background: ${color};
      color: white;
      border: none;
      padding: 12px;
      border-radius: 6px;
      cursor: pointer;
      font-size: 14px;
      font-weight: 600;
    ">Close</button>
  `;
  
  document.body.appendChild(overlay);
  
  overlay.querySelector("#cybersentinel-close-analysis").addEventListener("click", () => {
    overlay.style.transition = "opacity 0.3s";
    overlay.style.opacity = "0";
    setTimeout(() => overlay.remove(), 300);
  });
  
  // Close on outside click
  overlay.addEventListener("click", (e) => {
    if (e.target === overlay) {
      overlay.remove();
    }
  });
}

// Scan page for QR codes in images
async function scanPageForQR() {
  const images = document.querySelectorAll("img");
  const qrImages = [];
  
  for (const img of images) {
    if (img.src && (img.width === img.height) && img.width >= 100 && img.width <= 500) {
      // Potential QR code dimensions
      try {
        const canvas = document.createElement("canvas");
        const ctx = canvas.getContext("2d");
        canvas.width = img.width;
        canvas.height = img.height;
        ctx.drawImage(img, 0, 0);
        
        const dataUrl = canvas.toDataURL("image/png");
        qrImages.push({ img, dataUrl });
      } catch (e) {
        console.error("Failed to process image:", e);
      }
    }
  }
  
  // Analyze QR codes
  for (const { img, dataUrl } of qrImages) {
    try {
      const response = await fetch("http://127.0.0.1:8000/api/analyze/qr", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image_base64: dataUrl, url: window.location.href })
      });
      
      const result = await response.json();
      if (result.verdict === "PHISHING" || result.verdict === "SUSPICIOUS") {
        img.style.border = "4px solid #dc2626";
        img.style.borderRadius = "4px";
        img.title = `⚠️ QR Code Warning: ${result.reasoning?.[0] || "Suspicious content detected"}`;
        
        // Add warning icon
        const warning = document.createElement("div");
        warning.style.cssText = `
          position: absolute;
          top: 4px;
          right: 4px;
          background: #dc2626;
          color: white;
          padding: 4px 8px;
          border-radius: 4px;
          font-size: 12px;
          font-weight: bold;
        `;
        warning.textContent = "⚠️";
        
        const imgParent = img.parentElement;
        if (imgParent && imgParent.style.position !== "relative") {
          imgParent.style.position = "relative";
        }
        imgParent?.appendChild(warning);
      }
    } catch (error) {
      console.error("QR code analysis failed:", error);
    }
  }
}

// Run QR scan on page load
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", scanPageForQR);
} else {
  scanPageForQR();
}

console.log("CyberSentinel AI Content Script Loaded");
