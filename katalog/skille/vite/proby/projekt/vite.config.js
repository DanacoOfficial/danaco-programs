import { defineConfig } from "vite";
export default defineConfig({
  base: "/podstrona/",
  server: {
    proxy: { "/api": "http://127.0.0.1:9999" },
  },
  build: { outDir: "dist-prod", sourcemap: true },
});
