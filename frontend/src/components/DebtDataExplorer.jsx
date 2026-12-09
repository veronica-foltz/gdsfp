frontend/src/components/DebtDataExplorer.jsx

import { useEffect, useState } from "react";
import axios from "axios";

import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

const API =
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:8000";

const sources = {
  world_bank: {
    name: "World Bank",
    description: "Central government debt",
    color: "#38bdf8",
    endpoint: "/economic/USA/debt",
  },

  imf: {
    name: "IMF",
    description: "General government gross debt",
    color: "#34d399",
    endpoint: "/data-sources/imf/USA/debt_to_gdp",
  },

  fred: {
    name: "FRED",
    description: "Federal debt as a percentage of GDP",
    color: "#a78bfa",
    endpoint: "/data-sources/fred/debt_to_gdp",
  },
};

export default function DebtDataExplorer() {
  const [source, setSource] = useState("fred");
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const selectedSource = sources[source];

  useEffect(() => {
    const controller = new AbortController();

    async function loadData() {
      setLoading(true);
      setError("");
      setRecords([]);

      try {
        const response = await axios.get(
          `${API}${selectedSource.endpoint}`,
          {
            signal: controller.signal,
          }
        );

        const data = response.data.records
          .map((record) => ({
            period: String(record.date ?? record.year),
            debt: Number(record.value),
          }))
          .filter(
            (record) =>
              Number.isFinite(record.debt) &&
              Number(record.period.slice(0, 4)) >= 1990
          )
          .sort((a, b) =>
            a.period.localeCompare(b.period)
          );

        if (!controller.signal.aborted) {
          setRecords(data);
        }
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(
            "Unable to retrieve economic data."
          );
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadData();

    return () => controller.abort();
  }, [source, selectedSource]);

  const latest = records[records.length - 1];

  return (
    <div className="panel debt-explorer">
      <h2>United States Debt Data Explorer</h2>

      <p>
        Explore sovereign debt measurements from
        multiple economic data providers.
      </p>

      <div className="source-selector">
        {Object.entries(sources).map(
          ([key, item]) => (
            <button
              key={key}
              type="button"
              className={
                source === key
                  ? "source-button active-source"
                  : "source-button"
              }
              onClick={() => setSource(key)}
            >
              {item.name}
            </button>
          )
        )}
      </div>

      {loading && <p>Loading economic data...</p>}

      {error && (
        <div className="error">{error}</div>
      )}

      {!loading && !error && !latest && (
        <p>No observations available.</p>
      )}

      {!loading && !error && latest && (
        <>
          <div className="stats-grid">
            <div className="panel">
              <p>
                {source === "imf"
                  ? "Last Published Period"
                  : "Latest Available Debt-to-GDP"}
              </p>

              <h2
                style={{
                  color: selectedSource.color,
                }}
              >
                {latest.debt.toFixed(2)}%
              </h2>

              <p>{selectedSource.description}</p>
            </div>

            <div className="panel">
              <p>Reporting Period</p>
              <h2>{latest.period}</h2>
              <p>Source: {selectedSource.name}</p>
            </div>
          </div>

          <ResponsiveContainer
            width="100%"
            height={350}
          >
            <LineChart data={records}>
              <CartesianGrid
                stroke="#263449"
                strokeDasharray="3 3"
              />

              <XAxis
                dataKey="period"
                stroke="#94a3b8"
                tickFormatter={(value) =>
                  value.slice(0, 4)
                }
                minTickGap={45}
              />

              <YAxis
                stroke="#94a3b8"
                tickFormatter={(value) =>
                  `${value}%`
                }
              />

              <Tooltip
                contentStyle={{
                  background: "#111c2e",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                }}
                labelStyle={{
                  color: "#e2e8f0",
                }}
                formatter={(value) => [
                  `${Number(value).toFixed(2)}%`,
                  "Debt-to-GDP",
                ]}
              />

              <Line
                type="linear"
                dataKey="debt"
                stroke={selectedSource.color}
                strokeWidth={3}
                dot={false}
                name="Debt-to-GDP"
              />
            </LineChart>
          </ResponsiveContainer>
        </>
      )}

      {source === "imf" && (
        <p className="disclaimer">
          IMF data may include historical estimates
          and future projections. The last published
          period is not necessarily an observed value.
        </p>
      )}

      <p className="disclaimer">
        Debt measurements differ by government
        coverage, methodology and reporting frequency.
        These series should not be treated as
        interchangeable.
      </p>
    </div>
  );
}