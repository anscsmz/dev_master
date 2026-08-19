import { Navigate } from 'react-router-dom'
import { getToken } from './auth'

// 路由守卫：无 token 跳转到 /admin/login
export default function RequireAuth({ children }: { children: React.ReactNode }) {
  return getToken() ? <>{children}</> : <Navigate to="/login" replace />
}
