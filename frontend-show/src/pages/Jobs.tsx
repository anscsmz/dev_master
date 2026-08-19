import { useEffect, useState } from 'react'
import request from '../lib/request'

interface Job { id: number; title: string; location?: string; type?: string; department_name?: string; category_name?: string }

// 招聘入口：社会/校园 Tab + 职位卡 + 投递简历弹层（multipart → /api/public/resumes）
export default function Jobs() {
  const [cats, setCats] = useState<{ id: number; name: string }[]>([])
  const [catId, setCatId] = useState<number | undefined>(undefined)
  const [items, setItems] = useState<Job[]>([])
  const [loading, setLoading] = useState(false)

  // 投递弹层状态
  const [applyJob, setApplyJob] = useState<Job | null>(null)
  const [applyForm, setApplyForm] = useState({ name: '', phone: '', email: '' })
  const [applyFile, setApplyFile] = useState<File | null>(null)
  const [applyTip, setApplyTip] = useState<{ type: 'ok' | 'err'; msg: string } | null>(null)
  const [applying, setApplying] = useState(false)

  useEffect(() => {
    request
      .get('/public/job-categories')
      .then((d: any) => {
        setCats(d || [])
        if (d && d.length) setCatId(d[0].id)
      })
      .catch(() => {})
  }, [])

  useEffect(() => {
    if (cats.length === 0) return
    setLoading(true)
    request
      .get('/public/jobs', { params: { size: 50, category_id: catId } })
      .then((d: any) => setItems(d?.items || []))
      .catch(() => {})
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [catId])

  // 当前 Tab 决定简历来源（社会招聘→social / 校园招聘→campus）
  const currentCat = cats.find((c) => c.id === catId)
  const source = currentCat?.name === '校园招聘' ? 'campus' : 'social'

  const openApply = (job: Job) => {
    setApplyJob(job)
    setApplyForm({ name: '', phone: '', email: '' })
    setApplyFile(null)
    setApplyTip(null)
  }

  const submitApply = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!applyJob) return
    setApplyTip(null)
    if (!applyForm.name.trim()) return setApplyTip({ type: 'err', msg: '请填写姓名' })
    if (!/^1[0-9]{10}$/.test(applyForm.phone))
      return setApplyTip({ type: 'err', msg: '请输入正确的 11 位手机号' })
    if (applyFile && !/\.(pdf|doc|docx)$/i.test(applyFile.name))
      return setApplyTip({ type: 'err', msg: '简历附件仅支持 pdf/doc/docx' })

    setApplying(true)
    const fd = new FormData()
    fd.append('job_id', String(applyJob.id))
    fd.append('name', applyForm.name.trim())
    fd.append('phone', applyForm.phone.trim())
    fd.append('source', source)
    if (applyForm.email.trim()) fd.append('email', applyForm.email.trim())
    if (applyFile) fd.append('file', applyFile)

    try {
      await request.post('/public/resumes', fd)
      setApplyTip({ type: 'ok', msg: '投递成功，HR 将尽快与您联系' })
      setApplyJob(null)
    } catch (err: any) {
      setApplyTip({ type: 'err', msg: err?.response?.data?.message || err?.message || '投递失败，请稍后重试' })
    } finally {
      setApplying(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-10">
      <h1 className="text-3xl font-semibold mb-6">加入我们</h1>

      {/* 类别 Tab */}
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
        <div className="flex flex-col gap-3">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="h-20 bg-sand rounded-lg animate-pulse" />
          ))}
        </div>
      ) : items.length === 0 ? (
        <p className="text-stone text-center py-16">暂无在招职位</p>
      ) : (
        <div className="flex flex-col gap-3">
          {items.map((j) => (
            <div key={j.id} className="border border-sand rounded-lg p-4 flex items-center justify-between hover:border-gold transition-colors">
              <div>
                <div className="font-medium text-ink">{j.title}</div>
                <div className="text-sm text-stone mt-1">
                  {[j.department_name, j.location, j.type].filter(Boolean).join(' · ')}
                </div>
              </div>
              <button
                onClick={() => openApply(j)}
                className="shrink-0 bg-gold text-ink px-4 py-1.5 rounded text-sm hover:bg-goldd transition-colors"
              >
                投递简历
              </button>
            </div>
          ))}
        </div>
      )}

      {/* 投递简历弹层 */}
      {applyJob && (
        <div className="fixed inset-0 bg-black/40 z-50 flex items-center justify-center p-4" onClick={() => setApplyJob(null)}>
          <div className="bg-white rounded-lg p-6 w-full max-w-md" onClick={(e) => e.stopPropagation()}>
            <h2 className="text-xl font-semibold mb-1">投递简历</h2>
            <p className="text-stone text-sm mb-4">
              职位：{applyJob.title}（{currentCat?.name || '社会招聘'}）
            </p>
            <form onSubmit={submitApply} className="flex flex-col gap-3">
              <input
                className="border border-sand rounded px-3 py-2 bg-white"
                placeholder="姓名 *"
                value={applyForm.name}
                onChange={(e) => setApplyForm((f) => ({ ...f, name: e.target.value }))}
              />
              <input
                className="border border-sand rounded px-3 py-2 bg-white"
                placeholder="手机号 *"
                value={applyForm.phone}
                onChange={(e) => setApplyForm((f) => ({ ...f, phone: e.target.value }))}
              />
              <input
                className="border border-sand rounded px-3 py-2 bg-white"
                placeholder="邮箱（选填）"
                value={applyForm.email}
                onChange={(e) => setApplyForm((f) => ({ ...f, email: e.target.value }))}
              />
              <label className="border border-dashed border-sand rounded px-3 py-2 text-sm text-stone cursor-pointer hover:border-gold">
                {applyFile ? applyFile.name : '上传简历附件（pdf/doc/docx，≤10MB）'}
                <input
                  type="file"
                  accept=".pdf,.doc,.docx"
                  className="hidden"
                  onChange={(e) => setApplyFile(e.target.files?.[0] || null)}
                />
              </label>
              <div className="flex gap-3">
                <button
                  type="button"
                  onClick={() => setApplyJob(null)}
                  className="flex-1 border border-sand rounded py-2 text-stone"
                >
                  取消
                </button>
                <button
                  type="submit"
                  disabled={applying}
                  className="flex-1 bg-gold text-ink rounded py-2 hover:bg-goldd disabled:opacity-60"
                >
                  {applying ? '投递中…' : '确认投递'}
                </button>
              </div>
              {applyTip && (
                <p className={applyTip.type === 'ok' ? 'text-gold text-sm' : 'text-red-600 text-sm'}>
                  {applyTip.msg}
                </p>
              )}
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
