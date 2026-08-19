import axios from 'axios'

// 统一请求实例：baseURL 指向后端 /api（生产由 FastAPI 同域托管）
const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// 响应拦截器：解包后端统一信封 { code, data, message }
request.interceptors.response.use(
  (resp) => {
    const body = resp.data
    // 后端统一信封结构：code === 0 表示成功
    if (body && typeof body.code === 'number') {
      if (body.code === 0) {
        // 成功时直接把 data 部分交给调用方，减少层层 .data 取值
        return body.data
      }
      // 业务错误（如未认证 1001 / 无权限 1003）：抛出 message
      console.error('[业务错误]', body.message)
      return Promise.reject(new Error(body.message || '请求失败'))
    }
    // 非信封结构（如静态资源）原样返回
    return body
  },
  (error) => {
    // HTTP 层错误（网络/5xx 等）
    const msg =
      error.response?.data?.message || error.message || '网络错误，请稍后重试'
    console.error('[请求异常]', msg)
    return Promise.reject(error)
  },
)

export default request
