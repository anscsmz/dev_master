import { useEffect, useState } from 'react'
import request from '../lib/request'
import Img from '../components/Img'

interface HistoryItem { year: string; event: string }

// 关于我们：关于TP/品牌介绍/发展历程 Tab（真实 site-contents 数据）+ 时间轴
export default function About() {
  const [tab, setTab] = useState('about')
  const [about, setAbout] = useState<{ summary?: string; image?: string }>({})
  const [brand, setBrand] = useState<{ slogan?: string; story?: string }>({})
  const [history, setHistory] = useState<HistoryItem[]>([])

  useEffect(() => {
    request.get('/public/about').then((d: any) => setAbout(d || {})).catch(() => {})
    request.get('/public/brand').then((d: any) => setBrand(d || {})).catch(() => {})
    request.get('/public/history').then((d: any) => setHistory(Array.isArray(d) ? d : [])).catch(() => {})
  }, [])

  const tabs = [
    { key: 'about', label: '关于TP' },
    { key: 'brand', label: '品牌介绍' },
    { key: 'history', label: '发展历程' },
  ]

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-semibold mb-6">关于我们</h1>
      <div className="flex gap-6 border-b border-sand mb-8">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`pb-2 -mb-px border-b-2 ${
              tab === t.key ? 'border-gold text-gold' : 'border-transparent text-stone'
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'about' && (
        <div className="grid md:grid-cols-2 gap-8 items-start">
          {about.image && <Img src={about.image} alt="关于TP" className="w-full rounded-lg bg-sand" />}
          <div className="text-stone leading-8 whitespace-pre-wrap">{about.summary || '内容编辑中…'}</div>
        </div>
      )}

      {tab === 'brand' && (
        <div className="max-w-2xl">
          <div className="text-2xl font-serif text-gold mb-4">{brand.slogan || 'TP FULL-HOUSE'}</div>
          <div className="text-stone leading-8 whitespace-pre-wrap">{brand.story || '品牌故事编辑中…'}</div>
        </div>
      )}

      {tab === 'history' && (
        <div className="flex flex-col md:flex-row gap-6">
          {history.length === 0 ? (
            <p className="text-stone py-10">发展历程编辑中…</p>
          ) : (
            history.map((m, i) => (
              <div key={i} className="flex-1 border-l-2 border-gold pl-4 py-2">
                <div className="text-gold font-serif text-xl">{m.year}</div>
                <div className="text-stone">{m.event}</div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  )
}
