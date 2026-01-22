// CyberSentinel AI - Real-Time Phishing Prevention
// Background service worker for real-time page analysis

const API_BASE = "http://127.0.0.1:8000/api";
const BLOCKED_TABS = new Set();

// Analyze page when navigation completes
chrome.webNavigation.onCompleted.addListener(async (details) => {
  // Only analyze main frame (not iframes)
  if (details.frameId !== 0) return;
  
  try {
    const tab = await chrome.tabs.get(details.tabId);
    const url = tab.url;
    
    // Skip chrome:// and extension:// pages
    if (url.startsWith("chrome://") || url.startsWith("chrome-extension://")) {
      return;
    }
    
    // Analyze URL
    const result = await analyzeURL(url);
    
    if (result.verdict === "PHISHING" || result.verdict === "SUSPICIOUS") {
      // Inject warning banner
      await injectWarningBanner(details.tabId, result);
      
      // Block form submissions
      await blockFormSubmissions(details.tabId);
      
      // Store blocked tab
      BLOCKED_TABS.add(details.tabId);
      
      // Update badge
      chrome.action.setBadgeText({
        tabId: details.tabId,
        text: "⚠️"
      });
      chrome.action.setBadgeBackgroundColor({ color: "#dc2626" });
    } else {
      // Clear badge for safe pages
      chrome.action.setBadgeText({ tabId: details.tabId, text: "" });
      BLOCKED_TABS.delete(details.tabId);
    }
  } catch (error) {
    console.error("Background analysis error:", error);
  }
}, {
  url: [{ schemes: ["http", "https"] }]
});

// Analyze URL with backend
async function analyzeURL(url) {
  try {
    const response = await fetch(`${API_BASE}/analyze/url`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, mode: "url" })
    });
    
    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error("URL analysis failed:", error);
    return { verdict: "UNKNOWN", confidence: 0 };
  }
}

// Inject warning banner into page
async function injectWarningBanner(tabId, result) {
  try {
    await chrome.scripting.executeScript({
      target: { tabId },
      func: (result) => {
        // Remove existing banner if any
        const existing = document.getElementById("cybersentinel-warning");
        if (existing) existing.remove();
        
        // Create warning banner
        const banner = document.createElement("div");
        banner.id = "cybersentinel-warning";
        banner.style.cssText = `
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
          color: white;
          padding: 16px;
          text-align: center;
          z-index: 999999;
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          font-size: 14px;
          box-shadow: 0 4px 6px rgba(0,0,0,0.3);
          border-bottom: 3px solid #991b1b;
        `;
        
        const confidence = result.confidence || 0;
        const verdict = result.verdict || "PHISHING";
        const reasoning = result.reasoning?.[0] || "Suspicious patterns detected";
        
        banner.innerHTML = `
          <div style="max-width: 1200px; margin: 0 auto; display: flex; align-items: center; justify-content: space-between; gap: 16px;">
            <div style="flex: 1; text-align: left;">
              <strong style="font-size: 16px;">⚠️ ${verdict} DETECTED</strong>
              <div style="font-size: 12px; margin-top: 4px; opacity: 0.9;">${reasoning}</div>
            </div>
            <div style="display: flex; gap: 8px; align-items: center;">
              <span style="background: rgba(255,255,255,0.2); padding: 4px 8px; border-radius: 4px; font-size: 12px;">
                Confidence: ${confidence}%
              </span>
              <button id="cybersentinel-dismiss" style="
                background: rgba(255,255,255,0.2);
                border: 1px solid rgba(255,255,255,0.3);
                color: white;
                padding: 6px 12px;
                border-radius: 4px;
                cursor: pointer;
                font-size: 12px;
                transition: background 0.2s;
              ">Dismiss</button>
            </div>
          </div>
        `;
        
        // Add dismiss handler
        banner.querySelector("#cybersentinel-dismiss").addEventListener("click", () => {
          banner.style.transition = "opacity 0.3s";
          banner.style.opacity = "0";
          setTimeout(() => banner.remove(), 300);
        });
        
        document.body.insertBefore(banner, document.body.firstChild);
        
        // Add padding to body to prevent content overlap
        document.body.style.paddingTop = `${banner.offsetHeight}px`;
      },
      args: [result]
    });
  } catch (error) {
    console.error("Failed to inject warning banner:", error);
  }
}

// Block form submissions on suspicious pages
async function blockFormSubmissions(tabId) {
  try {
    await chrome.scripting.executeScript({
      target: { tabId },
      func: () => {
        // Intercept form submissions
        document.addEventListener("submit", (e) => {
          const form = e.target;
          if (form.tagName === "FORM") {
            e.preventDefault();
            e.stopPropagation();
            
            const warning = document.createElement("div");
            warning.style.cssText = `
              position: fixed;
              top: 50%;
              left: 50%;
              transform: translate(-50%, -50%);
              background: white;
              padding: 24px;
              border-radius: 8px;
              box-shadow: 0 10px 25px rgba(0,0,0,0.3);
              z-index: 1000000;
              max-width: 400px;
              text-align: center;
            `;
            warning.innerHTML = `
              <h3 style="color: #dc2626; margin: 0 0 12px 0;">⚠️ Form Submission Blocked</h3>
              <p style="margin: 0 0 16px 0; color: #333;">This page was flagged as suspicious. Submitting forms may expose your credentials.</p>
              <button id="cybersentinel-close-warning" style="
                background: #dc2626;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                cursor: pointer;
              ">Close</button>
            `;
            
            document.body.appendChild(warning);
            warning.querySelector("#cybersentinel-close-warning").addEventListener("click", () => {
              warning.remove();
            });
            
            return false;
          }
        }, true);
      }
    });
  } catch (error) {
    console.error("Failed to block form submissions:", error);
  }
}

// Handle extension icon click
chrome.action.onClicked.addListener((tab) => {
  chrome.tabs.sendMessage(tab.id, { action: "showAnalysis" });
});

console.log("CyberSentinel AI Background Service Started");
