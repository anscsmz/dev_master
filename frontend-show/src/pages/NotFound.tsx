import { Link } from 'react-router-dom'

// 404 页面
export default function NotFound() {
  return (
    <div className="max-w-6xl mx-auto px-4 py-24 text-center">
      <h1 className="text-5xl font-serif text-ink mb-4">404</h1>
      <p className="text-stone mb-6">页面走丢了</p>
      <Link to="/" className="text-gold hover:text-goldd">
        返回首页
      </Link>
    </div>
  )
}
