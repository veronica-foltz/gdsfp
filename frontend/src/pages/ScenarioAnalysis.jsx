import { useState } from "react";
import axios from "axios";

import NumberField from "../components/NumberField";
import AnalyticsChart from "../components/AnalyticsChart";

const API =
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:8000";

const initialForm = {
  initial_debt: 125,
  interest_rate: 5,
  gdp_growth: 3,
  primary_balance: -4,
  start_year: 2026,
  years: 30,
  stress_threshold: 200,
  interest_rate_change: 0,
  gdp_growth_change: 0,
  primary_balance_change: 2,
};

const fields = [
  ["initial_debt", "Initial Debt-to-GDP (%)", 0],
  ["interest_rate", "Interest Rate (%)", 0],
  ["gdp_growth", "Nominal GDP Growth (%)", -99.99],
  ["primary_balance", "Primary Balance (%)"],
  ["start_year", "Starting Year", 1900, 2100, 1],
  ["years", "Forecast Horizon", 1, 100, 1],
  ["stress_threshold", "Stress Threshold (%)", 0.01],
];

const policyFields = [
  ["interest_rate_change", "Interest Rate Change (pp)"],
  ["gdp_growth_change", "GDP Growth Change (pp)"],
  ["primary_balance_change", "Primary Balance Change (pp)"],
];

const colors = {
  baseline: "#38bdf8",
  optimistic: "#34d399",
  pessimistic: "#f87171",
  policy: "#a78bfa",
};

const percent = (value) =>
  `${(value * 100).toFixed(2)}%`;

