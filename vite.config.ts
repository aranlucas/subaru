import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { cloudflare } from '@cloudflare/vite-plugin'

export default defineConfig(({ mode }) => ({
  // Couple the motion metadata and poster to the geometry that shipped.
  define: {
    'import.meta.env.VITE_FORESTER_ASSET': JSON.stringify(
      createHash('sha256').update(readFileSync('public/model/forester.glb')).digest('hex').slice(0, 12),
    ),
  },
  plugins: [react(), ...(mode === 'browser' ? [] : cloudflare())],
  server: { watch: { ignored: ['**/model/build/**', '**/*.blend', '**/.cloudflare/**'] } },
  build: { chunkSizeWarningLimit: 1000 },
}))
