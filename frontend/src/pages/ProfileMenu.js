import { useState, useEffect } from "react";
import { ChevronDown, RefreshCcw, LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";

const ProfileMenu = () => {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [username, setUsername] = useState("");

  useEffect(() => {
    const savedUser = localStorage.getItem("cs_user");
    if (savedUser) setUsername(savedUser.split("@")[0]); // name before @
  }, []);

  const logout = () => {
    localStorage.removeItem("cs_token");
    localStorage.removeItem("cs_user");
    navigate("/logout"); // go to custom logout page
  };

  return (
    <div className="fixed top-6 right-6 z-[999]">
      {/* BUTTON */}
      <button
        onClick={() => setOpen(!open)}
        className="px-4 py-2 bg-white/10 text-white backdrop-blur-xl 
                   border border-white/20 rounded-xl flex items-center 
                   gap-2 shadow-lg hover:bg-white/20 transition"
      >
        <span className="font-medium">{username || "User"}</span>
        <ChevronDown size={18} />
      </button>

      {/* DROPDOWN */}
      {open && (
        <div className="mt-2 w-52 bg-white/10 backdrop-blur-xl border border-white/20 
                        rounded-xl shadow-2xl overflow-hidden animate-fadeIn">
          
          <button
            onClick={() => window.location.reload()}
            className="w-full flex items-center gap-3 px-4 py-3 hover:bg-white/20 transition text-white"
          >
            <RefreshCcw size={18} /> Refresh
          </button>

          <button
            onClick={logout}
            className="w-full flex items-center gap-3 px-4 py-3 hover:bg-white/20 transition text-white"
          >
            <LogOut size={18} /> Logout
          </button>
        </div>
      )}
    </div>
  );
};

export default ProfileMenu;
