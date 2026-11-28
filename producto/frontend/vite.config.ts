import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// En producción la interfaz viaja dentro del .jar; en desarrollo (npm run dev) la API se redirige al puerto 8080.
export default defineConfig({
  plugins: [react()],
  build: { outDir: '../target/classes/static', emptyOutDir: true, assetsInlineLimit: 0 },
  server: { port: 5173, proxy: { '/api': 'http://localhost:8080' } },
});
