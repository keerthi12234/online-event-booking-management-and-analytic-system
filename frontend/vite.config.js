import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Frontend runs on 5173 and talks to the Flask API on 5000 (see
// frontend/.env -> VITE_API_URL). This proxy is a convenience for
// local dev so relative /api calls also work without CORS setup.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:5000",
        changeOrigin: true,
      },
    },
  },
});
