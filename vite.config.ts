import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

const previewHost = process.env.VITE_ALLOWED_HOST;
const allowedPreviewHosts = ['.e2b.app', 'localhost', '127.0.0.1', ...(previewHost ? [previewHost] : [])];

export default defineConfig({
  root: 'frontend',
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: allowedPreviewHosts,
    proxy: {
      '/api': {
        target: process.env.API_PROXY_TARGET || 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  preview: {
    host: '0.0.0.0',
    port: 4173,
    allowedHosts: allowedPreviewHosts,
  },
  build: {
    outDir: '../dist',
    emptyOutDir: true,
  },
});
