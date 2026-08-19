import { useState } from 'react'
import request from '../lib/request'

// 在线预约：受控表单 -> POST /api/public/appointments（字段对齐后端 AppointmentIn）
const needTypes = ['到店体验', '免费量房', '设计咨询', '全屋定制']

export default function Appointment() {
  const [form, setForm] = useState({
    name: '',
    phone: '',
    city: '',
    need_type: needTypes[0],
    remark: '',
  })
  const [tip, setTip] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null)
  const [submitting, setSubmitting] = useState(false)

  const change = (k: keyof typeof form, v: string) =>
    setForm((f) => ({ ...f, [k]: v }))

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setTip(null)
    if (!form.name.trim()) return setTip({ type: 'err', msg: '请填写称呼' })
    if (!/^1[0-9]{10}$/.test(form.phone))
      return setTip({ type: 'err', msg: '请输入正确的 11 位手机号' })
    if (!form.city.trim()) return setTip({ type: 'err', msg: '请填写所在城市' })

    setSubmitting(true)
    try {
      await request.post('/public/appointments', {
        name: form.name.trim(),
        phone: form.phone.trim(),
        city: form.city.trim(),
        need_type: form.need_type,
        remark: form.remark.trim() || undefined,
      })
      setTip({ type: 'ok', msg: '提交成功，顾问将尽快与您联系' })
      setForm({ name: '', phone: '', city: '', need_type: needTypes[0], remark: '' })
    } catch (err: any) {
      setTip({ type: 'err', msg: err?.response?.data?.message || err?.message || '提交失败，请稍后重试' })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-semibold mb-2 text-center">在线预约</h1>
      <p className="text-stone text-center mb-8">填写需求，顾问将在 24 小时内与您联系</p>
      <form onSubmit={submit} className="flex flex-col gap-4">
        <div className="grid sm:grid-cols-2 gap-4">
          <input
            className="border border-sand rounded px-3 py-2 bg-white"
            placeholder="您的称呼 *"
            value={form.name}
            onChange={(e) => change('name', e.target.value)}
          />
          <input
            className="border border-sand rounded px-3 py-2 bg-white"
            placeholder="手机号 *"
            value={form.phone}
            onChange={(e) => change('phone', e.target.value)}
          />
        </div>
        <input
          className="border border-sand rounded px-3 py-2 bg-white"
          placeholder="所在城市 *"
          value={form.city}
          onChange={(e) => change('city', e.target.value)}
        />
        <select
          className="border border-sand rounded px-3 py-2 bg-white"
          value={form.need_type}
          onChange={(e) => change('need_type', e.target.value)}
        >
          {needTypes.map((t) => (
            <option key={t} value={t}>
              {t}
            </option>
          ))}
        </select>
        <textarea
          className="border border-sand rounded px-3 py-2 bg-white h-24"
          placeholder="留言（选填）"
          value={form.remark}
          onChange={(e) => change('remark', e.target.value)}
        />
        <button
          type="submit"
          disabled={submitting}
          className="bg-ink text-ivory py-2 rounded hover:bg-goldd disabled:opacity-60"
        >
          {submitting ? '提交中…' : '提交预约'}
        </button>
        {tip && (
          <p className={tip.type === 'ok' ? 'text-gold text-sm' : 'text-red-600 text-sm'}>
            {tip.msg}
          </p>
        )}
      </form>
    </div>
  )
}
