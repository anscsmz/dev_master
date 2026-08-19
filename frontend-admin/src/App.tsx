import { Routes, Route } from 'react-router-dom'
import RequireAuth from './RequireAuth'
import AdminLayout from './layout/AdminLayout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import NotFound from './pages/NotFound'
import BannerPage from './pages/cms/BannerPage'
import ProductPage from './pages/cms/ProductPage'
import CasePage from './pages/cms/CasePage'
import NewsPage from './pages/cms/NewsPage'
import JobPage from './pages/cms/JobPage'
import SitePage from './pages/cms/SitePage'
import AppointmentsPage from './pages/AppointmentsPage'
import ResumesPage from './pages/ResumesPage'
import SystemPage from './pages/SystemPage'

// 后台路由表：
// - /login 公开
// - 其余受 RequireAuth 保护，统一嵌套 AdminLayout（侧边栏 + 顶栏）
export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <RequireAuth>
            <AdminLayout />
          </RequireAuth>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="dashboard" element={<Dashboard />} />
        {/* M2 内容 CMS */}
        <Route path="cms/banners" element={<BannerPage />} />
        <Route path="cms/products" element={<ProductPage />} />
        <Route path="cms/cases" element={<CasePage />} />
        <Route path="cms/news" element={<NewsPage />} />
        <Route path="cms/jobs" element={<JobPage />} />
        <Route path="cms/site" element={<SitePage />} />
        {/* M4 预约/简历工单 */}
        <Route path="appointments" element={<AppointmentsPage />} />
        <Route path="resumes" element={<ResumesPage />} />
        {/* M5 系统管理 */}
        <Route path="system" element={<SystemPage />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  )
}
