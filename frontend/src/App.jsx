import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Forecast from "./pages/Forecast";

function ComingSoon({ title }) {
  return (
    <div className="panel">
      <h1>{title}</h1>
      <p>This analytics module is under development.</p>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <Sidebar />

        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/forecast" element={<Forecast />} />

            {[
              ["countries", "Country Comparison"],
              ["scenarios", "Scenario Analysis"],
              ["monte-carlo", "Monte Carlo Simulation"],
              ["sensitivity", "Sensitivity Analysis"],
              ["backtesting", "Historical Backtesting"],
            ].map(([path, title]) => (
              <Route
                key={path}
                path={`/${path}`}
                element={<ComingSoon title={title} />}
              />
            ))}

            <Route
              path="*"
              element={<ComingSoon title="Page Not Found" />}
            />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}