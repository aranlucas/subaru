import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { cloudflare } from '@cloudflare/vite-plugin'

export default defineConfig(({ mode }) => ({
  plugins: [react(), ...(mode === 'browser' ? [] : cloudflare())],
  server: { watch: { ignored: ['**/model/build/**', '**/*.blend', '**/.cloudflare/**'] } },
  build: { chunkSizeWarningLimit: 1000 },
}))
