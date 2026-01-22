import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Shield, AlertTriangle, CheckCircle, XCircle } from "lucide-react";
import { getStats } from "../services/api";

const StatsDisplay = () => {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const data = await getStats();
      setStats(data);
    } catch (error) {
      console.error("Failed to fetch stats:", error);
    }
  };

  if (!stats) return null;

  // Defensive mapping: backend may return different shapes. Prefer `verdicts` but fall back to older keys.
  const totalAnalyses = stats.total_analyses ?? stats.total_messages_analyzed ?? stats.total ?? 0;
  const safeCount = stats?.verdicts?.safe ?? stats?.safe_messages ?? 0;
  const suspiciousCount = stats?.verdicts?.suspicious ?? stats?.suspicious ?? 0;
  const phishingCount = stats?.verdicts?.phishing ?? stats?.phishing_detected ?? 0;
  const scamCount = stats?.verdicts?.scam ?? stats?.scam_detected ?? 0;

  const statCards = [
    {
      icon: Shield,
      label: "Total Analyses",
      value: totalAnalyses,
      color: "text-accent",
      bg: "bg-accent/20",
    },
    {
      icon: CheckCircle,
      label: "Safe Messages",
      value: safeCount,
      color: "text-safe",
      bg: "bg-safe/20",
    },
    {
      icon: AlertTriangle,
      label: "Suspicious",
      value: suspiciousCount,
      color: "text-suspicious",
      bg: "bg-suspicious/20",
    },
    {
      icon: XCircle,
      label: "Threats Blocked",
      value: phishingCount + scamCount,
      color: "text-destructive",
      bg: "bg-destructive/20",
    },
  ];

  return (
    <div className="py-20 px-4">
      <div className="container mx-auto max-w-6xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          viewport={{ once: true }}
        >
          <h2 className="font-heading font-bold text-3xl sm:text-4xl text-foreground mb-12 text-center" data-testid="stats-heading">
            Detection Statistics
          </h2>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {statCards.map((stat, index) => {
              const Icon = stat.icon;
              return (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, scale: 0.9 }}
                  whileInView={{ opacity: 1, scale: 1 }}
                  transition={{ delay: index * 0.1 }}
                  viewport={{ once: true }}
                  className="bg-card border border-border rounded-lg p-6 text-center hover:border-accent/50 transition-all duration-300"
                  data-testid={`stat-card-${index}`}
                >
                  <div className={`inline-flex items-center justify-center w-12 h-12 rounded-lg ${stat.bg} border border-${stat.color.replace('text-', '')}/30 mb-3`}>
                    <Icon className={`w-6 h-6 ${stat.color}`} />
                  </div>
                  <div className={`text-3xl font-mono font-bold ${stat.color} mb-2`}>
                    {Number(stat.value || 0).toLocaleString()}
                  </div>
                  <div className="text-sm text-muted-foreground">{stat.label}</div>
                </motion.div>
              );
            })}
          </div>
        </motion.div>
      </div>
    </div>
  );
};

export default StatsDisplay;