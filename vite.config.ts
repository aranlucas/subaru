import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { cloudflare } from '@cloudflare/vite-plugin'

const model = createHash('sha256').update(readFileSync('public/model/forester.glb')).digest()

export default defineConfig(({ mode }) => ({
  // Couple the motion metadata and poster to the geometry that shipped.
  define: {
    'import.meta.env.VITE_FORESTER_ASSET': JSON.stringify(model.toString('hex').slice(0, 12)),
    'import.meta.env.VITE_FORESTER_INTEGRITY': JSON.stringify('sha256-' + model.toString('base64')),
  },
  // Avoid a dev-server reload when opening the lazy chat dialog for the first time.
  optimizeDeps: { include: ['@cloudflare/ai-chat/react', 'agents/react'] },
  plugins: [react(), ...(mode === 'browser' ? [] : cloudflare())],
  server: { watch: { ignored: ['**/model/build/**', '**/*.blend', '**/.cloudflare/**'] } },
  build: { chunkSizeWarningLimit: 1000 },
}))
