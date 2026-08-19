import { useState } from 'react'
import { Outlet, Link, NavLink } from 'react-router-dom'

// 前台导航菜单配置（与原型/UI-UX 栏目一致）
const menus = [
  { to: '/', label: '首页' },
  { to: '/products', label: '产品中心' },
  { to: '/cases', label: '案例' },
  { to: '/news', label: '新闻' },
  { to: '/jobs', label: '招聘' },
  { to: '/about', label: '关于我们' },
]

// 前台整体框架：吸顶导航 + 内容出口(Outlet) + 页脚
export default function Layout() {
  // 移动端汉堡菜单开关
  const [open, setOpen] = useState(false)

  return (
    <div className="min-h-full flex flex-col bg-ivory">
      {/* 顶部导航：sticky + 半透明米色 + 毛玻璃 */}
      <header className="sticky top-0 z-50 bg-ivory/90 backdrop-blur border-b border-sand">
        <nav className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          {/* 品牌 Logo */}
          <Link to="/" className="font-serif text-xl text-ink font-semibold">
            TP全屋家居
          </Link>

          {/* 桌面端菜单 */}
          <ul className="hidden md:flex gap-6 text-stone">
            {menus.map((m) => (
              <li key={m.to}>
                <NavLink
                  to={m.to}
                  end={m.to === '/'}
                  className={({ isActive }) =>
                    isActive ? 'text-gold font-medium' : 'hover:text-gold transition-colors'
                  }
                >
                  {m.label}
                </NavLink>
              </li>
            ))}
          </ul>

          {/* 右侧：预约按钮 + 移动端汉堡 */}
          <div className="flex items-center gap-3">
            <Link
              to="/appointment"
              className="hidden md:inline-block bg-ink text-ivory px-4 py-2 rounded hover:bg-goldd transition-colors"
            >
              在线预约
            </Link>
            <button
              className="md:hidden text-ink text-2xl"
              onClick={() => setOpen((v) => !v)}
              aria-label="菜单"
            >
              ☰
            </button>
          </div>
        </nav>

        {/* 移动端展开菜单（<details> 思路，用状态控制） */}
        {open && (
          <ul className="md:hidden border-t border-sand bg-ivory px-4 py-2 flex flex-col gap-2 text-stone">
            {menus.map((m) => (
              <li key={m.to}>
                <NavLink
                  to={m.to}
                  end={m.to === '/'}
                  onClick={() => setOpen(false)}
                  className={({ isActive }) =>
                    isActive ? 'text-gold font-medium' : 'hover:text-gold'
                  }
                >
                  {m.label}
                </NavLink>
              </li>
            ))}
          </ul>
        )}
      </header>

      {/* 内容区：子路由通过 Outlet 渲染 */}
      <main className="flex-1">
        <Outlet />
      </main>

      {/* 页脚：墨色底 + 米色字 */}
      <footer className="bg-ink text-ivory py-8 mt-12">
        <div className="max-w-6xl mx-auto px-4 flex flex-col md:flex-row justify-between gap-4 text-sm">
          <span>© 2026 TP全屋家居 · 全屋定制专家</span>
          <div className="flex gap-4">
            <Link to="/contact" className="hover:text-gold transition-colors">
              联系我们
            </Link>
            <Link to="/appointment" className="hover:text-gold transition-colors">
              在线预约
            </Link>
            {/* 后台入口：生产由 FastAPI SPA fallback 提供 /admin */}
            <a href="/admin" className="hover:text-gold transition-colors">
              后台入口
            </a>
          </div>
        </div>
      </footer>
    </div>
  )
}
