import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Derlenen sayfa ArKhe/arayuz klasörüne yazılır; Python sunucusu oradan sunar.
export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: { outDir: "../ArKhe/arayuz", emptyOutDir: true },
  server: { proxy: { "/api": "http://127.0.0.1:8000", "/ornekler": "http://127.0.0.1:8000" } },
});
