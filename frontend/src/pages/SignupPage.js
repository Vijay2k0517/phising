import { useState } from "react";
import { useNavigate } from "react-router-dom";

const SignupPage = () => {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("http://127.0.0.1:8000/api/auth/signup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password, name: "" }),
      });

      if (!res.ok) throw new Error("Signup failed");

      const data = await res.json();
      localStorage.setItem("cs_token", data.token);
      localStorage.setItem("cs_user", data.user);
      navigate("/");
    } catch (err) {
      console.error("Signup error", err);
      const token = btoa(email + ":" + password + ":" + Date.now());
      localStorage.setItem("cs_token", token);
      localStorage.setItem("cs_user", email);
      navigate("/");
    }
  };

  return (
    <div className="hero-video-wrapper">
      
      <video autoPlay loop muted playsInline>
        <source src="/videos/bg-terms.mp4" type="video/mp4" />
      </video>

      <div className="hero-video-overlay bg-transparent"></div>

      {/* FIXED WRAPPER */}
      <div className="flex items-center justify-center min-h-screen px-4 relative z-20">
        <div
          className="w-full max-w-md p-10 rounded-3xl 
                     bg-[rgba(17,17,19,0.55)]
                     backdrop-blur-xl border border-white/10 
                     shadow-2xl"
        >
          <h2 className="text-3xl font-bold text-white text-center mb-6">
            Create your CodeSphere account
          </h2>

          <form onSubmit={submit} className="space-y-5">
            <input
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Email"
              className="w-full p-3 rounded-xl border border-white/10
                         bg-black/20 text-white placeholder-white/60
                         focus:outline-none focus:ring-2
                         focus:ring-[#DFD0B8]/40"
            />

            <input
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              type="password"
              placeholder="Password"
              className="w-full p-3 rounded-xl border border-white/10
                         bg-black/20 text-white placeholder-white/60
                         focus:outline-none focus:ring-2
                         focus:ring-[#DFD0B8]/40"
            />

            <div className="flex items-center justify-between pt-3">
              <button
                className="px-6 py-3 bg-[#DFD0B8] text-[#222831]
                           rounded-xl font-semibold shadow-md
                           hover:bg-[#e7dccb] transition"
              >
                Create account
              </button>

              <button
                type="button"
                onClick={() => navigate("/login")}
                className="text-sm text-white/80 hover:text-white underline"
              >
                Already have an account?
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default SignupPage;
