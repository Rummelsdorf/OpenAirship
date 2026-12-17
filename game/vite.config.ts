import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  // Relative asset paths so the production build works from any sub-path.
  base: './',
  plugins: [react()],
  server: { port: 5173, host: '127.0.0.1' },
});
