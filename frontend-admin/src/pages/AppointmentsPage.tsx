import { useEffect, useState } from 'react'
import { Table, Button, Modal, Select, Input, Tag, message, Space } from 'antd'
import request from '../lib/request'

// 预约工单状态映射
const STATUS: Record<string, { text: string; color: string }> = {
  pending: { text: '待跟进', color: 'orange' },
  contacted: { text: '已联系', color: 'blue' },
  done: { text: '已完成', color: 'green' },
  invalid: { text: '已失效', color: 'default' },
}
const STATUS_OPTIONS = Object.entries(STATUS).map(([v, s]) => ({ value: v, label: s.text }))

// 预约工单：状态筛选 + 列表（6 列）+ 详情 Modal（状态流转 + 处理备注）
export default function AppointmentsPage() {
  const [rows, setRows] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [status, setStatus] = useState<string | undefined>(undefined)
  const [loading, setLoading] = useState(false)
  const [current, setCurrent] = useState<any | null>(null)
  const [open, setOpen] = useState(false)
  const [nextStatus, setNextStatus] = useState('pending')
  const [note, setNote] = useState('')
  const [saving, setSaving] = useState(false)

  const load = (p = page, s = status) => {
    setLoading(true)
    request
      .get('/admin/appointments', { params: { page: p, size: 10, status: s } })
      .then((d: any) => {
        setRows(d.items || [])
        setTotal(d.total || 0)
        setPage(p)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load(1, status)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [status])

  const openDetail = (r: any) => {
    setCurrent(r)
    setNextStatus(r.status)
    setNote(r.handle_note || '')
    setOpen(true)
  }

  const save = async () => {
    if (!current) return
    setSaving(true)
    try {
      await request.put(`/admin/appointments/${current.id}`, { status: nextStatus, handle_note: note })
      message.success('工单已更新')
      setOpen(false)
      load(page)
    } catch (e: any) {
      message.error(e?.response?.data?.message || '保存失败')
    } finally {
      setSaving(false)
    }
  }

  const columns = [
    { title: '姓名', dataIndex: 'name', width: 90 },
    { title: '手机', dataIndex: 'phone', width: 130 },
    { title: '城市', dataIndex: 'city', width: 90 },
    { title: '需求类型', dataIndex: 'need_type', width: 100 },
    {
      title: '状态', dataIndex: 'status', width: 90,
      render: (v: string) => <Tag color={STATUS[v]?.color || 'default'}>{STATUS[v]?.text || v}</Tag>,
    },
    {
      title: '提交时间', dataIndex: 'submitted_at', width: 170,
      render: (v: string) => (v ? new Date(v).toLocaleString('zh-CN') : '-'),
    },
    {
      title: '操作', key: '_op', width: 80,
      render: (_: any, r: any) => (
        <Button size="small" type="link" onClick={() => openDetail(r)}>处理</Button>
      ),
    },
  ]

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <h2 style={{ margin: 0, fontSize: 20, fontWeight: 600 }}>预约工单</h2>
        <Select
          allowClear
          placeholder="状态筛选"
          style={{ width: 140 }}
          options={STATUS_OPTIONS}
          value={status}
          onChange={(v) => setStatus(v)}
        />
      </div>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={rows}
        loading={loading}
        scroll={{ x: 'max-content' }}
        pagination={{
          current: page,
          pageSize: 10,
          total,
          showSizeChanger: false,
          showTotal: (t) => `共 ${t} 条`,
        }}
        onChange={(pg) => load(pg.current || 1)}
      />

      <Modal
        title="工单详情 / 处理"
        open={open}
        onOk={save}
        confirmLoading={saving}
        onCancel={() => setOpen(false)}
        width={560}
      >
        {current && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
              <div><b>姓名：</b>{current.name}</div>
              <div><b>手机：</b>{current.phone}</div>
              <div><b>城市：</b>{current.city}</div>
              <div><b>需求：</b>{current.need_type}</div>
            </div>
            <div><b>留言：</b>{current.remark || '—'}</div>
            <div><b>提交时间：</b>{current.submitted_at ? new Date(current.submitted_at).toLocaleString('zh-CN') : '-'}</div>
            <div>
              <b>状态：</b>
              <Select style={{ width: 160, marginLeft: 8 }} value={nextStatus} onChange={setNextStatus} options={STATUS_OPTIONS} />
            </div>
            <div>
              <b>处理备注：</b>
              <Input.TextArea rows={3} style={{ marginTop: 4 }} value={note} onChange={(e) => setNote(e.target.value)} placeholder="记录跟进情况" />
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
