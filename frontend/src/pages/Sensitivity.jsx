import { useState } from "react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  Cell,
} from "recharts";

import NumberField from "../components/NumberField";
import StatCard from "../components/StatCard";

import { runSensitivity } from "../services/api";

const initialForm = {
  initial_debt: 125,
  interest_rate: 5,
  gdp_growth: 3,
  primary_balance: -4,
  start_year: 2026,
  years: 30,
  change: 1,
};

const fields = [
  ["initial_debt", "Initial Debt-to-GDP (%)", 0],
  ["interest_rate", "Interest Rate (%)", 0],
  ["gdp_growth", "Nominal GDP Growth (%)", -99.99],
  ["primary_balance", "Primary Balance (%)"],
  ["start_year", "Starting Year", 1900, 2100, 1],
  ["years", "Forecast Horizon", 1, 100, 1],
  ["change", "Variable Change (Percentage Points)", 0.01],
];

const names = {
  interest_rate: "Interest Rate",
  gdp_growth: "GDP Growth",
  primary_balance: "Primary Balance",
};

export default function Sensitivity() {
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
      const data = await runSensitivity({
        initial_debt: Number(form.initial_debt) / 100,
        interest_rate: Number(form.interest_rate) / 100,
        gdp_growth: Number(form.gdp_growth) / 100,
        primary_balance: Number(form.primary_balance) / 100,
        start_year: Number(form.start_year),
        years: Number(form.years),
        change: Number(form.change) / 100,
      });

      setResult(data.results);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Sensitivity analysis failed."
      );
    } finally {
      setLoading(false);
    }
  }

  const chartData = result
    ? Object.entries(result)
        .map(([key, value]) => ({
          name: names[key] || key,
          baseline: value.baseline * 100,
          adjusted: value.adjusted * 100,
          impact: value.difference * 100,
          sensitivity: value.sensitivity,
        }))
        .sort(
          (a, b) =>
            Math.abs(b.impact) - Math.abs(a.impact)
        )
    : [];

  const mostInfluential = chartData[0];

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Economic Sensitivity Analysis</h1>
          <p>
            Identify which economic variables have the
            greatest impact on sovereign debt.
          </p>
        </div>
      </header>

      <div className="panel">
        <h2>Economic Assumptions</h2>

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
              ? "Analyzing..."
              : "Run Sensitivity Analysis"}
          </button>
        </form>

        {error && <div className="error">{error}</div>}
      </div>

      {result && mostInfluential && (
        <>
          <div className="stats-grid">
            <StatCard
              title="Baseline Final Debt"
              value={`${mostInfluential.baseline.toFixed(2)}%`}
              subtitle="Unchanged economic assumptions"
            />

            <StatCard
              title="Most Influential Variable"
              value={mostInfluential.name}
              subtitle="Largest absolute debt impact"
            />

            <StatCard
              title="Largest Debt Impact"
              value={`${mostInfluential.impact.toFixed(2)} pp`}
              subtitle="Change in final debt-to-GDP"
            />

            <StatCard
              title="Variables Analyzed"
              value={chartData.length}
              subtitle="Individual economic shocks"
            />
          </div>

          <div className="panel">
            <h2>Impact on Final Debt-to-GDP</h2>

            <ResponsiveContainer width="100%" height={320}>
              <BarChart
                data={chartData}
                layout="vertical"
                margin={{
                  left: 20,
                  right: 25,
                }}
              >
                <CartesianGrid
                  stroke="#253449"
                  strokeDasharray="3 3"
                />

                <XAxis
                  type="number"
                  stroke="#94a3b8"
                  tickFormatter={(value) => `${value} pp`}
                />

                <YAxis
                  type="category"
                  dataKey="name"
                  stroke="#94a3b8"
                  width={115}
                />

                <Tooltip
                  formatter={(value) => [
                    `${Number(value).toFixed(2)} pp`,
                    "Debt Impact",
                  ]}
                  contentStyle={{
                    background: "#172235",
                    border: "1px solid #334155",
                  }}
                  labelStyle={{
                    color: "#ffffff",
                  }}
                  itemStyle={{
                    color: "#ffffff",
                  }}
                />

                <ReferenceLine x={0} stroke="#94a3b8" />

                <Bar
                  dataKey="impact"
                  radius={[3, 3, 3, 3]}
                >
                  {chartData.map((item) => (
                    <Cell
                      key={item.name}
                      fill={
                        item.impact > 0
                          ? "#f87171"
                          : "#34d399"
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="panel">
            <h2>Detailed Sensitivity Results</h2>

            <div className="table-wrapper">
              <table className="analytics-table">
                <thead>
                  <tr>
                    <th>Variable</th>
                    <th>Baseline Debt</th>
                    <th>Adjusted Debt</th>
                    <th>Impact</th>
                    <th>Sensitivity</th>
                  </tr>
                </thead>

                <tbody>
                  {chartData.map((item) => (
                    <tr key={item.name}>
                      <td>{item.name}</td>

                      <td>{item.baseline.toFixed(2)}%</td>

                      <td>{item.adjusted.toFixed(2)}%</td>

                      <td
                        className={
                          item.impact > 0
                            ? "negative-value"
                            : "positive-value"
                        }
                      >
                        {item.impact.toFixed(2)} pp
                      </td>

                      <td>
                        {item.sensitivity.toFixed(2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}

      <p className="disclaimer">
        Each variable is increased independently while
        other assumptions remain constant. Results are
        model-dependent and may change with the size
        of the economic shock.
      </p>
    </div>
  );
}