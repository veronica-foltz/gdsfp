import { useState } from "react";
import axios from "axios";

import NumberField from "../components/NumberField";

const API =
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:8000";

const initialForm = {
  country_code: "USA",
  calibration_start_year: 1990,
  start_year: 2015,
  end_year: 2024,
  interest_rate: 3,
  primary_balance: -3,
  min_observations: 10,
};

const fields = [
  [
    "calibration_start_year",
    "Calibration Start Year",
    1960,
    2100,
    1,
  ],
  ["start_year", "Backtest Start Year", 1960, 2100, 1],
  ["end_year", "Backtest End Year", 1960, 2100, 1],
  ["interest_rate", "Assumed Interest Rate (%)", 0],
  ["primary_balance", "Assumed Primary Balance (%)"],
  ["min_observations", "Minimum Observations", 2, 100, 1],
];

function formatNumber(value, multiplier = 1, suffix = "") {
  return value == null
    ? "—"
    : `${(Number(value) * multiplier).toFixed(2)}${suffix}`;
}

export default function Backtesting() {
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
      const code = form.country_code.trim().toUpperCase();

      if (!/^[A-Z]{3}$/.test(code)) {
        throw new Error("Enter a valid three-letter country code.");
      }

      const response = await axios.post(
        `${API}/backtesting/${code}`,
        {
          calibration_start_year:
            Number(form.calibration_start_year),

          start_year: Number(form.start_year),
          end_year: Number(form.end_year),

          interest_rate:
            Number(form.interest_rate) / 100,

          primary_balance:
            Number(form.primary_balance) / 100,

          min_observations:
            Number(form.min_observations),
        }
      );

      setResult(response.data);
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : err.response
            ? "Historical backtesting failed."
            : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  const performance = result?.performance;
  const model = performance?.model_metrics;
  const benchmark = performance?.benchmark_metrics;

  const metrics = [
    ["Mean Absolute Error", "mae", 100, " pp"],
    ["Mean Squared Error", "mse", 10000, " pp²"],
    ["Root Mean Squared Error", "rmse", 100, " pp"],
    ["Mean Absolute Percentage Error", "mape", 1, "%"],
    ["Forecast Bias", "bias", 100, " pp"],
    [
      "Maximum Absolute Error",
      "maximum_absolute_error",
      100,
      " pp",
    ],
  ];

  return (
    <div>
      <header className="page-header">
        <div>
          <h1>Historical Model Validation</h1>
          <p>
            Evaluate forecasting accuracy against
            historical sovereign debt observations.
          </p>
        </div>
      </header>

      <div className="panel">
        <h2>Backtesting Configuration</h2>

        <form onSubmit={handleSubmit}>
          <div className="form-grid">
            <label>
              Country Code
              <input
                value={form.country_code}
                maxLength={3}
                required
                onChange={(event) =>
                  updateField(
                    "country_code",
                    event.target.value.toUpperCase()
                  )
                }
              />
            </label>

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

          <button type="submit" disabled={loading}>
            {loading
              ? "Evaluating historical data..."
              : "Run Historical Backtest"}
          </button>
        </form>

        {error && <div className="error">{error}</div>}
      </div>

      {result && performance && (
        <>
          <div className="stats-grid">
            <div className="panel">
              <p>Model RMSE</p>
              <h2>
                {formatNumber(model?.rmse, 100, " pp")}
              </h2>
            </div>

            <div className="panel">
              <p>Benchmark RMSE</p>
              <h2>
                {formatNumber(benchmark?.rmse, 100, " pp")}
              </h2>
            </div>

            <div className="panel">
              <p>Model Skill Score</p>
              <h2>
                {formatNumber(performance.skill_score)}
              </h2>
            </div>

            <div className="panel">
              <p>Benchmark Comparison</p>
              <h2
                className={
                  performance.outperforms_benchmark
                    ? "positive-value"
                    : "negative-value"
                }
              >
                {performance.outperforms_benchmark
                  ? "Outperformed"
                  : "Did not outperform"}
              </h2>
            </div>
          </div>

          <div className="panel">
            <h2>Model Performance Evaluation</h2>

            <div className="table-wrapper">
              <table className="analytics-table">
                <thead>
                  <tr>
                    <th>Accuracy Metric</th>
                    <th>Debt Model</th>
                    <th>Persistence Benchmark</th>
                  </tr>
                </thead>

                <tbody>
                  {metrics.map(
                    ([label, key, multiplier, suffix]) => (
                      <tr key={key}>
                        <td>{label}</td>

                        <td>
                          {formatNumber(
                            model?.[key],
                            multiplier,
                            suffix
                          )}
                        </td>

                        <td>
                          {formatNumber(
                            benchmark?.[key],
                            multiplier,
                            suffix
                          )}
                        </td>
                      </tr>
                    )
                  )}
                </tbody>
              </table>
            </div>
          </div>

          <div className="panel">
            <h2>Benchmark Methodology</h2>

            <p>
              The persistence benchmark assumes that
              the initial debt-to-GDP ratio remains
              constant throughout the evaluation period.
            </p>

            <p>
              Comparing our forecasting model against
              this benchmark helps determine whether
              its economic assumptions improve
              historical predictive accuracy.
            </p>
          </div>

          <div className="panel">
            <details>
              <summary>View Detailed Backtest Data</summary>

              <pre className="json-output">
                {JSON.stringify(result, null, 2)}
              </pre>
            </details>
          </div>
        </>
      )}

      <p className="disclaimer">
        Historical validation uses reported economic
        observations and user-defined fiscal assumptions.
        Revised historical data may differ from information
        available at the original forecast date.
        Historical accuracy does not guarantee future
        predictive performance.
      </p>
    </div>
  );
}