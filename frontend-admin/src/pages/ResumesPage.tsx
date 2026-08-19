import { useEffect, useState } from 'react'
import { Table, Button, Modal, Select, Tag, message, Tabs, Space, Typography } from 'antd'
import request from '../lib/request'

// 简历状态映射
const STATUS: Record<string, { text: string; color: string }> = {
  pending: { text: '待筛选', color: 'orange' },
  interview: { text: '面试中', color: 'blue' },
  hired: { text: '已录用', color: 'green' },
  rejected: { text: '不合适', color: 'default' },
}
const STATUS_OPTIONS = Object.entries(STATUS).map(([v, s]) => ({ value: v, label: s.text }))

// 简历管理：来源 Tab（全部/社会/校园）+ 列表（5 列）+ 详情 Modal（通过/淘汰）
export default function ResumesPage() {
  const [tab, setTab] = useState('all')
  const [rows, setRows] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(false)
  const [current, setCurrent] = useState<any | null>(null)
  const [open, setOpen] = useState(false)
  const [nextStatus, setNextStatus] = useState('pending')
  const [saving, setSaving] = useState(false)

  const load = (p = page, src = tab) => {
    setLoading(true)
    const params: Record<string, any> = { page: p, size: 10 }
    if (src !== 'all') params.source = src
    request
      .get('/admin/resumes', { params })
      .then((d: any) => {
        setRows(d.items || [])
        setTotal(d.total || 0)
        setPage(p)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load(1, tab)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [tab])

  const openDetail = (r: any) => {
    setCurrent(r)
    setNextStatus(r.status)
    setOpen(true)
  }

  const save = async () => {
    if (!current) return
    setSaving(true)
    try {
      await request.put(`/admin/resumes/${current.id}`, { status: nextStatus })
      message.success('已更新')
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
    { title: '职位', dataIndex: 'job_title', render: (v: string) => v || '-' },
    { title: '手机', dataIndex: 'phone', width: 130 },
    {
      title: '来源', dataIndex: 'source', width: 80,
      render: (v: string) => (v === 'campus' ? <Tag color="blue">校园</Tag> : v === 'social' ? <Tag color="gold">社会</Tag> : '-'),
    },
    {
      title: '状态', dataIndex: 'status', width: 90,
      render: (v: string) => <Tag color={STATUS[v]?.color || 'default'}>{STATUS[v]?.text || v}</Tag>,
    },
    {
      title: '投递时间', dataIndex: 'delivered_at', width: 170,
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
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
        <h2 style={{ margin: 0, fontSize: 20, fontWeight: 600 }}>简历管理</h2>
      </div>
      <Tabs
        activeKey={tab}
        onChange={setTab}
        items={[
          { key: 'all', label: '全部' },
          { key: 'social', label: '社会招聘' },
          { key: 'campus', label: '校园招聘' },
        ]}
        style={{ marginBottom: 8 }}
      />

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
        title="简历详情 / 处理"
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
              <div><b>邮箱：</b>{current.email || '—'}</div>
              <div><b>职位：</b>{current.job_title || '-'}</div>
            </div>
            <div>
              <b>投递时间：</b>{current.delivered_at ? new Date(current.delivered_at).toLocaleString('zh-CN') : '-'}
            </div>
            {current.file_url && (
              <div>
                <b>简历附件：</b>
                <Typography.Link href={current.file_url} target="_blank">查看附件</Typography.Link>
              </div>
            )}
            <div>
              <b>处理状态：</b>
              <Select style={{ width: 160, marginLeft: 8 }} value={nextStatus} onChange={setNextStatus} options={STATUS_OPTIONS} />
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
