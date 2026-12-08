import { useState } from "react";

import {
  Activity,
  TrendingUp,
  AlertTriangle,
  BarChart3,
} from "lucide-react";

import StatCard from "../components/StatCard";
import NumberField from "../components/NumberField";
import AnalyticsChart from "../components/AnalyticsChart";

import { runMonteCarlo } from "../services/api";

const initialForm = {
  initial_debt: 125,
  interest_rate_mean: 5,
  interest_rate_std: 1,
  gdp_growth_mean: 3,
  gdp_growth_std: 2,
  primary_balance_mean: -4,
  primary_balance_std: 1.5,
  start_year: 2026,
  years: 30,
  simulations: 10000,
  stress_threshold: 200,
  seed: 42,
};

const fields = [
  ["initial_debt", "Initial Debt-to-GDP (%)", 0],
  ["interest_rate_mean", "Mean Interest Rate (%)", 0, 100],
  ["interest_rate_std", "Interest Rate Volatility (%)", 0, 100],
  ["gdp_growth_mean", "Mean GDP Growth (%)", -99, 100],
  ["gdp_growth_std", "GDP Growth Volatility (%)", 0, 100],
  ["primary_balance_mean", "Mean Primary Balance (%)", -100, 100],
  ["primary_balance_std", "Primary Balance Volatility (%)", 0, 100],
  ["start_year", "Starting Year", 1900, 2100, 1],
  ["years", "Forecast Horizon", 1, 100, 1],
  ["simulations", "Number of Simulations", 1, 50000, 1],
  ["stress_threshold", "Stress Threshold (%)", 0.01],
  ["seed", "Random Seed", 0, undefined, 1],
];

const percent = (value) =>
  `${(value * 100).toFixed(2)}%`;

export default function MonteCarlo() {
  const [form, setForm] = useState(initialForm);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function updateField(name, value) {
    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const payload = {
        initial_debt: Number(form.initial_debt) / 100,

        interest_rate_mean:
          Number(form.interest_rate_mean) / 100,

        interest_rate_std:
          Number(form.interest_rate_std) / 100,

        gdp_growth_mean:
          Number(form.gdp_growth_mean) / 100,

        gdp_growth_std:
          Number(form.gdp_growth_std) / 100,

        primary_balance_mean:
          Number(form.primary_balance_mean) / 100,

        primary_balance_std:
          Number(form.primary_balance_std) / 100,

        start_year: Number(form.start_year),
        years: Number(form.years),
        simulations: Number(form.simulations),

        stress_threshold:
          Number(form.stress_threshold) / 100,

        seed: Number(form.seed),
      };

      const data = await runMonteCarlo(payload);

      setResult({
        ...data,
        threshold: Number(form.stress_threshold),
      });
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Simulation failed. Check your inputs."
      );
    } finally {
      setLoading(false);
    }
  }

  const chartData =
    result?.annual_projections.map((item) => ({
      year: item.year,
      mean: item.mean * 100,
      median: item.median * 100,
      p5: item.p5 * 100,
      p95: item.p95 * 100,
      probability: item.threshold_probability * 100,
    })) ?? [];

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Monte Carlo Risk Simulation</h1>
          <p>
            Quantify uncertainty in long-term sovereign
            debt projections.
          </p>
        </div>
      </header>

      <div className="panel">
        <h2>Simulation Parameters</h2>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            {fields.map(([name, label, min, max, step]) => (
              <NumberField
                key={name}
                name={name}
                label={label}
                value={form[name]}
                onChange={updateField}
                min={min}
                max={max}
                step={step}
              />
            ))}
          </div>

          <button disabled={loading} type="submit">
            {loading
              ? "Running simulations..."
              : "Run Monte Carlo Simulation"}
          </button>
        </form>

        {error && <div className="error">{error}</div>}
      </div>

      {result && (
        <>
          <div className="stats-grid">
            <StatCard
              title="Mean Final Debt"
              value={percent(result.final_mean)}
              subtitle="Average simulated outcome"
              icon={TrendingUp}
            />

            <StatCard
              title="Median Final Debt"
              value={percent(result.final_median)}
              subtitle="50th percentile outcome"
              icon={BarChart3}
            />

            <StatCard
              title="Threshold Crossing Risk"
              value={percent(result.crossing_probability)}
              subtitle="Probability of reaching threshold"
              icon={AlertTriangle}
            />

            <StatCard
              title="Simulations"
              value={result.simulations.toLocaleString()}
              subtitle="Generated debt trajectories"
              icon={Activity}
            />
          </div>

          <AnalyticsChart
            title="Simulated Debt Distribution"
            data={chartData}
            threshold={result.threshold}
            lines={[
              {
                key: "p95",
                name: "95th Percentile",
                color: "#f87171",
                dash: "5 5",
              },
              {
                key: "mean",
                name: "Mean",
                color: "#38bdf8",
                width: 3,
              },
              {
                key: "median",
                name: "Median",
                color: "#a78bfa",
              },
              {
                key: "p5",
                name: "5th Percentile",
                color: "#34d399",
                dash: "5 5",
              },
            ]}
          />

          <AnalyticsChart
            title="Annual Threshold Probability"
            data={chartData}
            lines={[
              {
                key: "probability",
                name: "Threshold Probability",
                color: "#f59e0b",
                width: 3,
              },
            ]}
          />

          <div className="stats-grid">
            <StatCard
              title="5th Percentile"
              value={percent(result.final_p5)}
              subtitle="Lower simulated outcome"
            />

            <StatCard
              title="95th Percentile"
              value={percent(result.final_p95)}
              subtitle="Upper simulated outcome"
            />

            <StatCard
              title="Standard Deviation"
              value={percent(result.final_std)}
              subtitle="Final debt dispersion"
            />

            <StatCard
              title="Final Threshold Risk"
              value={percent(result.final_threshold_probability)}
              subtitle="Probability at forecast horizon"
            />
          </div>
        </>
      )}

      <p className="disclaimer">
        Simulations use user-defined economic assumptions
        and independent random sampling. Threshold
        probabilities do not represent probabilities of
        sovereign default.
      </p>
    </div>
  );
}