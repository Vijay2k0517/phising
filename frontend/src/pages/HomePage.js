import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { useEffect } from "react";
import HeroSection from "../components/HeroSection";
import DetectionInterface from "../components/DetectionInterface";
import HowItWorks from "../components/HowItWorks";
import StatsDisplay from "../components/StatsDisplay";
import LiveThreatFeed from "../components/LiveThreatFeed";
import Disclaimer from "../components/Disclaimer";
import RefreshButton from "../components/RefreshButton";

const HomePage = () => {
  const navigate = useNavigate();

  useEffect(() => {
    const token = localStorage.getItem('cs_token');
    if (!token) navigate('/login');
  }, [navigate]);

  const logout = () => {
    localStorage.removeItem('cs_token');
    localStorage.removeItem('cs_user');
    navigate('/login');
  }

  return (
    <div className="min-h-screen bg-home">
      <div className="fixed top-4 right-4 z-50 flex items-center gap-2">
        <button onClick={() => window.location.reload()} className="px-3 py-2 bg-[#DFD0B8] text-[#222831] rounded">Refresh</button>
        <button onClick={logout} className="px-3 py-2 bg-[#393E46] text-white rounded">Logout</button>
      </div>
      {/* Hero Section */}
      <section>
        <HeroSection />
      </section>

      {/* Detection Interface */}
      <section>
        <DetectionInterface />
      </section>

      {/* How It Works */}
      <section>
        <HowItWorks />
      </section>

      {/* Stats */}
      <section>
        <StatsDisplay />
      </section>

      {/* Live Threat Feed */}
      <section className="py-20 px-4">
        <div className="container mx-auto max-w-6xl">
          <LiveThreatFeed />
        </div>
      </section>

      {/* Ethical Disclaimer */}
      <section>
        <Disclaimer />
      </section>

      {/* Refresh Option */}
      <section>
        <RefreshButton />
      </section>

      {/* Footer */}
      <footer className="py-12 border-t border-border mt-16">
        <div className="container mx-auto px-4 max-w-6xl">
          <div className="text-center text-muted-foreground text-sm space-y-2">
            <p className="font-semibold">
              CodeSphere – AI-Assisted Phishing & Scam Detection System
            </p>
            <p>
              Multi-Engine Analysis • Behavioral Signals • Risk-Aware Intelligence
            </p>
            <p className="text-xs opacity-70 mt-2">
              This system provides automated security analysis. Human verification
              is always recommended before taking action.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default HomePage;
