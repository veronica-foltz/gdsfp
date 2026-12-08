import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import Sidebar from "./components/Sidebar";

import Dashboard from "./pages/Dashboard";
import Forecast from "./pages/Forecast";
import MonteCarlo from "./pages/MonteCarlo";
import Sensitivity from "./pages/Sensitivity";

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
            <Route
              path="/"
              element={<Dashboard />}
            />

            <Route
              path="/forecast"
              element={<Forecast />}
            />

            <Route
              path="/monte-carlo"
              element={<MonteCarlo />}
            />

            <Route
              path="/sensitivity"
              element={<Sensitivity />}
            />

            <Route
              path="/countries"
              element={
                <ComingSoon title="Country Comparison" />
              }
            />

            <Route
              path="/scenarios"
              element={
                <ComingSoon title="Scenario Analysis" />
              }
            />

            <Route
              path="/backtesting"
              element={
                <ComingSoon title="Historical Backtesting" />
              }
            />

            <Route
              path="*"
              element={
                <ComingSoon title="Page Not Found" />
              }
            />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}