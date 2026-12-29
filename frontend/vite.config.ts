import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// In SageMaker Studio the dev server is reached through Jupyter's proxy, e.g.
//   VITE_BASE=/jupyterlab/default/proxy/absolute/5173/ npm run dev
// Locally leave VITE_BASE unset.
const base = process.env.VITE_BASE ?? "/";
const backend = process.env.VITE_BACKEND_URL ?? "http://127.0.0.1:8000";

export default defineConfig({
  base,
  plugins: [react()],
  server: {
    port: 5173,
    strictPort: true,
    allowedHosts: true,
    proxy: {
      // Browser calls `${base}api/...`; forward to FastAPI as `/api/...`.
      [`${base}api`]: {
        target: backend,
        changeOrigin: true,
        rewrite: (path) => path.replace(base, "/"),
      },
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    css: false,
  },
});
