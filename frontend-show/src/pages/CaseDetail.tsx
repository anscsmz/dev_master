import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import request from '../lib/request'
import Img from '../components/Img'

interface CaseDetail {
  id: number
  title: string
  cover?: string
  gallery?: string[]
  tags?: string[]
  desc?: string
  published_at?: string
}

// 案例详情：封面/图册 + 标签 + 描述
export default function CaseDetail() {
  const { id } = useParams()
  const [c, setC] = useState<CaseDetail | null>(null)
  const [notFound, setNotFound] = useState(false)

  useEffect(() => {
    request
      .get(`/public/cases/${id}`)
      .then((d: any) => setC(d))
      .catch(() => setNotFound(true))
  }, [id])

  if (notFound) {
    return (
      <div className="max-w-6xl mx-auto px-4 py-20 text-center">
        <p className="text-2xl mb-4">案例不存在</p>
        <Link to="/cases" className="text-gold hover:underline">返回案例列表</Link>
      </div>
    )
  }
  if (!c) return <div className="max-w-6xl mx-auto px-4 py-20 text-center text-stone">加载中…</div>

  const imgs = c.gallery && c.gallery.length ? c.gallery : c.cover ? [c.cover] : []

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <nav className="text-sm text-stone mb-6">
        <Link to="/" className="hover:text-gold">首页</Link> /{' '}
        <Link to="/cases" className="hover:text-gold">实景案例</Link> /{' '}
        <span className="text-ink">{c.title}</span>
      </nav>

      <h1 className="text-3xl font-semibold mb-3">{c.title}</h1>
      <div className="flex flex-wrap gap-2 mb-6">
        {c.tags?.map((t) => (
          <span key={t} className="px-3 py-1 rounded-full border border-gold text-gold text-sm">
            {t}
          </span>
        ))}
      </div>

      {/* 图册 */}
      <div className="grid gap-4">
        {imgs.map((url, i) => (
          <Img key={i} src={url} alt={`${c.title}-${i + 1}`} className="w-full max-h-[70vh] object-cover rounded-lg bg-sand" />
        ))}
      </div>

      {c.desc && (
        <div className="mt-8 text-stone leading-7 whitespace-pre-wrap">{c.desc}</div>
      )}
    </div>
  )
}
