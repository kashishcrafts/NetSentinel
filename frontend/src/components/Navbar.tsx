import { Link } from "react-router-dom";

function Navbar() {
  return (
    <header className="border-b border-cyber-700">
      <div className="flex items-center justify-between px-4 py-4 lg:px-10">
        <p className="text-slate-400">Security operations</p>
        <div className="flex items-center gap-3">
          <Link to="/analytics" className="rounded-full border border-cyber-700 px-4 py-2 text-sm text-cyan-200 transition hover:border-cyan-300 hover:text-white">
            Analytics
          </Link>
          <button
            onClick={() => {
              localStorage.removeItem("netsentinel_token");
              window.location.href = "/login";
            }}
            className="rounded-full bg-cyber-500 px-4 py-2 text-sm font-semibold text-slate-900 transition "
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
