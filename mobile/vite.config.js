import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

process.env.UNI_PLATFORM = 'mp-weixin'

export default defineConfig({
  plugins: [uni()],
  server: { port: 3002, proxy: { '/api': { target: 'http://localhost:8765', changeOrigin: true } } }
})
