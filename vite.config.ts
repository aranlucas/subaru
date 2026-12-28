import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({
  plugins:[react()],
  server:{watch:{ignored:['**/model/build/**','**/*.blend']}},
  build:{chunkSizeWarningLimit:1000}
})
