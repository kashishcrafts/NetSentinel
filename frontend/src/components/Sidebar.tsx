import { NavLink } from "react-router-dom";

const navItems = [
  { label: "Dashboard", path: "/" },
  { label: "Threats", path: "/threats" },
  { label: "Alerts", path: "/alerts" },
  { label: "Incidents", path: "/incidents" },
  { label: "Reports", path: "/reports" },
  { label: "Analytics", path: "/analytics" },
  { label: "Threat Intelligence", path: "/threat-intelligence" },
  { label: "IOC Center", path: "/ioc-center" },
  { label: "Threat Hunting", path: "/threat-hunting" },
  { label: "MITRE ATT&CK", path: "/mitre" },
  { label: "Audit Logs", path: "/audit-logs" },
  { label: "User Management", path: "/users" },
  { label: "Settings", path: "/settings" },
];

function Sidebar() {
  return (
    <aside className="w-full overflow-y-auto border-b border-cyber-700 bg-cyber-800 lg:sticky lg:top-0 lg:h-screen lg:w-72 lg:shrink-0 lg:border-b-0 lg:border-r">
      <div className="flex flex-col px-4 py-6 sm:px-6">
        <p className="mb-8 px-4 font-display text-3xl leading-none">NetSentinel</p>
        <nav className="flex flex-wrap gap-1 lg:block lg:space-y-1">
          {navItems.map((item) => (
            <NavLink
              to={item.path}
              key={item.label}
              className={({ isActive }) =>
                `block rounded-full px-4 py-2 transition ${
                  isActive
                    ? "bg-cyan-400"
                    : "text-slate-300 hover:bg-cyber-700 hover:text-white"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </aside>
  );
}

export default Sidebar;
