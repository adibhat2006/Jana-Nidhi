import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/health': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/personas': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/match': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
      '/schemes': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: './tests/setup.js',
    include: ['tests/**/*.test.{js,jsx,mjs}'],
  },
});
