import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    // 本环境沙箱会拦截 vite 清空 dist 的 rmSync（safe-delete → trash 失败）。
    // 关闭自动清空；M5 部署前用 PowerShell 手动清 dist 再构建即可。
    emptyOutDir: false,
  },
})
