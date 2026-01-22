import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";

const LogoutPage = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex items-center justify-center bg-black px-6">
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.5 }}
        className="bg-black w-full max-w-4xl rounded-3xl shadow-2xl p-12 flex
                   items-center justify-between"
      >
        {/* Sad face */}
        <div className="text-[200px]">😟</div>

        {/* Text */}
        <div className="ml-10">
          <h1 className="text-6xl font-bold text-white mb-4">Oops!</h1>
          <p className="text-white/80 text-xl mb-8">you've been logged out.</p>

          <button
            onClick={() => navigate("/login")}
            className="px-8 py-4 bg-white text-black rounded-full text-lg 
                       font-semibold shadow hover:scale-105 transition"
          >
            Log back in
          </button>
        </div>
      </motion.div>
    </div>
  );
};

export default LogoutPage;
