// CyberSentinel AI - Popup Interface
document.addEventListener("DOMContentLoaded", async () => {
  const analyzeBtn = document.getElementById("analyzeBtn");
  const resultBox = document.getElementById("result");
  const statusDiv = document.getElementById("status");

  if (!analyzeBtn) {
    if (resultBox) resultBox.textContent = "Button not found!";
    return;
  }

  // Get current tab
  const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tabs || !tabs[0]) {
    if (resultBox) resultBox.textContent = "No active tab";
    return;
  }

  const currentTab = tabs[0];
  const url = currentTab.url;

  // Show current URL
  if (statusDiv) {
    statusDiv.textContent = `Analyzing: ${url.substring(0, 50)}...`;
  }

  // Auto-analyze on popup open
  analyzeCurrentPage();

  analyzeBtn.addEventListener("click", analyzeCurrentPage);

  async function analyzeCurrentPage() {
    if (resultBox) resultBox.textContent = "🔄 Analyzing...";
    if (statusDiv) statusDiv.textContent = "Connecting to AI engine...";

    try {
      const res = await fetch("http://127.0.0.1:8000/api/analyze/url", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          url: url,
          mode: "url"
        })
      });

      if (!res.ok) {
        throw new Error(`API error: ${res.status}`);
      }

      const data = await res.json();

      // Format result
      const verdict = data.verdict || "UNKNOWN";
      const confidence = data.confidence || 0;
      const color = verdict === "PHISHING" ? "#dc2626" : verdict === "SUSPICIOUS" ? "#f59e0b" : "#10b981";
      
      let resultHTML = `
        <div style="padding: 12px; border-radius: 8px; background: ${color}15; border-left: 4px solid ${color}; margin-bottom: 12px;">
          <div style="font-size: 18px; font-weight: bold; color: ${color}; margin-bottom: 8px;">
            ${verdict === "PHISHING" ? "⚠️" : verdict === "SUSPICIOUS" ? "⚡" : "✓"} ${verdict}
          </div>
          <div style="font-size: 14px; color: #666;">
            Confidence: <strong>${confidence}%</strong>
          </div>
        </div>
        
        <div style="margin-bottom: 12px;">
          <strong style="color: #333; font-size: 12px;">Key Findings:</strong>
          <ul style="margin: 8px 0; padding-left: 20px; font-size: 11px; color: #555;">
            ${(data.reasoning || []).slice(0, 3).map(r => `<li>${r}</li>`).join("")}
          </ul>
        </div>
      `;

      if (data.recommendation) {
        resultHTML += `
          <div style="background: #f3f4f6; padding: 10px; border-radius: 6px; font-size: 11px; color: #555;">
            <strong>Recommendation:</strong> ${data.recommendation}
          </div>
        `;
      }

      if (resultBox) {
        resultBox.innerHTML = resultHTML;
        resultBox.style.color = "#333";
      }

      if (statusDiv) {
        statusDiv.textContent = `Analysis complete • ${new Date().toLocaleTimeString()}`;
        statusDiv.style.color = color;
      }

    } catch (err) {
      if (resultBox) {
        resultBox.innerHTML = `
          <div style="color: #dc2626; padding: 12px; background: #fee2e2; border-radius: 6px;">
            <strong>Error:</strong> ${err.message}<br>
            <small style="color: #666;">Make sure the backend server is running on http://127.0.0.1:8000</small>
          </div>
        `;
      }
      if (statusDiv) {
        statusDiv.textContent = "Connection failed";
        statusDiv.style.color = "#dc2626";
      }
    }
  }
});
