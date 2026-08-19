import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface Product {
  id: number
  name: string
  product_no: string
  description?: string
  spec_params?: Record<string, string>
  cover_url?: string
  other_images?: string[]
  series_name?: string
  space_name?: string
  publish_status?: string
}

// 产品详情：封面 + 规格参数 + 描述 + 其它图片 + 预约同款
export default function ProductDetail() {
  const { id } = useParams()
  const [p, setP] = useState<Product | null>(null)
  const [notFound, setNotFound] = useState(false)

  useEffect(() => {
    request
      .get(`/public/products/${id}`)
      .then((d: any) => setP(d))
      .catch(() => setNotFound(true))
  }, [id])

  if (notFound) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-20 text-center">
        <p className="text-2xl mb-4">产品不存在或已下架</p>
        <Link to="/products" className="text-gold hover:underline">返回产品中心</Link>
      </div>
    )
  }
  if (!p) return <div className="max-w-6xl mx-auto px-4 py-20 text-center text-stone">加载中…</div>

  const specs = p.spec_params && typeof p.spec_params === 'object' ? Object.entries(p.spec_params) : []

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      {/* 面包屑 */}
      <nav className="text-sm text-stone mb-6">
        <Link to="/" className="hover:text-gold">首页</Link> /{' '}
        <Link to="/products" className="hover:text-gold">产品中心</Link> /{' '}
        <span className="text-ink">{p.name}</span>
      </nav>

      <div className="grid md:grid-cols-2 gap-8">
        {/* 封面 */}
        <Img src={p.cover_url} alt={p.name} className="w-full aspect-square object-cover rounded-lg bg-sand" />
        {/* 信息 */}
        <div>
          <h1 className="text-3xl font-semibold mb-2">{p.name}</h1>
          <p className="text-stone mb-1">编号：{p.product_no}</p>
          <p className="text-gold mb-4">{[p.series_name, p.space_name].filter(Boolean).join(' · ')}</p>
          {specs.length > 0 && (
            <div className="border border-sand rounded-lg overflow-hidden mb-4">
              {specs.map(([k, v]) => (
                <div key={k} className="flex text-sm border-b border-sand last:border-0">
                  <div className="w-28 bg-sand/50 px-3 py-2 text-stone">{k}</div>
                  <div className="px-3 py-2">{String(v)}</div>
                </div>
              ))}
            </div>
          )}
          <Link
            to="/appointment"
            className="inline-block bg-gold text-ink px-6 py-3 rounded hover:bg-goldd transition-colors"
          >
            预约同款
          </Link>
        </div>
      </div>

      {/* 描述 */}
      {p.description && (
        <section className="mt-10">
          <h2 className="text-xl font-semibold mb-4">产品描述</h2>
          <div className="text-stone leading-7 whitespace-pre-wrap">{p.description}</div>
        </section>
      )}

      {/* 其它图片 */}
      {p.other_images && p.other_images.length > 0 && (
        <section className="mt-10">
          <h2 className="text-xl font-semibold mb-4">更多展示</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {p.other_images.map((url, i) => (
              <Img key={i} src={url} alt={`${p.name}-${i + 1}`} className="w-full h-48 object-cover rounded-lg bg-sand" />
            ))}
          </div>
        </section>
      )}
    </div>
  )
}
