const configuredApiUrl = import.meta.env.VITE_API_URL?.trim();

const API = (
  configuredApiUrl || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export default API;
