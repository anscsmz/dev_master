import { Routes, Route } from 'react-router-dom'
import Layout from './layout/Layout'
import Home from './pages/Home'
import Products from './pages/Products'
import ProductDetail from './pages/ProductDetail'
import Cases from './pages/Cases'
import CaseDetail from './pages/CaseDetail'
import News from './pages/News'
import NewsDetail from './pages/NewsDetail'
import Jobs from './pages/Jobs'
import About from './pages/About'
import Appointment from './pages/Appointment'
import Contact from './pages/Contact'
import Search from './pages/Search'
import NotFound from './pages/NotFound'

// 路由表：所有前台栏目统一嵌套在 Layout 内（顶部导航 + 页脚）
export default function App() {
  return (
    <Routes>
      {/* Layout 作为父路由，子路由通过 <Outlet/> 渲染到内容区 */}
      <Route path="/" element={<Layout />}>
        <Route index element={<Home />} /> {/* 首页 */}
        <Route path="products" element={<Products />} /> {/* 产品中心 */}
        <Route path="products/:id" element={<ProductDetail />} /> {/* 产品详情 */}
        <Route path="cases" element={<Cases />} /> {/* 案例 */}
        <Route path="cases/:id" element={<CaseDetail />} /> {/* 案例详情 */}
        <Route path="news" element={<News />} /> {/* 新闻中心 */}
        <Route path="news/:id" element={<NewsDetail />} /> {/* 新闻详情 */}
        <Route path="jobs" element={<Jobs />} /> {/* 招聘入口 */}
        <Route path="about" element={<About />} /> {/* 关于我们 */}
        <Route path="appointment" element={<Appointment />} /> {/* 在线预约 */}
        <Route path="contact" element={<Contact />} /> {/* 联系我们 */}
        <Route path="search" element={<Search />} /> {/* 搜索结果 */}
        <Route path="*" element={<NotFound />} /> {/* 404 */}
      </Route>
    </Routes>
  )
}
