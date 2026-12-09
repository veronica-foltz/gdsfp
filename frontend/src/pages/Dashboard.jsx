import { useEffect, useState } from "react";
import {
  Globe,
  TrendingUp,
  Landmark,
  Activity,
} from "lucide-react";

import { Link } from "react-router-dom";
import StatCard from "../components/StatCard";
import {
  getCountryProfile,
  getHealth,
} from "../services/api";

//import DebtDataExplorer from "../components/DebtDataExplorer";

export default function Dashboard() {
  const [profile, setProfile] = useState(null);
  const [health, setHealth] = useState("Checking");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    getHealth()
      .then((data) => {
        if (active) setHealth(data.status);
      })
      .catch(() => {
        if (active) setHealth("Unavailable");
      });

    getCountryProfile("USA")
      .then((data) => {
        if (active) setProfile(data);
      })
      .catch(() => {
        if (active) {
          setError("Unable to retrieve economic data.");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const percent = (value) =>
    value == null ? "—" : `${(value * 100).toFixed(2)}%`;

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Global Debt Intelligence</h1>
          <p>
            Sovereign debt forecasting and financial risk analytics
          </p>
        </div>

        <span className="status">
          API: {health}
        </span>
      </header>

      <h2 className="section-title">
        United States Economic Overview
      </h2>

      {loading && <p>Loading economic indicators...</p>}
      {error && <div className="error">{error}</div>}

      <div className="stats-grid">
        <StatCard
          title="Debt-to-GDP"
          value={percent(profile?.debt_to_gdp)}
          subtitle="Reported government debt"
          icon={Landmark}
        />

        <StatCard
          title="Nominal GDP Growth"
          value={percent(profile?.nominal_gdp_growth)}
          subtitle="Growth including GDP deflator"
          icon={TrendingUp}
        />

        <StatCard
          title="Government Revenue"
          value={percent(profile?.revenue_to_gdp)}
          subtitle="Revenue as a share of GDP"
          icon={Activity}
        />

        <StatCard
          title="Reporting Year"
          value={profile?.year ?? "—"}
          subtitle="Latest aligned World Bank data"
          icon={Globe}
        />
      </div>

      {/*<DebtDataExplorer />*/}

      <div className="panel">
        <h2>Financial Analytics Workspace</h2>

        <p>
          Explore sovereign debt trajectories, evaluate fiscal
          policy decisions and analyze long-term economic risk.
        </p>

        <div className="feature-grid">
          {[
            ["Debt Forecasting", "/forecast",
              "Project future debt-to-GDP ratios."],
            ["Monte Carlo Simulation", "/monte-carlo",
              "Evaluate uncertainty and fiscal risk."],
            ["Country Comparison", "/countries",
              "Compare international debt sustainability."],
            ["Scenario Analysis", "/scenarios",
              "Evaluate alternative economic assumptions."],
            ["Sensitivity Analysis", "/sensitivity",
              "Identify influential economic variables."],
            ["Historical Backtesting", "/backtesting",
              "Evaluate historical model performance."],
          ].map(([title, path, description]) => (
            <Link
              to={path}
              className="feature-card"
              key={path}
            >
              <h3>{title}</h3>
              <p>{description}</p>
              <span>Explore →</span>
            </Link>
          ))}
        </div>
      </div>

      <p className="disclaimer">
        Data source: World Bank. Historical indicators may be
        incomplete or revised. Model outputs are illustrative
        projections, not guaranteed economic outcomes.
      </p>
    </div>
  );
}