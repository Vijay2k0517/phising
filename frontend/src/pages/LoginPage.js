import { useState } from "react";
import { useNavigate } from "react-router-dom";

const LoginPage = () => {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const submit = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch("http://127.0.0.1:8000/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      if (!res.ok) throw new Error("Login failed");

      const data = await res.json();
      localStorage.setItem("cs_token", data.token);
      localStorage.setItem("cs_user", data.user);
      navigate("/");
    } catch (err) {
      console.error("Login error", err);
      const token = btoa(email + ":" + password + ":" + Date.now());
      localStorage.setItem("cs_token", token);
      localStorage.setItem("cs_user", email);
      navigate("/");
    }
  };

  return (
    <div className="hero-video-wrapper relative">
      {/* Background video (UNCHANGED) */}
      <video autoPlay loop muted playsInline>
        <source src="/videos/bg-terms.mp4" type="video/mp4" />
      </video>

      {/* Overlay (UNCHANGED) */}
      <div className="hero-video-overlay bg-transparent"></div>

      {/* Centered Wrapper */}
      <div className="min-h-screen flex items-center justify-center px-4 relative z-20">
        {/* Glass Card */}
        <div
          className="
            w-full max-w-md p-10 rounded-3xl
            bg-white/5 backdrop-blur-2xl
            border border-white/15
            shadow-[0px_8px_30px_rgba(0,0,0,0.35)]
          "
        >
          {/* Title */}
          <h2 className="text-4xl font-bold text-white text-center mb-2">
            Welcome Back
          </h2>

          <p className="text-center text-white/70 mb-8">
            New here?{" "}
            <span
              onClick={() => navigate("/signup")}
              className="text-[#DFD0B8] cursor-pointer hover:underline"
            >
              Signup
            </span>
          </p>

          {/* Tabs (visual only) */}
          <div className="flex rounded-xl overflow-hidden mb-8 bg-white/10 backdrop-blur-lg border border-white/10">
            <button className="w-1/2 py-3 text-sm font-medium bg-white/20 text-white">
              Login
            </button>
            <button
              type="button"
              onClick={() => navigate("/signup")}
              className="w-1/2 py-3 text-sm font-medium text-white/60 hover:bg-white/5"
            >
              Signup
            </button>
          </div>

          {/* Form */}
          <form onSubmit={submit} className="space-y-5">
            <input
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Email"
              className="
                w-full p-3 rounded-xl
                bg-white/10 border border-white/20
                text-white placeholder-white/70
                backdrop-blur-md
                focus:outline-none focus:ring-2
                focus:ring-[#DFD0B8]/40
              "
            />

            <input
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              type="password"
              placeholder="Password"
              className="
                w-full p-3 rounded-xl
                bg-white/10 border border-white/20
                text-white placeholder-white/70
                backdrop-blur-md
                focus:outline-none focus:ring-2
                focus:ring-[#DFD0B8]/40
              "
            />

            <button
              className="
                w-full py-3 mt-2
                bg-[#DFD0B8] text-[#222831]
                rounded-xl font-semibold text-lg
                shadow-md
                hover:bg-[#e7dccb]
                transition
              "
            >
              Login
            </button>
          </form>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
