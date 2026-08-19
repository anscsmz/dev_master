// 登录态存取：双令牌存 localStorage（与后端 JWT 双 token 方案一致）
const ACCESS = 'access_token'
const REFRESH = 'refresh_token'

export const setTokens = (access: string, refresh: string) => {
  localStorage.setItem(ACCESS, access)
  localStorage.setItem(REFRESH, refresh)
}

export const getToken = () => localStorage.getItem(ACCESS)

// 退出登录：清空本地态
export const clearAuth = () => {
  localStorage.removeItem(ACCESS)
  localStorage.removeItem(REFRESH)
}
