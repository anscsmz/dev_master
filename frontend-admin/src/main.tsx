import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN' // 中文语言包
import { adminTheme } from './theme'
import './index.css'
import App from './App.tsx'

// 应用入口：
// 1) ConfigProvider 注入金棕主题 + 中文语言
// 2) BrowserRouter basename="/admin" —— 与后端 SPA fallback（/admin/* → 本应用）对应
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ConfigProvider theme={adminTheme} locale={zhCN}>
      <BrowserRouter basename="/admin">
        <App />
      </BrowserRouter>
    </ConfigProvider>
  </StrictMode>,
)
