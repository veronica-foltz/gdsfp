import { useState } from "react";
import { compareCountries } from "../services/api";
import AnalyticsChart from "../components/AnalyticsChart";
import NumberField from "../components/NumberField";

const colors = [
  "#38bdf8",
  "#34d399",
  "#f59e0b",
  "#a78bfa",
  "#f87171",
];

const initialCountries = [
  { code: "USA", interest_rate: 5, primary_balance: -4 },
  { code: "JPN", interest_rate: 1, primary_balance: -1 },
  { code: "DEU", interest_rate: 2.5, primary_balance: 0 },
];

const percent = (value) =>
  value == null ? "—" : `${(value * 100).toFixed(2)}%`;

export default function CountryComparison() {
  const [countries, setCountries] = useState(initialCountries);
  const [years, setYears] = useState(30);
  const [threshold, setThreshold] = useState(200);
  const [metric, setMetric] = useState("fiscal_adjustment_required");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function updateCountry(index, name, value) {
    setCountries((previous) =>
      previous.map((country, i) =>
        i === index
          ? { ...country, [name]: value }
          : country
      )
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const assumptions = {};

      for (const country of countries) {
        const code = country.code.trim().toUpperCase();

        if (!/^[A-Z]{3}$/.test(code)) {
          throw new Error("Enter valid three-letter country codes.");
        }

        if (Object.hasOwn(assumptions, code)) {
          throw new Error("Duplicate countries are not allowed.");
        }

        assumptions[code] = {
          interest_rate: Number(country.interest_rate) / 100,
          primary_balance: Number(country.primary_balance) / 100,
        };
      }

      const response = await compareCountries({
          countries: assumptions,
          years: Number(years),
          stress_threshold: Number(threshold) / 100,
          ranking_metric: metric,
          descending: true,
      });

      setResult({
        ...response,
        threshold: Number(threshold),
      });
    } catch (err) {
      const detail = err.response?.data?.detail;

      setError(
        typeof detail === "string"
          ? detail
          : err.response
            ? `Country comparison failed (HTTP ${err.response.status}). Please try again.`
            : err.code === "ECONNABORTED"
              ? "Economic data retrieval timed out. Try fewer countries or retry in a moment."
              : err.message
      );
    } finally {
      setLoading(false);
    }
  }

  const forecasts = Object.entries(result?.forecasts || {});
  const yearMap = new Map();

  for (const [code, forecast] of forecasts) {
    for (const projection of forecast.projections) {
      if (!yearMap.has(projection.year)) {
        yearMap.set(projection.year, {
          year: projection.year,
        });
      }

      yearMap.get(projection.year)[code] =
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
          <h1>International Debt Comparison</h1>
          <p>Compare sovereign debt trajectories across economies.</p>
        </div>
      </header>

      <div className="panel">
        <h2>Country Assumptions</h2>

        <form onSubmit={handleSubmit}>
          {countries.map((country, index) => (
            <div className="country-input-row" key={index}>
              <div className="form-grid">
                <label>
                  Country Code
                  <input
                    value={country.code}
                    maxLength={3}
                    required
                    onChange={(event) =>
                      updateCountry(
                        index,
                        "code",
                        event.target.value.toUpperCase()
                      )
                    }
                  />
                </label>

                <NumberField
                  label="Interest Rate (%)"
                  name="interest_rate"
                  value={country.interest_rate}
                  min={0}
                  onChange={(name, value) =>
                    updateCountry(index, name, value)
                  }
                />

                <NumberField
                  label="Primary Balance (%)"
                  name="primary_balance"
                  value={country.primary_balance}
                  onChange={(name, value) =>
                    updateCountry(index, name, value)
                  }
                />
              </div>

              <button
                type="button"
                className="secondary-button"
                disabled={countries.length === 1}
                onClick={() =>
                  setCountries((previous) =>
                    previous.filter((_, i) => i !== index)
                  )
                }
              >
                Remove Country
              </button>
            </div>
          ))}

          <button
            type="button"
            className="secondary-button"
            disabled={countries.length >= 10}
            onClick={() =>
              setCountries((previous) => [
                ...previous,
                {
                  code: "",
                  interest_rate: 5,
                  primary_balance: -3,
                },
              ])
            }
          >
            + Add Country
          </button>

          <div className="form-grid">
            <NumberField
              label="Forecast Horizon"
              name="years"
              value={years}
              min={1}
              max={100}
              step={1}
              onChange={(_, value) => setYears(value)}
            />

            <NumberField
              label="Stress Threshold (%)"
              name="threshold"
              value={threshold}
              min={0.01}
              onChange={(_, value) => setThreshold(value)}
            />

            <label>
              Ranking Metric
              <select
                value={metric}
                onChange={(event) => setMetric(event.target.value)}
              >
                <option value="fiscal_adjustment_required">
                  Fiscal Adjustment Required
                </option>
                <option value="final_debt_to_gdp">
                  Projected Debt-to-GDP
                </option>
                <option value="initial_debt_to_gdp">
                  Initial Debt-to-GDP
                </option>
                <option value="debt_change">
                  Debt Change
                </option>
                <option value="interest_growth_differential">
                  Interest-Growth Differential
                </option>
              </select>
            </label>
          </div>

          <button type="submit" disabled={loading}>
            {loading ? "Retrieving economic data..." : "Compare Countries"}
          </button>
        </form>

        {error && <div className="error">{error}</div>}
      </div>

      {result && (
        <>
          <div className="stats-grid">
            {[
              ["Countries Requested", result.requested_countries],
              ["Successful Forecasts", result.successful_countries],
              ["Unavailable Countries", result.failed_countries],
            ].map(([label, value]) => (
              <div className="panel" key={label}>
                <p>{label}</p>
                <h2>{value}</h2>
              </div>
            ))}
          </div>

          {Object.entries(result.errors || {}).map(([code, message]) => (
            <div className="error" key={code}>
              {code}: {message}
            </div>
          ))}

          {forecasts.length > 0 && (
            <>
              <AnalyticsChart
                title="International Debt Trajectories"
                data={chartData}
                threshold={result.threshold}
                lines={forecasts.map(([code], index) => ({
                  key: code,
                  name: code,
                  color: colors[index % colors.length],
                  width: 3,
                }))}
              />

              <div className="panel">
                <h2>Comparative Fiscal Rankings</h2>

                <div className="table-wrapper">
                  <table className="analytics-table">
                    <thead>
                      <tr>
                        <th>Rank</th>
                        <th>Country</th>
                        <th>Base Year</th>
                        <th>Initial Debt</th>
                        <th>Final Debt</th>
                        <th>Fiscal Adjustment</th>
                        <th>Direction</th>
                        <th>Threshold Year</th>
                      </tr>
                    </thead>

                    <tbody>
                      {result.rankings.map((item) => (
                        <tr key={item.country_code}>
                          <td>{item.rank ?? "—"}</td>
                          <td>{item.country_code}</td>
                          <td>{item.start_year}</td>
                          <td>{percent(item.initial_debt_to_gdp)}</td>
                          <td>{percent(item.final_debt_to_gdp)}</td>
                          <td>
                            {percent(item.fiscal_adjustment_required)}
                          </td>
                          <td>{item.debt_direction}</td>
                          <td>{item.threshold_year ?? "Not reached"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </>
      )}

      <p className="disclaimer">
        Source: World Bank central government debt data.
        Each forecast uses the latest common year for debt and GDP growth data.
        Countries may have different reporting years.
        Forecasts use historical nominal GDP growth and
        user-defined fiscal assumptions. Rankings are
        model-based comparisons, not credit ratings.
      </p>
    </div>
  );
}
