import { defineConfig } from "vite";
import react from "@vitejs/plugin-react-swc";
import path from "path";

const BACKEND_URL = "http://localhost:8000";
const API_PATHS = ["/auth", "/activity", "/alerts", "/insight", "/dashboard", "/ingest", "/simulate", "/health", "/gemini"];

// /alerts and /activity are both pages and API routes, so page loads stay with Vite.
const apiProxy = {
  target: BACKEND_URL,
  bypass: (req: { headers: { accept?: string } }) =>
    req.headers.accept?.includes("text/html") ? "/index.html" : undefined,
};

// https://vitejs.dev/config/
export default defineConfig(() => ({
  server: {
    host: "::",
    port: 8080,
    proxy: Object.fromEntries(API_PATHS.map((path) => [path, apiProxy])),
    hmr: {
      overlay: false,
    },
  },
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
    dedupe: ["react", "react-dom", "react/jsx-runtime", "react/jsx-dev-runtime"],
  },
}));
