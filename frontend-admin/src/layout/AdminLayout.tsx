import { Layout, Menu, Avatar, Dropdown } from 'antd'
import { Outlet, useNavigate } from 'react-router-dom'
import { clearAuth } from '../auth'

const { Header, Sider, Content } = Layout

// 侧边菜单：仪表盘 + 内容管理 + 工单
const menuItems = [
  { key: '/dashboard', label: '仪表盘' },
  {
    key: '/cms',
    label: '内容管理',
    children: [
      { key: '/cms/banners', label: '轮播 Banner' },
      { key: '/cms/products', label: '产品' },
      { key: '/cms/cases', label: '案例' },
      { key: '/cms/news', label: '新闻' },
      { key: '/cms/jobs', label: '招聘' },
      { key: '/cms/site', label: '关于' },
    ],
  },
  {
    key: '/tickets',
    label: '工单管理',
    children: [
      { key: '/appointments', label: '预约工单' },
      { key: '/resumes', label: '简历' },
    ],
  },
  { key: '/system', label: '系统管理' },
]

// 后台整体框架：左侧栏 + 顶栏（用户下拉）+ 内容出口
export default function AdminLayout() {
  const navigate = useNavigate()

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider theme="light" breakpoint="lg" collapsible>
        {/* 品牌标识 */}
        <div className="h-16 flex items-center justify-center font-serif text-ink text-lg font-semibold">
          TP 后台
        </div>
        <Menu
          mode="inline"
          defaultSelectedKeys={['/dashboard']}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>

      <Layout>
        <Header
          className="bg-white flex items-center justify-end px-6"
          style={{ borderBottom: '1px solid #efe9e0' }}
        >
          {/* 用户下拉：退出登录 */}
          <Dropdown
            menu={{
              items: [
                {
                  key: 'logout',
                  label: '退出登录',
                  onClick: () => {
                    clearAuth()
                    window.location.href = '/admin/login'
                  },
                },
              ],
            }}
          >
            <span className="cursor-pointer">
              <Avatar style={{ backgroundColor: '#b8915a' }}>管</Avatar>
            </span>
          </Dropdown>
        </Header>

        <Content className="p-6">
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}
