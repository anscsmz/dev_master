import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface NewsItem { id: number; title: string; cover_url?: string; summary?: string; published_at?: string; category_name?: string }

// 新闻中心：分类 Tab（真实数据）+ 卡片网格 + 分页
export default function News() {
  const [cats, setCats] = useState<{ id: number; name: string }[]>([])
  const [catId, setCatId] = useState<number | undefined>(undefined)
  const [items, setItems] = useState<NewsItem[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [size] = useState(9)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    request
      .get('/public/news-categories')
      .then((d: any) => {
        setCats(d || [])
        if (d && d.length) setCatId(d[0].id)
      })
      .catch(() => {})
  }, [])

  const load = (p: number, cid?: number) => {
    setLoading(true)
    request
      .get('/public/news', { params: { page: p, size, category_id: cid !== undefined ? cid : catId } })
      .then((d: any) => {
        setItems(d?.items || [])
        setTotal(d?.total || 0)
        setPage(p)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    if (cats.length === 0) return
    load(1, catId)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [catId])

  const totalPages = Math.max(1, Math.ceil(total / size))

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-semibold mb-6">新闻中心</h1>

      {/* 分类 Tab */}
      <div className="flex gap-6 border-b border-sand mb-6">
        {cats.map((c) => (
          <button
            key={c.id}
            onClick={() => setCatId(c.id)}
            className={`pb-2 -mb-px border-b-2 ${
              catId === c.id ? 'border-gold text-gold' : 'border-transparent text-stone'
            }`}
          >
            {c.name}
          </button>
        ))}
      </div>

      {loading && items.length === 0 ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-48 bg-sand rounded-lg animate-pulse" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <p className="text-stone text-center py-16">暂无新闻</p>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.map((n) => (
            <Link key={n.id} to={`/news/${n.id}`} className="group border border-sand rounded-lg overflow-hidden hover:border-gold transition-colors">
              <Img src={n.cover_url} alt={n.title} className="w-full h-40 object-cover bg-sand group-hover:opacity-90" />
              <div className="p-4">
                <div className="font-medium text-ink group-hover:text-gold line-clamp-2">{n.title}</div>
                {n.summary && <p className="text-sm text-stone mt-1 line-clamp-2">{n.summary}</p>}
                <p className="text-xs text-stone mt-2">
                  {n.published_at ? new Date(n.published_at).toLocaleDateString('zh-CN') : ''}
                </p>
              </div>
            </Link>
          ))}
        </div>
      )}

      {totalPages > 1 && (
        <div className="flex justify-center gap-2 mt-8">
          <button disabled={page <= 1} onClick={() => load(page - 1)} className="px-3 py-1 rounded border border-sand disabled:opacity-40">
            上一页
          </button>
          <span className="px-3 py-1 text-stone">
            {page} / {totalPages}
          </span>
          <button disabled={page >= totalPages} onClick={() => load(page + 1)} className="px-3 py-1 rounded border border-sand disabled:opacity-40">
            下一页
          </button>
        </div>
      )}
    </div>
  )
}
