import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface NewsDetail {
  id: number
  title: string
  cover_url?: string
  summary?: string
  body?: string
  source?: string
  published_at?: string
  category_name?: string
}

// 新闻详情：正文（富文本 HTML 渲染）+ 来源/时间
export default function NewsDetail() {
  const { id } = useParams()
  const [n, setN] = useState<NewsDetail | null>(null)
  const [notFound, setNotFound] = useState(false)

  useEffect(() => {
    request
      .get(`/public/news/${id}`)
      .then((d: any) => setN(d))
      .catch(() => setNotFound(true))
  }, [id])

  if (notFound) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-20 text-center">
        <p className="text-2xl mb-4">新闻不存在或已下线</p>
        <Link to="/news" className="text-gold hover:underline">返回新闻中心</Link>
      </div>
    )
  }
  if (!n) return <div className="max-w-6xl mx-auto px-4 py-20 text-center text-stone">加载中…</div>

  return (
    <div className="max-w-4xl mx-auto px-4 py-10">
      <nav className="text-sm text-stone mb-6">
        <Link to="/" className="hover:text-gold">首页</Link> /{' '}
        <Link to="/news" className="hover:text-gold">新闻中心</Link> /{' '}
        <span className="text-ink">{n.title}</span>
      </nav>

      <h1 className="text-3xl font-semibold mb-3">{n.title}</h1>
      <p className="text-sm text-stone mb-6">
        {n.category_name ? `${n.category_name} · ` : ''}
        {n.published_at ? new Date(n.published_at).toLocaleString('zh-CN') : ''}
        {n.source ? ` · 来源：${n.source}` : ''}
      </p>

      {n.cover_url && <Img src={n.cover_url} alt={n.title} className="w-full max-h-80 object-cover rounded-lg mb-6 bg-sand" />}

      {n.summary && <p className="text-stone italic mb-4">{n.summary}</p>}

      {/* 正文为富文本 HTML */}
      <div className="prose prose-neutral max-w-none leading-7" dangerouslySetInnerHTML={{ __html: n.body || '暂无内容' }} />
    </div>
  )
}
