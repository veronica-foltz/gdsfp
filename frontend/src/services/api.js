import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL
    || (import.meta.env.PROD ? "/api" : "http://127.0.0.1:8000"),
  timeout: 120000,
  headers: {
    "Content-Type": "application/json",
  },
});

export const getHealth = async () =>
  (await api.get("/system/live")).data;

export const getCountryProfile = async (code) =>
  (await api.get(`/countries/${code}/profile`)).data;

export const createForecast = async (payload) =>
  (await api.post("/forecast/", payload)).data;

export const analyzeFiscal = async (payload) =>
  (await api.post("/fiscal/analyze", payload)).data;

export const compareCountries = async (payload) =>
  (await api.post("/comparison/countries", payload)).data;

export const compareScenarios = async (payload) =>
  (await api.post("/scenarios/compare", payload)).data;

export const comparePolicy = async (payload) =>
  (await api.post("/scenarios/policy", payload)).data;

export const runMonteCarlo = async (payload) =>
  (await api.post("/quantitative/monte-carlo", payload)).data;

export const runSensitivity = async (payload) =>
  (await api.post("/quantitative/sensitivity", payload)).data;

export const backtestCountry = async (code, payload) =>
  (await api.post(`/backtesting/${code}`, payload)).data;

export default api;
