import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface Banner { id: number; image: string; title?: string; url?: string }
interface Product { id: number; name: string; cover_url?: string; series_name?: string; product_no: string }
interface CaseItem { id: number; title: string; cover?: string; tags?: string[] }
interface NewsItem { id: number; title: string; cover_url?: string; summary?: string; published_at?: string }

// 首页：Hero Banner（真实轮播）+ 品牌四卡 + 系列预览 + 案例预览 + 新闻预览 + CTA
export default function Home() {
  const [banners, setBanners] = useState<Banner[]>([])
  const [idx, setIdx] = useState(0)
  const [series, setSeries] = useState<{ id: number; name: string }[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [cases, setCases] = useState<CaseItem[]>([])
  const [news, setNews] = useState<NewsItem[]>([])

  useEffect(() => {
    request.get('/public/banners').then((d: any) => setBanners(d || [])).catch(() => {})
    request.get('/public/product-series').then((d: any) => setSeries((d || []).slice(0, 3))).catch(() => {})
    request.get('/public/products', { params: { size: 3 } }).then((d: any) => setProducts(d?.items || [])).catch(() => {})
    request.get('/public/cases', { params: { size: 3 } }).then((d: any) => setCases(d?.items || [])).catch(() => {})
    request.get('/public/news', { params: { size: 3 } }).then((d: any) => setNews(d?.items || [])).catch(() => {})
  }, [])

  // 简单轮播：多于 1 张时每 4 秒切换
  useEffect(() => {
    if (banners.length <= 1) return
    const t = setInterval(() => setIdx((i) => (i + 1) % banners.length), 4000)
    return () => clearInterval(t)
  }, [banners])

  const hero = banners[idx]

  return (
    <div>
      {/* Hero 区：Banner 大图（有图用图，无图回退墨色品牌区） */}
      <section className="relative h-[60vh] min-h-[420px] bg-ink flex items-center justify-center text-center text-ivory overflow-hidden">
        {hero?.image ? (
          <Img src={hero.image} alt={hero.title || 'banner'} className="absolute inset-0 w-full h-full object-cover" />
        ) : (
          <div className="absolute inset-0 bg-gradient-to-b from-ink/70 to-ink/90" />
        )}
        <div className="absolute inset-0 bg-gradient-to-b from-ink/60 to-ink/85" />
        <div className="relative z-10 px-4">
          <p className="text-gold tracking-[0.3em] text-sm mb-3">TP FULL-HOUSE</p>
          <h1 className="text-4xl md:text-5xl font-semibold mb-4">{hero?.title || '为家，定制每一寸温度'}</h1>
          <p className="text-ivory/80 max-w-xl mx-auto mb-6">
            现代简约 · 轻奢 · 新中式 · 北欧 —— 全屋定制，交付理想生活
          </p>
          <Link
            to="/products"
            className="inline-block bg-gold text-ink px-6 py-3 rounded hover:bg-goldd transition-colors"
          >
            探索产品
          </Link>
        </div>
        {/* 轮播指示点 */}
        {banners.length > 1 && (
          <div className="absolute bottom-5 left-0 right-0 z-10 flex justify-center gap-2">
            {banners.map((_, i) => (
              <button
                key={i}
                onClick={() => setIdx(i)}
                className={`h-1.5 rounded-full transition-all ${i === idx ? 'w-6 bg-gold' : 'w-1.5 bg-ivory/60'}`}
                aria-label={`banner-${i + 1}`}
              />
            ))}
          </div>
        )}
      </section>

      {/* 品牌四卡 */}
      <section className="max-w-6xl mx-auto px-4 py-14 grid grid-cols-2 md:grid-cols-4 gap-4">
        {['免费量房', '整体设计', '环保板材', '十年质保'].map((t) => (
          <div key={t} className="bg-sand rounded-lg p-6 text-center">
            <div className="text-gold text-2xl mb-2">◆</div>
            <div className="text-ink font-medium">{t}</div>
          </div>
        ))}
      </section>

      {/* 系列预览 */}
      <section className="max-w-6xl mx-auto px-4 py-10">
        <div className="flex items-end justify-between mb-6">
          <h2 className="text-2xl font-semibold">产品系列</h2>
          <Link to="/products" className="text-gold text-sm hover:underline">
            全部产品 →
          </Link>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {series.length === 0
            ? ['现代简约', '轻奢', '新中式'].map((s) => (
                <div key={s} className="h-40 bg-sand rounded-lg flex items-center justify-center text-ink font-medium">
                  {s}
                </div>
              ))
            : series.map((s) => (
                <Link
                  key={s.id}
                  to={`/products?series=${s.id}`}
                  className="h-40 bg-ink text-ivory rounded-lg flex items-end p-4 hover:bg-goldd transition-colors font-medium"
                >
                  {s.name}
                </Link>
              ))}
        </div>
      </section>

      {/* 产品预览 */}
      {products.length > 0 && (
        <section className="max-w-6xl mx-auto px-4 py-10">
          <h2 className="text-2xl font-semibold mb-6">精选产品</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {products.map((p) => (
              <Link key={p.id} to={`/products/${p.id}`} className="group">
                <Img src={p.cover_url} alt={p.name} className="w-full h-48 object-cover rounded-lg group-hover:opacity-90" />
                <div className="mt-2 font-medium text-ink">{p.name}</div>
                <div className="text-sm text-stone">{p.series_name || p.product_no}</div>
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* 案例预览 */}
      {cases.length > 0 && (
        <section className="bg-sand/60 py-12">
          <div className="max-w-6xl mx-auto px-4">
            <div className="flex items-end justify-between mb-6">
              <h2 className="text-2xl font-semibold">实景案例</h2>
              <Link to="/cases" className="text-gold text-sm hover:underline">
                全部案例 →
              </Link>
            </div>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {cases.map((c) => (
                <Link key={c.id} to={`/cases/${c.id}`} className="group">
                  <Img src={c.cover} alt={c.title} className="w-full h-44 object-cover rounded-lg group-hover:opacity-90" />
                  <div className="mt-2 font-medium text-ink">{c.title}</div>
                  {c.tags?.length ? <div className="text-sm text-gold">{c.tags.slice(0, 2).join(' · ')}</div> : null}
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* 新闻预览 */}
      {news.length > 0 && (
        <section className="max-w-6xl mx-auto px-4 py-12">
          <div className="flex items-end justify-between mb-6">
            <h2 className="text-2xl font-semibold">新闻动态</h2>
            <Link to="/news" className="text-gold text-sm hover:underline">
              全部新闻 →
            </Link>
          </div>
          <div className="flex flex-col gap-3">
            {news.map((n) => (
              <Link key={n.id} to={`/news/${n.id}`} className="flex items-center justify-between border-b border-sand pb-3 hover:text-gold">
                <span className="font-medium">{n.title}</span>
                <span className="text-xs text-stone shrink-0 ml-4">
                  {n.published_at ? new Date(n.published_at).toLocaleDateString('zh-CN') : ''}
                </span>
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* CTA 深带 */}
      <section className="bg-ink text-ivory py-14 text-center">
        <h2 className="text-2xl font-semibold mb-3">预约您的专属家居方案</h2>
        <p className="text-ivory/70 mb-6">免费量房 · 整体设计 · 全屋定制</p>
        <Link
          to="/appointment"
          className="inline-block bg-gold text-ink px-8 py-3 rounded hover:bg-goldd transition-colors"
        >
          立即预约
        </Link>
      </section>
    </div>
  )
}
