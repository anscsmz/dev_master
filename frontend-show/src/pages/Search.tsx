import { useState } from 'react'
import { Link } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface Result {
  products: any[]
  cases: any[]
  news: any[]
}

// 搜索结果：关键词 -> GET /api/public/search?q= 混合结果（产品/案例/新闻）
export default function Search() {
  const [q, setQ] = useState('')
  const [result, setResult] = useState<Result | null>(null)
  const [searched, setSearched] = useState(false)
  const [searching, setSearching] = useState(false)

  const doSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!q.trim()) return
    setSearching(true)
    setResult(null)
    setSearched(false)
    try {
      const data: any = await request.get('/public/search', { params: { q: q.trim() } })
      setResult(data || { products: [], cases: [], news: [] })
      setSearched(true)
    } catch {
      setResult({ products: [], cases: [], news: [] })
      setSearched(true)
    } finally {
      setSearching(false)
    }
  }

  const total = result
    ? (result.products?.length || 0) + (result.cases?.length || 0) + (result.news?.length || 0)
    : 0

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-semibold mb-6">搜索</h1>
      <form onSubmit={doSearch} className="flex gap-2 mb-6 max-w-2xl">
        <input
          className="flex-1 border border-sand rounded px-3 py-2 bg-white"
          placeholder="搜索产品 / 案例 / 新闻"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <button
          type="submit"
          disabled={searching}
          className="bg-ink text-ivory px-6 py-2 rounded hover:bg-goldd disabled:opacity-60"
        >
          {searching ? '搜索中…' : '搜索'}
        </button>
      </form>

      {searched && (
        <p className="text-stone mb-6">关键词「{q.trim()}」共找到 {total} 条结果</p>
      )}

      {result && (
        <div className="space-y-10">
          {/* 产品结果 */}
          {result.products?.length > 0 && (
            <section>
              <h2 className="text-xl font-semibold mb-4">产品</h2>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {result.products.map((p) => (
                  <Link key={p.id} to={`/products/${p.id}`} className="group">
                    <Img src={p.cover_url} alt={p.name} className="w-full h-40 object-cover rounded-lg bg-sand group-hover:opacity-90" />
                    <div className="mt-2 font-medium text-ink group-hover:text-gold">{p.name}</div>
                    <div className="text-sm text-stone">{p.series_name || p.product_no}</div>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {/* 案例结果 */}
          {result.cases?.length > 0 && (
            <section>
              <h2 className="text-xl font-semibold mb-4">案例</h2>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
                {result.cases.map((c) => (
                  <Link key={c.id} to={`/cases/${c.id}`} className="group">
                    <Img src={c.cover} alt={c.title} className="w-full h-40 object-cover rounded-lg bg-sand group-hover:opacity-90" />
                    <div className="mt-2 font-medium text-ink group-hover:text-gold">{c.title}</div>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {/* 新闻结果 */}
          {result.news?.length > 0 && (
            <section>
              <h2 className="text-xl font-semibold mb-4">新闻</h2>
              <div className="flex flex-col gap-2">
                {result.news.map((n) => (
                  <Link key={n.id} to={`/news/${n.id}`} className="flex justify-between border-b border-sand pb-2 hover:text-gold">
                    <span className="font-medium">{n.title}</span>
                    <span className="text-xs text-stone shrink-0 ml-4">
                      {n.published_at ? new Date(n.published_at).toLocaleDateString('zh-CN') : ''}
                    </span>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {searched && total === 0 && <p className="text-stone text-center py-10">未找到相关内容</p>}
        </div>
      )}
    </div>
  )
}
