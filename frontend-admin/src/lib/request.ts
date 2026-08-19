import axios from 'axios'
import { clearAuth } from '../auth'

// 后台统一请求实例：baseURL 指向 /api（同源托管）
const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// 请求拦截：自动附加 Bearer token
request.interceptors.request.use((cfg) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    cfg.headers = cfg.headers || {}
    ;(cfg.headers as Record<string, string>).Authorization = `Bearer ${token}`
  }
  return cfg
})

// 响应拦截：解包信封 {code,data,message} + 401 清态跳登录
request.interceptors.response.use(
  (resp) => {
    const body = resp.data
    if (body && typeof body.code === 'number') {
      if (body.code === 0) return body.data
      // 未认证：清态并跳转登录
      if (body.code === 1001) {
        clearAuth()
        window.location.href = '/admin/login'
      }
      return Promise.reject(new Error(body.message || '请求失败'))
    }
    return body
  },
  (error) => {
    if (error.response?.status === 401) {
      clearAuth()
      window.location.href = '/admin/login'
    }
    return Promise.reject(error)
  },
)

export default request
