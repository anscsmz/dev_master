import { useCallback, useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface Product { id: number; name: string; product_no: string; cover_url?: string; series_name?: string; space_name?: string }

// 产品中心：系列×空间双行多选筛选 + 网格 + 分页 + 详情链接
export default function Products() {
  const [params] = useSearchParams()
  const [seriesList, setSeriesList] = useState<{ id: number; name: string }[]>([])
  const [spaceList, setSpaceList] = useState<{ id: number; name: string }[]>([])
  // 从 URL ?series= 初始化的系列筛选（首页系列卡片跳转）
  const initSeries = Number(params.get('series')) || 0
  const [selSeries, setSelSeries] = useState<number[]>(initSeries ? [initSeries] : [])
  const [selSpaces, setSelSpaces] = useState<number[]>([])
  const [items, setItems] = useState<Product[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [size] = useState(9)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    request.get('/public/product-series').then((d: any) => setSeriesList(d || [])).catch(() => {})
    request.get('/public/spaces').then((d: any) => setSpaceList(d || [])).catch(() => {})
  }, [])

  const load = useCallback(
    (p = page) => {
      setLoading(true)
      const paramsObj: Record<string, any> = { page: p, size }
      if (selSeries.length) paramsObj.series_id = selSeries
      if (selSpaces.length) paramsObj.space_id = selSpaces
      request
        .get('/public/products', { params: paramsObj })
        .then((d: any) => {
          setItems(d?.items || [])
          setTotal(d?.total || 0)
          setPage(p)
        })
        .catch(() => {})
        .finally(() => setLoading(false))
    },
    [selSeries, selSpaces, size, page],
  )

  useEffect(() => {
    load(1)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selSeries, selSpaces])

  const toggle = (list: number[], set: (v: number[]) => void, v: number) =>
    set(list.includes(v) ? list.filter((x) => x !== v) : [...list, v])

  const totalPages = Math.max(1, Math.ceil(total / size))

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-semibold mb-6">产品中心</h1>

      {/* 系列筛选行 */}
      <div className="flex flex-wrap gap-2 mb-3">
        {seriesList.map((s) => (
          <button
            key={s.id}
            onClick={() => toggle(selSeries, setSelSeries, s.id)}
            className={`px-3 py-1 rounded-full border text-sm ${
              selSeries.includes(s.id)
                ? 'bg-gold text-ink border-gold'
                : 'border-sand text-stone hover:border-gold'
            }`}
          >
            {s.name}
          </button>
        ))}
      </div>

      {/* 空间筛选行 */}
      <div className="flex flex-wrap gap-2 mb-6">
        {spaceList.map((s) => (
          <button
            key={s.id}
            onClick={() => toggle(selSpaces, setSelSpaces, s.id)}
            className={`px-3 py-1 rounded-full border text-sm ${
              selSpaces.includes(s.id)
                ? 'bg-gold text-ink border-gold'
                : 'border-sand text-stone hover:border-gold'
            }`}
          >
            {s.name}
          </button>
        ))}
      </div>

      {/* 产品网格 */}
      {loading && items.length === 0 ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-56 bg-sand rounded-lg animate-pulse" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <p className="text-stone text-center py-16">暂无符合条件的商品</p>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.map((p) => (
            <Link key={p.id} to={`/products/${p.id}`} className="group">
              <Img src={p.cover_url} alt={p.name} className="w-full h-48 object-cover rounded-lg group-hover:opacity-90" />
              <div className="mt-2 font-medium text-ink group-hover:text-gold">{p.name}</div>
              <div className="text-sm text-stone">
                {[p.series_name, p.space_name].filter(Boolean).join(' · ') || p.product_no}
              </div>
            </Link>
          ))}
        </div>
      )}

      {/* 分页 */}
      {totalPages > 1 && (
        <div className="flex justify-center gap-2 mt-8">
          <button
            disabled={page <= 1}
            onClick={() => load(page - 1)}
            className="px-3 py-1 rounded border border-sand disabled:opacity-40"
          >
            上一页
          </button>
          <span className="px-3 py-1 text-stone">
            {page} / {totalPages}
          </span>
          <button
            disabled={page >= totalPages}
            onClick={() => load(page + 1)}
            className="px-3 py-1 rounded border border-sand disabled:opacity-40"
          >
            下一页
          </button>
        </div>
      )}
    </div>
  )
}
