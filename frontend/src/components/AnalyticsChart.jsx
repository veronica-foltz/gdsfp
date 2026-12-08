import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ReferenceLine,
} from "recharts";

export default function AnalyticsChart({
  title,
  data,
  lines,
  threshold,
  suffix = "%",
}) {
  return (
    <div className="panel">
      <h2>{title}</h2>

      <ResponsiveContainer width="100%" height={380}>
        <LineChart data={data}>
          <CartesianGrid
            stroke="#253449"
            strokeDasharray="3 3"
          />

          <XAxis
            dataKey="year"
            stroke="#94a3b8"
          />

          <YAxis
            stroke="#94a3b8"
            tickFormatter={(value) => `${value}${suffix}`}
          />

          <Tooltip
            formatter={(value, name) => [
              `${Number(value).toFixed(2)}${suffix}`,
              name,
            ]}
            contentStyle={{
              background: "#172235",
              border: "1px solid #334155",
              color: "#ffffff",
            }}
            labelStyle={{
              color: "#ffffff",
            }}
          />

          <Legend />

          {threshold != null && (
            <ReferenceLine
              y={threshold}
              stroke="#f87171"
              strokeDasharray="6 4"
              label={{
                value: "Stress threshold",
                fill: "#f87171",
                position: "insideTopRight",
              }}
            />
          )}

          {lines.map((line) => (
            <Line
              key={line.key}
              type="linear"
              dataKey={line.key}
              name={line.name}
              stroke={line.color}
              strokeWidth={line.width || 2}
              strokeDasharray={line.dash}
              dot={false}
              connectNulls={false}
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}