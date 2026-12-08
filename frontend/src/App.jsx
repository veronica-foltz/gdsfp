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
import CountryComparison from "./pages/CountryComparison";
import ScenarioAnalysis from "./pages/ScenarioAnalysis";
import Backtesting from "./pages/Backtesting";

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
              path="/countries"
              element={<CountryComparison />}
            />

            <Route
              path="/scenarios"
              element={<ScenarioAnalysis />}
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
              path="/backtesting"
              element={<Backtesting />}
            />

            <Route
              path="*"
              element={
                <div className="panel">
                  <h1>Page Not Found</h1>
                  <p>Select an analytics module from the sidebar.</p>
                </div>
              }
            />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}