import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface CaseItem { id: number; title: string; cover?: string; tags?: string[]; published_at?: string }

// 实景案例：真实数据网格（分页）
export default function Cases() {
  const [items, setItems] = useState<CaseItem[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [size] = useState(9)
  const [loading, setLoading] = useState(false)

  const load = (p = page) => {
    setLoading(true)
    request
      .get('/public/cases', { params: { page: p, size } })
      .then((d: any) => {
        setItems(d?.items || [])
        setTotal(d?.total || 0)
        setPage(p)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load(1)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const totalPages = Math.max(1, Math.ceil(total / size))

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-semibold mb-6">实景案例</h1>

      {loading && items.length === 0 ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-60 bg-sand rounded-lg animate-pulse" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <p className="text-stone text-center py-16">暂无案例</p>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.map((c) => (
            <Link key={c.id} to={`/cases/${c.id}`} className="group">
              <Img src={c.cover} alt={c.title} className="w-full h-60 object-cover rounded-lg group-hover:opacity-90 bg-sand" />
              <div className="mt-2 font-medium text-ink group-hover:text-gold">{c.title}</div>
              <div className="text-sm text-stone">
                {c.tags?.length ? c.tags.slice(0, 2).join(' · ') : c.published_at ? new Date(c.published_at).toLocaleDateString('zh-CN') : ''}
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
