import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom' // 前端路由（SPA 模式）
import './index.css'
import App from './App.tsx'

// 应用入口：用 BrowserRouter 包裹，启用前端路由
// StrictMode 仅用于开发期检测副作用问题
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
