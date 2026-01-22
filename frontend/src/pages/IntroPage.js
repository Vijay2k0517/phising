import { useNavigate } from "react-router-dom";

const IntroPage = () => {
  const navigate = useNavigate();

  return (
    <div className="hero-video-wrapper min-h-screen flex items-center justify-center relative">
      
      {/* Background video (UNCHANGED) */}
      <video
        autoPlay
        loop
        muted
        playsInline
        className="absolute inset-0 w-full h-full object-cover"
      >
        <source src="/videos/bg-intro.mp4" type="video/mp4" />
      </video>

      {/* Transparent overlay (UNCHANGED) */}
      <div className="hero-video-overlay absolute inset-0 bg-transparent"></div>

      {/* Content */}
      <div
        className="hero-content relative z-20 w-full max-w-4xl mx-auto p-12 rounded-3xl bg-[rgba(17,17,19,0.45)] border border-white/10 shadow-2xl flex flex-col items-center justify-center text-center"
      >
        <h1 className="text-4xl md:text-6xl font-extrabold text-white mb-4 md:mb-6 tracking-wide drop-shadow-md">
          CodeSphere
        </h1>

        <p className="text-white/80 text-base md:text-lg leading-relaxed max-w-3xl mx-auto mb-8">
          An AI-assisted cybersecurity platform designed to analyze phishing,
          scam messages, and malicious links before users interact with them.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mt-2">
          <button
            onClick={() => {
              const token = localStorage.getItem("cs_token");
              if (token) navigate("/");
              else navigate("/login");
            }}
            className="px-8 py-3 bg-[#DFD0B8] text-[#222831] text-lg font-semibold rounded-xl shadow-md hover:bg-[#eaddc9] transition-all hover:scale-[1.03]"
          >
            Enter System
          </button>

          <button
            onClick={() => navigate("/signup")}
            className="px-6 py-2 text-white/90 border border-white/30 rounded-xl hover:bg-white/10 hover:border-white/50 transition-all text-lg"
          >
            Sign up
          </button>
        </div>
      </div>
    </div>
  );
};

export default IntroPage;
