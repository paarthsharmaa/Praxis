import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// `uv run praxis --dev` sets PRAXIS_API so the dev server proxies to FastAPI.
const api = process.env.PRAXIS_API ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  build: {
    // The FastAPI package serves this directory, so the wheel ships the built app.
    outDir: "../src/praxis/static",
    emptyOutDir: true,
  },
  server: {
    proxy: {
      "/api": api,
      "/docs": api,
      "/openapi.json": api,
    },
  },
});
