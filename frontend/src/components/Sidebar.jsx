import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  TrendingUp,
  Globe,
  ChartNoAxesCombined,
  Activity,
  SlidersHorizontal,
  History,
  Landmark,
} from "lucide-react";

const navigation = [
  { name: "Dashboard", path: "/", icon: LayoutDashboard },
  { name: "Debt Forecast", path: "/forecast", icon: TrendingUp },
  { name: "Country Comparison", path: "/countries", icon: Globe },
  { name: "Scenario Analysis", path: "/scenarios", icon: ChartNoAxesCombined },
  { name: "Monte Carlo", path: "/monte-carlo", icon: Activity },
  { name: "Sensitivity Analysis", path: "/sensitivity", icon: SlidersHorizontal },
  { name: "Backtesting", path: "/backtesting", icon: History },
];

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="brand">
        <Landmark size={30} />
        <div>
          <h2>GDS&FP</h2>
          <span>Financial Intelligence</span>
        </div>
      </div>

      <div className="nav-label">ANALYTICS</div>

      <nav>
        {navigation.map(({ name, path, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === "/"}
            className={({ isActive }) =>
              `nav-link ${isActive ? "active" : ""}`
            }
          >
            <Icon size={19} />
            {name}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span>GDS&FP v1.0</span>
        <small>Global Debt Analytics</small>
      </div>
    </aside>
  );
}