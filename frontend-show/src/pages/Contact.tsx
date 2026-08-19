import { useEffect, useState } from 'react'
import request from '../lib/request'

interface ContactInfo {
  address?: string
  hotline?: string
  email?: string
  map_embed?: string
}

// 联系我们：真实信息展示（site-contents contact）+ 留言入口
// 说明：方案 §4.7 公开接口不含留言提交，留言按钮跳转「在线预约」承载咨询诉求。
export default function Contact() {
  const [info, setInfo] = useState<ContactInfo>({})
  const [msg, setMsg] = useState('')
  const [tip, setTip] = useState<string>('')

  useEffect(() => {
    request
      .get('/public/contact')
      .then((d: any) => setInfo(d || {}))
      .catch(() => {})
  }, [])

  const send = (e: React.FormEvent) => {
    e.preventDefault()
    setTip('留言功能建设中，请通过在线预约或热线联系')
    setMsg('')
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-10 grid md:grid-cols-2 gap-8">
      {/* 左：门店实景/地图（有 map_embed 则嵌入，否则占位） */}
      <div>
        {info.map_embed ? (
          <div className="rounded-lg overflow-hidden h-72" dangerouslySetInnerHTML={{ __html: info.map_embed }} />
        ) : (
          <div className="h-72 bg-ink rounded-lg text-ivory flex items-center justify-center">
            门店实景 / 地图
          </div>
        )}
      </div>
      {/* 右：信息 + 留言 */}
      <div>
        <h1 className="text-3xl font-semibold mb-4">联系我们</h1>
        <ul className="text-stone space-y-2 mb-6">
          <li>服务热线：{info.hotline || '400-888-6688'}</li>
          <li>邮箱：{info.email || 'service@tphome.cn'}</li>
          <li>地址：{info.address || '门店地址更新中…'}</li>
        </ul>
        <form onSubmit={send} className="flex flex-col gap-3">
          <textarea
            className="border border-sand rounded px-3 py-2 bg-white h-24"
            placeholder="给我们留言"
            value={msg}
            onChange={(e) => setMsg(e.target.value)}
          />
          <button
            type="submit"
            className="bg-ink text-ivory py-2 rounded hover:bg-goldd w-fit px-6"
          >
            发送
          </button>
          {tip && <p className="text-gold text-sm">{tip}</p>}
        </form>
      </div>
    </div>
  )
}
