import { defineConfig } from 'vite';

const FRONTEND_PORT = Number(process.env.FORMCITE_UI_PORT ?? 5330);
const PREVIEW_PORT = 5331;
const BACKEND_PORT = Number(process.env.FORMCITE_ENGINE_PORT ?? 8330);
const engine = { target: `http://127.0.0.1:${BACKEND_PORT}`, changeOrigin: true, ws: true };

export default defineConfig({
  root: '.',
  publicDir: 'public',
  server: {
    port: FRONTEND_PORT,
    host: false,
    strictPort: true,
    proxy: { '/api': engine },
  },
  preview: {
    port: PREVIEW_PORT,
    host: false,
    strictPort: true,
    proxy: { '/api': engine },
  },
  build: {
    outDir: 'dist',
    sourcemap: true,
    target: 'es2022',
  },
});
