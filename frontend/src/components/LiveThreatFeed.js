import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { AlertTriangle, Shield, TrendingUp, Clock } from "lucide-react";
import { createThreatFeedWebSocket } from "../services/api";

const LiveThreatFeed = () => {
  const [threats, setThreats] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const [stats, setStats] = useState({
    total: 0,
    phishing: 0,
    suspicious: 0,
    safe: 0
  });
  const wsRef = useRef(null);

  useEffect(() => {
    // Connect to WebSocket
    const ws = createThreatFeedWebSocket(
      (data) => {
        if (data.type === "threat_update") {
          setThreats((prev) => [data.data, ...prev.slice(0, 49)]); // Keep last 50
          
          // Update stats
          setStats((prev) => ({
            total: prev.total + 1,
            phishing: data.data.verdict === "PHISHING" ? prev.phishing + 1 : prev.phishing,
            suspicious: data.data.verdict === "SUSPICIOUS" ? prev.suspicious + 1 : prev.suspicious,
            safe: data.data.verdict === "SAFE" ? prev.safe + 1 : prev.safe,
          }));
        } else if (data.type === "initial_data") {
          // Load initial threats
          setThreats(data.data || []);
          
          // Calculate initial stats
          const initialStats = {
            total: data.data?.length || 0,
            phishing: data.data?.filter(t => t.verdict === "PHISHING").length || 0,
            suspicious: data.data?.filter(t => t.verdict === "SUSPICIOUS").length || 0,
            safe: data.data?.filter(t => t.verdict === "SAFE").length || 0,
          };
          setStats(initialStats);
        } else if (data.type === "heartbeat") {
          setIsConnected(true);
        }
      },
      (error) => {
        console.error("WebSocket error:", error);
        setIsConnected(false);
      }
    );

    wsRef.current = ws;
    setIsConnected(true);

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  const getVerdictColor = (verdict) => {
    switch (verdict) {
      case "PHISHING":
        return "text-red-500 bg-red-500/10 border-red-500/20";
      case "SUSPICIOUS":
        return "text-yellow-500 bg-yellow-500/10 border-yellow-500/20";
      case "SAFE":
        return "text-green-500 bg-green-500/10 border-green-500/20";
      default:
        return "text-gray-500 bg-gray-500/10 border-gray-500/20";
    }
  };

  const getVerdictIcon = (verdict) => {
    switch (verdict) {
      case "PHISHING":
        return <AlertTriangle className="w-5 h-5" />;
      case "SUSPICIOUS":
        return <Shield className="w-5 h-5" />;
      default:
        return <Shield className="w-5 h-5" />;
    }
  };

  const formatTime = (timestamp) => {
    try {
      const date = new Date(timestamp);
      const now = new Date();
      const diff = Math.floor((now - date) / 1000);
      
      if (diff < 60) return "Just now";
      if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
      if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
      return date.toLocaleDateString();
    } catch {
      return "Unknown";
    }
  };

  return (
    <div className="bg-card border rounded-lg p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-2xl font-bold flex items-center gap-2">
            <TrendingUp className="w-6 h-6 text-primary" />
            Live Threat Feed
          </h3>
          <p className="text-sm text-muted-foreground mt-1">
            Real-time phishing detection updates
          </p>
        </div>
        <div className="flex items-center gap-2">
          <div className={`w-3 h-3 rounded-full ${isConnected ? "bg-green-500" : "bg-red-500"}`} />
          <span className="text-sm text-muted-foreground">
            {isConnected ? "Connected" : "Disconnected"}
          </span>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        <div className="bg-background border rounded-lg p-4">
          <div className="text-2xl font-bold">{stats.total}</div>
          <div className="text-xs text-muted-foreground">Total Threats</div>
        </div>
        <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-4">
          <div className="text-2xl font-bold text-red-500">{stats.phishing}</div>
          <div className="text-xs text-muted-foreground">Phishing</div>
        </div>
        <div className="bg-yellow-500/10 border border-yellow-500/20 rounded-lg p-4">
          <div className="text-2xl font-bold text-yellow-500">{stats.suspicious}</div>
          <div className="text-xs text-muted-foreground">Suspicious</div>
        </div>
        <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-4">
          <div className="text-2xl font-bold text-green-500">{stats.safe}</div>
          <div className="text-xs text-muted-foreground">Safe</div>
        </div>
      </div>

      {/* Threat List */}
      <div className="space-y-3 max-h-96 overflow-y-auto">
        <AnimatePresence>
          {threats.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              <Shield className="w-12 h-12 mx-auto mb-4 opacity-50" />
              <p>No threats detected yet</p>
              <p className="text-sm mt-2">Threats will appear here in real-time</p>
            </div>
          ) : (
            threats.map((threat, index) => (
              <motion.div
                key={`${threat.timestamp}-${index}`}
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className={`border rounded-lg p-4 ${getVerdictColor(threat.verdict)}`}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      {getVerdictIcon(threat.verdict)}
                      <span className="font-bold">{threat.verdict}</span>
                      <span className="text-xs opacity-70">
                        {threat.confidence}% confidence
                      </span>
                    </div>
                    <div className="text-sm font-mono mb-2 truncate">
                      {threat.url || "No URL"}
                    </div>
                    {threat.reasoning && threat.reasoning.length > 0 && (
                      <div className="text-xs opacity-80">
                        {threat.reasoning[0]}
                      </div>
                    )}
                  </div>
                  <div className="flex items-center gap-1 text-xs opacity-70">
                    <Clock className="w-3 h-3" />
                    {formatTime(threat.timestamp)}
                  </div>
                </div>
              </motion.div>
            ))
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

export default LiveThreatFeed;
