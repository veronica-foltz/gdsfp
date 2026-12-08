import { useState } from "react";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
} from "recharts";

import { createForecast } from "../services/api";
import StatCard from "../components/StatCard";

const fields = [
  ["initial_debt", "Initial Debt-to-GDP (%)"],
  ["interest_rate", "Interest Rate (%)"],
  ["gdp_growth", "Nominal GDP Growth (%)"],
  ["primary_balance", "Primary Balance (% of GDP)"],
  ["start_year", "Starting Year"],
  ["years", "Forecast Horizon (Years)"],
  ["threshold", "Stress Threshold (%)"],
];

export default function Forecast() {
  const [form, setForm] = useState({
    initial_debt: 125,
    interest_rate: 5,
    gdp_growth: 3,
    primary_balance: -4,
    start_year: 2026,
    years: 30,
    threshold: 200,
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");

    try {
      const data = await createForecast({
        initial_debt: Number(form.initial_debt) / 100,
        interest_rate: Number(form.interest_rate) / 100,
        gdp_growth: Number(form.gdp_growth) / 100,
        primary_balance: Number(form.primary_balance) / 100,
        start_year: Number(form.start_year),
        years: Number(form.years),
      });

      setResult({
        projections: data.projections,
        threshold: Number(form.threshold),
      });
    } catch {
      setError(
        "Forecast failed. Check your inputs and backend connection."
      );
    } finally {
      setLoading(false);
    }
  }

  const chartData = result?.projections.map((item) => ({
    year: item.year,
    debt: item.debt_to_gdp * 100,
  })) ?? [];

  const first = chartData[0];
  const last = chartData[chartData.length - 1];

  const thresholdYear = chartData.find(
    (item) => item.debt >= result?.threshold
  )?.year;

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Sovereign Debt Forecasting</h1>
          <p>Model long-term government debt trajectories.</p>
        </div>
      </header>

      <div className="panel">
        <h2>Economic Assumptions</h2>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            {fields.map(([key, label]) => (
              <label key={key}>
                {label}
                <input
                  type="number"
                  step={
                    ["years", "start_year"].includes(key)
                      ? "1"
                      : "any"
                  }
                  min={
                    key === "years" ? 1
                    : key === "start_year" ? 1900
                    : key === "threshold" ? 0.01
                    : ["initial_debt", "interest_rate"].includes(key)
                      ? 0
                      : undefined
                  }
                  max={
                    key === "years" ? 100
                    : key === "start_year" ? 2100
                    : undefined
                  }
                  required
                  value={form[key]}
                  onChange={(event) =>
                    setForm({
                      ...form,
                      [key]: event.target.value,
                    })
                  }
                />
              </label>
            ))}
          </div>

          <button disabled={loading} type="submit">
            {loading ? "Calculating..." : "Generate Forecast"}
          </button>
        </form>

        {error && <div className="error">{error}</div>}
      </div>

      {result && (
        <>
          <div className="stats-grid">
            <StatCard
              title="Initial Debt-to-GDP"
              value={`${first.debt.toFixed(2)}%`}
              subtitle={`Year ${first.year}`}
            />

            <StatCard
              title="Projected Debt-to-GDP"
              value={`${last.debt.toFixed(2)}%`}
              subtitle={`Year ${last.year}`}
            />

            <StatCard
              title="Debt Change"
              value={`${(last.debt - first.debt).toFixed(2)} pp`}
              subtitle="Percentage-point change"
            />

            <StatCard
              title="Threshold Year"
              value={thresholdYear ?? "Not reached"}
              subtitle={`${result.threshold}% illustrative threshold`}
            />
          </div>

          <div className="panel">
            <h2>Projected Debt-to-GDP Ratio</h2>

            <ResponsiveContainer width="100%" height={380}>
              <LineChart data={chartData}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  stroke="#253449"
                />

                <XAxis dataKey="year" stroke="#94a3b8" />

                <YAxis
                  stroke="#94a3b8"
                  tickFormatter={(value) => `${value}%`}
                />

                <Tooltip
                  formatter={(value) => [
                    `${Number(value).toFixed(2)}%`,
                    "Debt-to-GDP",
                  ]}
                  contentStyle={{
                    background: "#172235",
                    border: "1px solid #334155",
                    color: "#ffffff",
                  }}
                />

                <ReferenceLine
                  y={result.threshold}
                  stroke="#f87171"
                  strokeDasharray="6 4"
                  label={{
                    value: "Stress threshold",
                    fill: "#f87171",
                    position: "insideTopRight",
                  }}
                />

                <Line
                  type="linear"
                  dataKey="debt"
                  stroke="#38bdf8"
                  strokeWidth={3}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </>
      )}

      <p className="disclaimer">
        A negative primary balance represents a deficit.
        Forecasts assume constant economic conditions.
        The selected stress threshold is illustrative and does
        not predict sovereign default.
      </p>
    </div>
  );
}