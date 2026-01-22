import { motion } from "framer-motion";
import { Shield, AlertTriangle, XCircle, CheckCircle } from "lucide-react";
import { useState, useEffect } from "react";

const safeArray = (v) => (Array.isArray(v) ? v : []);
const safeObject = (v) => (v && typeof v === "object" ? v : {});

const ResultsDashboard = ({ result, onRescan }) => {
  // -------- HARD GUARDS (CRASH PROOF) --------
  if (!result) {
    return (
      <div className="p-6 bg-card border rounded text-muted-foreground">
        No analysis result available.
      </div>
    );
  }

  // -------- EXTRACT NEW FORMAT FIELDS --------
  const verdict = result.verdict ?? "Unknown";
  const confidence = Number(result.confidence ?? 0);
  const attackScore = Number(result.attack_score ?? 0);
  const legitimacyScore = Number(result.legitimacy_score ?? 0);
  const reasoning = safeArray(result.reasoning);
  const recommendedAction = result.recommended_action ?? "N/A";
  const recommendation = result.recommendation ?? "";
  const suggestion = result.suggestion ?? "";
  const prevention = safeArray(result.prevention);
  const correctResult = result.correct_result ?? "";

  // Calculate risk score from attack_score (0-100 scale)
  const riskScore = Math.round(attackScore * 100);
  
  // Legacy fields (backward compatibility)
  const engineResults = safeArray(result.engine_results);
  const recommendations = safeArray(result.recommendations);

  // -------- UI HELPERS --------
  const getVerdictColor = () => {
    const v = verdict.toString().toLowerCase();
    if (v.includes('high') || v.includes('phish') || v.includes('scam') ) return 'text-destructive';
    if (v.includes('suspicious') ) return 'text-yellow-400';
    if (v.includes('safe') ) return 'text-green-400';
    return 'text-neutral';
  };

  const getVerdictBg = () => {
    const v = verdict.toString().toLowerCase();
    if (v.includes('high') || v.includes('phish') || v.includes('scam') ) return 'bg-destructive/20 border-destructive/30';
    if (v.includes('suspicious') ) return 'bg-yellow-900/20 border-yellow-700/30';
    if (v.includes('safe') ) return 'bg-green-900/20 border-green-700/30';
    return 'bg-neutral/20 border-neutral/30';
  };

  const getVerdictIcon = () => {
    const v = verdict.toString().toLowerCase();
    if (v.includes('safe')) return <CheckCircle className="w-12 h-12" />;
    if (v.includes('suspicious')) return <AlertTriangle className="w-12 h-12" />;
    if (v.includes('high') || v.includes('phish') || v.includes('scam')) return <XCircle className="w-12 h-12" />;
    return <Shield className="w-12 h-12" />;
  };

  const getRiskLevel = () => {
    if (riskScore >= 70) return "Critical";
    if (riskScore >= 50) return "High";
    if (riskScore >= 30) return "Medium";
    return "Low";
  };

  // -------- RENDER --------
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="space-y-6"
    >
      {/* Verdict */}
      <div className={`border-2 rounded-lg p-8 ${getVerdictBg()}`}>
        <div className="flex gap-6 items-center mb-6">
          <div className={getVerdictColor()}>{getVerdictIcon()}</div>
          <div>
            <h3 className="text-3xl font-bold">{verdict}</h3>
            <p className="text-muted-foreground text-sm">Confidence: {confidence}%</p>
          </div>
        </div>

        {/* Key Metrics Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-black/20 rounded p-3">
            <div className="text-xs text-muted-foreground mb-1">Risk Score</div>
            <div className="text-2xl font-bold">{riskScore}/100</div>
          </div>
          <div className="bg-black/20 rounded p-3">
            <div className="text-xs text-muted-foreground mb-1">Risk Level</div>
            <div className="text-2xl font-bold">{getRiskLevel()}</div>
          </div>
          <div className="bg-black/20 rounded p-3">
            <div className="text-xs text-muted-foreground mb-1">Attack Score</div>
            <div className="text-2xl font-bold">{(attackScore * 100).toFixed(1)}%</div>
          </div>
          <div className="bg-black/20 rounded p-3">
            <div className="text-xs text-muted-foreground mb-1">Legitimacy Score</div>
            <div className="text-2xl font-bold">{(legitimacyScore * 100).toFixed(1)}%</div>
          </div>
        </div>

        {/* Recommended Action */}
        <div className="mt-4 p-3 bg-black/20 rounded">
          <div className="text-sm font-semibold text-accent">
            Recommended Action: <span className="text-white">{recommendedAction}</span>
          </div>
        </div>
      </div>

      {/* Progress */}
      <div className="bg-card border rounded p-5">
        <div className="w-full h-3 bg-background rounded overflow-hidden">
          <div
            className={`h-full transition-all ${
              riskScore >= 70
                ? "bg-destructive"
                : riskScore >= 50
                ? "bg-scam"
                : riskScore >= 30
                ? "bg-suspicious"
                : "bg-safe"
            }`}
            style={{ width: `${riskScore}%` }}
          />
        </div>
      </div>

      {/* Reasoning / Analysis Details */}
      {reasoning.length > 0 && (
        <div className="bg-card border rounded p-5">
          <h4 className="font-bold mb-3">Analysis Details</h4>
          <ul className="space-y-2">
            {reasoning.map((r, i) => (
              <li key={i} className="text-sm text-muted-foreground flex gap-2">
                <span className="text-accent">•</span>
                <span>{r}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* 3-Phase System Visualization */}
      <div className="bg-card border rounded p-5">
        <h4 className="font-bold mb-4">3-Phase Adversarial Analysis</h4>
        <div className="space-y-3">
          <div>
            <div className="flex justify-between mb-1">
              <span className="text-sm font-medium">Phase 1: Threat AI (Attack Detection)</span>
              <span className="text-sm font-mono">{(attackScore * 100).toFixed(1)}%</span>
            </div>
            <div className="w-full h-2 bg-gray-700 rounded overflow-hidden">
              <div
                className="h-full bg-red-500 transition-all"
                style={{ width: `${attackScore * 100}%` }}
              />
            </div>
          </div>

          <div>
            <div className="flex justify-between mb-1">
              <span className="text-sm font-medium">Phase 2: Defender AI (Legitimacy Detection)</span>
              <span className="text-sm font-mono">{(legitimacyScore * 100).toFixed(1)}%</span>
            </div>
            <div className="w-full h-2 bg-gray-700 rounded overflow-hidden">
              <div
                className="h-full bg-green-500 transition-all"
                style={{ width: `${legitimacyScore * 100}%` }}
              />
            </div>
          </div>

          <div className="mt-4 p-3 bg-blue-900/20 border border-blue-700 rounded">
            <div className="text-xs text-muted-foreground">
              <strong>Phase 3: Adversarial Judge</strong> - Comparing threat signals vs legitimacy signals
            </div>
            <div className="text-sm font-semibold mt-2 text-blue-300">
              ✓ Verdict: {verdict}
            </div>
          </div>
        </div>
      </div>

      {/* Engine Results */}
      {engineResults.length > 0 && (
      <div className="space-y-4">
        <h4 className="font-bold text-lg">Detection Engine Results</h4>

        {engineResults.length === 0 ? (
          <p className="text-muted-foreground text-sm">
            No engine details available.
          </p>
        ) : (
          <div className="grid md:grid-cols-2 gap-4">
            {engineResults.map((engine, index) => (
              <div key={index} className="bg-card border rounded p-4">
                <div className="flex justify-between mb-2">
                  <span className="font-semibold">
                    {engine.engine_name ?? "Unknown Engine"}
                  </span>
                  <span className="font-mono">
                    {Number(engine.risk_score ?? 0)}
                  </span>
                </div>

                {safeArray(engine.findings).slice(0, 3).map((f, i) => (
                  <p key={i} className="text-xs text-muted-foreground">
                    • {f}
                  </p>
                ))}

                <p className="text-xs mt-2 text-muted-foreground">
                  Confidence: {Math.round((engine.confidence ?? 0) * 100)}%
                </p>
              </div>
            ))}
          </div>
        )}
      </div>
      )}

      {/* History quick link */}
      <div className="bg-card border rounded p-4">
        <h4 className="font-bold mb-2">Scan History</h4>
        <HistoryList />
      </div>

      {/* Recommendations */}
      {recommendations.length > 0 && (
        <div className="bg-card border rounded p-5">
          <div className="flex items-center justify-between">
            <h4 className="font-bold mb-3">Recommended Actions</h4>
            <div className="flex items-center gap-2">
              <button
                onClick={() => {
                  try {
                    navigator.clipboard.writeText(JSON.stringify(result, null, 2));
                    alert('Analysis JSON copied to clipboard');
                  } catch (e) {
                    console.warn(e);
                  }
                }}
                className="px-3 py-1 border rounded text-sm"
              >
                Copy
              </button>
              <button
                onClick={() => {
                  // share if supported
                  if (navigator.share) {
                    navigator.share({ title: 'Analysis Result', text: JSON.stringify(result, null, 2) });
                  } else {
                    // download JSON
                    const blob = new Blob([JSON.stringify(result, null, 2)], { type: 'application/json' });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `analysis-${Date.now()}.json`;
                    a.click();
                    URL.revokeObjectURL(url);
                  }
                }}
                className="px-3 py-1 border rounded text-sm"
              >
                Share/Download
              </button>
              {onRescan && (
                <button onClick={onRescan} className="px-3 py-1 bg-[#948879] text-white rounded text-sm">Rescan</button>
              )}
            </div>
          </div>
          {recommendations.map((r, i) => (
            <p key={i} className="text-sm text-muted-foreground">
              {i + 1}. {r}
            </p>
          ))}
        </div>
      )}

      {/* Recommendation Section */}
      {result.recommendation && (
        <div className="bg-blue-950/30 border border-blue-700 rounded-lg p-5">
          <h4 className="font-bold text-blue-300 mb-2 flex items-center gap-2">
            💡 Recommendation
          </h4>
          <p className="text-sm text-muted-foreground">{result.recommendation}</p>
        </div>
      )}

      {/* Suggestion Section */}
      {result.suggestion && (
        <div className="bg-purple-950/30 border border-purple-700 rounded-lg p-5">
          <h4 className="font-bold text-purple-300 mb-2 flex items-center gap-2">
            💬 Suggestion
          </h4>
          <p className="text-sm text-muted-foreground">{result.suggestion}</p>
        </div>
      )}

      {/* Prevention Section */}
      {result.prevention && result.prevention.length > 0 && (
        <div className="bg-green-950/30 border border-green-700 rounded-lg p-5">
          <h4 className="font-bold text-green-300 mb-3 flex items-center gap-2">
            🛡️ Prevention Tips
          </h4>
          <ul className="space-y-2">
            {safeArray(result.prevention).map((tip, i) => (
              <li key={i} className="text-sm text-muted-foreground flex gap-2">
                <span className="text-green-400 font-bold">•</span>
                <span>{tip}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Correct Result Section */}
      {result.correct_result && (
        <div className="bg-yellow-950/30 border border-yellow-700 rounded-lg p-5">
          <h4 className="font-bold text-yellow-300 mb-2 flex items-center gap-2">
            ✓ Correct Result
          </h4>
          <p className="text-sm text-muted-foreground">{result.correct_result}</p>
        </div>
      )}
    </motion.div>
  );
};

export default ResultsDashboard;

function HistoryList() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    try {
      const h = JSON.parse(localStorage.getItem('cs_history') || '[]');
      setItems(h.slice(0, 10));
    } catch (e) {
      setItems([]);
    }
  }, []);

  if (!items.length) return <div className="text-sm text-muted-foreground">No recent scans</div>;

  return (
    <div className="space-y-2 text-sm">
      {items.map((it) => (
        <div key={it.id} className="flex items-center justify-between">
          <div>
            <div className="font-semibold">{it.result?.verdict || 'Result'}</div>
            <div className="text-xs text-muted-foreground">{new Date(it.timestamp).toLocaleString()}</div>
          </div>
          <div className="flex items-center gap-2">
            <button onClick={() => {
              // view in new tab as JSON
              const w = window.open();
              w.document.write('<pre>' + JSON.stringify(it, null, 2) + '</pre>');
            }} className="px-2 py-1 border rounded text-xs">View</button>
          </div>
        </div>
      ))}
    </div>
  );
}
