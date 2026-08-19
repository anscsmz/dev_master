import { Tabs, Form, Input, Button, message } from 'antd'
import { useNavigate } from 'react-router-dom'
import request from '../lib/request'
import { setTokens } from '../auth'

// 登录页：Tabs 切换「登录 / 注册」
export default function Login() {
  const navigate = useNavigate()
  const [msgApi, contextHolder] = message.useMessage()

  // 登录：后端约定 application/x-www-form-urlencoded
  const onLogin = async (vals: { username: string; password: string }) => {
    try {
      const body = new URLSearchParams()
      body.set('username', vals.username)
      body.set('password', vals.password)
      const data: any = await request.post('/admin/login', body, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      })
      setTokens(data.access_token, data.refresh_token)
      msgApi.success('登录成功')
      navigate('/dashboard')
    } catch (e: any) {
      msgApi.error(e?.message || '登录失败')
    }
  }

  // 注册：JSON 提交，默认角色「内容编辑」
  const onRegister = async (vals: {
    username: string
    password: string
    name?: string
  }) => {
    try {
      const data: any = await request.post('/admin/register', vals)
      setTokens(data.access_token, data.refresh_token)
      msgApi.success('注册成功')
      navigate('/dashboard')
    } catch (e: any) {
      msgApi.error(e?.message || '注册失败')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-[#f7f5f1]">
      {contextHolder}
      <div className="w-96 bg-white p-8 rounded-lg shadow-sm">
        <h1 className="text-2xl font-serif text-ink text-center mb-6">TP 后台管理</h1>
        <Tabs
          centered
          items={[
            {
              key: 'login',
              label: '登录',
              children: (
                <Form layout="vertical" onFinish={onLogin}>
                  <Form.Item
                    name="username"
                    label="用户名"
                    rules={[{ required: true, message: '请输入用户名' }]}
                  >
                    <Input placeholder="admin" />
                  </Form.Item>
                  <Form.Item
                    name="password"
                    label="密码"
                    rules={[{ required: true, message: '请输入密码' }]}
                  >
                    <Input.Password placeholder="123456" />
                  </Form.Item>
                  <Button type="primary" htmlType="submit" block>
                    登录
                  </Button>
                </Form>
              ),
            },
            {
              key: 'register',
              label: '注册',
              children: (
                <Form layout="vertical" onFinish={onRegister}>
                  <Form.Item
                    name="username"
                    label="用户名"
                    rules={[{ required: true, message: '请输入用户名' }]}
                  >
                    <Input />
                  </Form.Item>
                  <Form.Item
                    name="name"
                    label="昵称"
                  >
                    <Input />
                  </Form.Item>
                  <Form.Item
                    name="password"
                    label="密码"
                    rules={[{ required: true, min: 6, message: '密码至少 6 位' }]}
                  >
                    <Input.Password />
                  </Form.Item>
                  <Button type="primary" htmlType="submit" block>
                    注册
                  </Button>
                </Form>
              ),
            },
          ]}
        />
      </div>
    </div>
  )
}
