import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: { proxy: { '/v1': `http://127.0.0.1:${process.env.CHESS_E2E_API_PORT || '8000'}` } },
});