export default function ScenarioAnalysis() {
  const [form, setForm] = useState(initialForm);
  const [mode, setMode] = useState("scenarios");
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

    const common = {
      initial_debt: Number(form.initial_debt) / 100,
      start_year: Number(form.start_year),
      years: Number(form.years),
      stress_threshold:
        Number(form.stress_threshold) / 100,
    };

    const baseline = {
      interest_rate: Number(form.interest_rate) / 100,
      gdp_growth: Number(form.gdp_growth) / 100,
      primary_balance: Number(form.primary_balance) / 100,
    };

    try {
      if (mode === "scenarios") {
        const response = await axios.post(
          `${API}/scenarios/compare`,
          {
            ...common,
            scenarios: {
              baseline,

              optimistic: {
                interest_rate: Math.max(
                  0,
                  baseline.interest_rate - 0.02
                ),
                gdp_growth: baseline.gdp_growth + 0.02,
                primary_balance:
                  baseline.primary_balance + 0.03,
              },

              pessimistic: {
                interest_rate:
                  baseline.interest_rate + 0.02,
                gdp_growth: Math.max(
                  -0.99,
                  baseline.gdp_growth - 0.02
                ),
                primary_balance:
                  baseline.primary_balance - 0.02,
              },
            },
          }
        );

        setResult({
          scenarios: response.data,
          threshold: Number(form.stress_threshold),
        });
      } else {
        const response = await axios.post(
          `${API}/scenarios/policy`,
          {
            ...common,
            ...baseline,

            interest_rate_change:
              Number(form.interest_rate_change) / 100,

            gdp_growth_change:
              Number(form.gdp_growth_change) / 100,

            primary_balance_change:
              Number(form.primary_balance_change) / 100,
          }
        );

        setResult({
          scenarios: {
            baseline: response.data.baseline,
            policy: response.data.policy,
          },
          debtReduction: response.data.debt_reduction,
          threshold: Number(form.stress_threshold),
        });
      }
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : "Scenario analysis failed."
      );
    } finally {
      setLoading(false);
    }
  }

  const scenarios = Object.entries(
    result?.scenarios || {}
  );

  const yearMap = new Map();

  for (const [name, scenario] of scenarios) {
    for (const projection of scenario.projections) {
      if (!yearMap.has(projection.year)) {
        yearMap.set(projection.year, {
          year: projection.year,
        });
      }

      yearMap.get(projection.year)[name] =
        projection.debt_to_gdp * 100;
    }
  }

  const chartData = [...yearMap.values()].sort(
    (a, b) => a.year - b.year
  );

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Scenario & Fiscal Policy Analysis</h1>
          <p>
            Evaluate alternative economic conditions
            and government policy decisions.
          </p>
        </div>
      </header>

      <div className="panel">
        <h2>Analysis Configuration</h2>

        <form onSubmit={handleSubmit}>
          <label>
            Analysis Type
            <select
              value={mode}
              onChange={(event) => {
                setMode(event.target.value);
                setResult(null);
                setError("");
              }}
              disabled={loading}
            >
              <option value="scenarios">
                Economic Scenario Comparison
              </option>

              <option value="policy">
                Fiscal Policy Comparison
              </option>
            </select>
          </label>

          <div className="form-grid">
            {fields.map(
              ([name, label, min, max, step]) => (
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
              )
            )}
          </div>

          {mode === "policy" && (
            <>
              <h2>Proposed Policy Changes</h2>

              <div className="form-grid">
                {policyFields.map(([name, label]) => (
                  <NumberField
                    key={name}
                    name={name}
                    label={label}
                    value={form[name]}
                    onChange={updateField}
                  />
                ))}
              </div>
            </>
          )}

          {mode === "scenarios" && (
            <p className="disclaimer">
              Optimistic scenario: interest rates decrease
              by up to 2 percentage points, GDP growth
              increases by 2 points, and the primary
              balance improves by 3 points.
              Pessimistic scenario: interest rates rise
              by 2 points, GDP growth falls by up to
              2 points, and the primary balance
              deteriorates by 2 points.
            </p>
          )}

          <button type="submit" disabled={loading}>
            {loading
              ? "Analyzing..."
              : "Run Scenario Analysis"}
          </button>
        </form>

        {error && <div className="error">{error}</div>}
      </div>

      {result && (
        <>
          <div className="stats-grid">
            {scenarios.map(([name, scenario]) => (
              <div className="panel" key={name}>
                <p style={{ textTransform: "capitalize" }}>
                  {name} Final Debt
                </p>

                <h2 style={{ color: colors[name] }}>
                  {percent(scenario.final_debt_to_gdp)}
                </h2>

                <p>
                  Threshold:{" "}
                  {scenario.threshold_year ?? "Not reached"}
                </p>
              </div>
            ))}

            {result.debtReduction != null && (
              <div className="panel">
                <p>Policy Debt Reduction</p>
                <h2>
                  {(result.debtReduction * 100).toFixed(2)} pp
                </h2>
              </div>
            )}
          </div>

          <AnalyticsChart
            title="Comparative Debt Projections"
            data={chartData}
            threshold={result.threshold}
            lines={scenarios.map(([name]) => ({
              key: name,
              name:
                name.charAt(0).toUpperCase() +
                name.slice(1),
              color: colors[name],
              width: 3,
            }))}
          />

          <div className="panel">
            <h2>Detailed Scenario Results</h2>

            <div className="table-wrapper">
              <table className="analytics-table">
                <thead>
                  <tr>
                    <th>Scenario</th>
                    <th>Final Debt</th>
                    <th>Stabilizing Balance</th>
                    <th>Fiscal Adjustment</th>
                    <th>Threshold Year</th>
                  </tr>
                </thead>

                <tbody>
                  {scenarios.map(([name, scenario]) => (
                    <tr key={name}>
                      <td>{name}</td>

                      <td>
                        {percent(scenario.final_debt_to_gdp)}
                      </td>

                      <td>
                        {percent(scenario.stabilizing_balance)}
                      </td>

                      <td>
                        {percent(
                          scenario.fiscal_adjustment_required
                        )}
                      </td>

                      <td>
                        {scenario.threshold_year ??
                          "Not reached"}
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
        Scenarios represent hypothetical economic
        conditions rather than predictions of future
        government policy.
      </p>
    </div>
  );
}