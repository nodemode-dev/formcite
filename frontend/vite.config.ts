import { cpSync, createReadStream, existsSync, statSync } from 'node:fs';
import { dirname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { defineConfig, type Plugin } from 'vite';

const PDFJS_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), 'node_modules/pdfjs-dist');
const PDFJS_DIRS = ['cmaps', 'standard_fonts', 'wasm', 'iccs'];
const PDFJS_SKIP = /quickjs/i;
const PDFJS_TYPES: Record<string, string> = { '.wasm': 'application/wasm', '.js': 'text/javascript', '.ttf': 'font/ttf' };

function pdfjsAssets(): Plugin {
  let outDir = 'dist';
  return {
    name: 'formcite-pdfjs-assets',
    configResolved(config) { outDir = resolve(config.root, config.build.outDir); },
    configureServer(server) {
      server.middlewares.use('/pdfjs/', (req, res, next) => {
        const rel = normalize(decodeURIComponent((req.url ?? '').split('?')[0])).replace(/^[/\\]+/, '');
        const top = rel.split(/[/\\]/)[0];
        const file = join(PDFJS_ROOT, rel);
        if (!PDFJS_DIRS.includes(top) || PDFJS_SKIP.test(rel) || !file.startsWith(PDFJS_ROOT) || !existsSync(file) || !statSync(file).isFile()) { next(); return; }
        const ext = rel.slice(rel.lastIndexOf('.'));
        res.setHeader('content-type', PDFJS_TYPES[ext] ?? 'application/octet-stream');
        createReadStream(file).pipe(res);
      });
    },
    writeBundle() {
      for (const dir of PDFJS_DIRS) cpSync(join(PDFJS_ROOT, dir), join(outDir, 'pdfjs', dir), { recursive: true, filter: (src) => !PDFJS_SKIP.test(src) });
    },
  };
}

const FRONTEND_PORT = Number(process.env.FORMCITE_UI_PORT ?? 5330);
const PREVIEW_PORT = 5331;
const BACKEND_PORT = Number(process.env.FORMCITE_ENGINE_PORT ?? 8330);
const engine = { target: `http://127.0.0.1:${BACKEND_PORT}`, changeOrigin: true, ws: true };

export default defineConfig({
  root: '.',
  publicDir: 'public',
  plugins: [pdfjsAssets()],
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
