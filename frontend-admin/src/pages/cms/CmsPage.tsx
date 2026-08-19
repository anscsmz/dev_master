import { useEffect, useState } from 'react'
import {
  Table, Button, Modal, Form, Input, InputNumber, Switch, Select,
  Space, Popconfirm, message, DatePicker,
} from 'antd'
import { PlusOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'
import request from '../../lib/request'
import { UploadImage, ImagesUpload } from './Upload'

/** 表单字段配置（配置驱动渲染） */
export interface FieldCfg {
  name: string
  label: string
  type: 'text' | 'textarea' | 'number' | 'switch' | 'select' | 'image' | 'images' | 'date'
  /** select 固定选项 */
  options?: { label: string; value: string | number }[]
  /** select 数据源：/api/admin 之后的路径（如 '/spaces'） */
  fetchUrl?: string
  /** fetchUrl 数据映射 label（默认 item.name） */
  optionLabel?: (item: any) => string
  /** fetchUrl 数据映射 value（默认 item.id） */
  optionValue?: (item: any) => any
  /** 逗号分隔字符串 ↔ 数组（如 tags） */
  arrayString?: boolean
  required?: boolean
  placeholder?: string
}

export interface CmsPageProps {
  title: string
  /** /api/admin 之后的资源路径，如 '/banners' */
  endpoint: string
  rowKey?: string
  /** AntD Table 列（操作列由组件追加） */
  columns: any[]
  fields: FieldCfg[]
}

/** 配置驱动的通用 CRUD 页面：列表 + 新增/编辑 Modal + 软删除 */
export default function CmsPage({ title, endpoint, columns, fields, rowKey = 'id' }: CmsPageProps) {
  const [rows, setRows] = useState<any[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [size, setSize] = useState(10)
  const [loading, setLoading] = useState(false)
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<any | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [options, setOptions] = useState<Record<string, any[]>>({})
  const [form] = Form.useForm()

  const load = async (p = page, s = size) => {
    setLoading(true)
    try {
      const data: any = await request.get(endpoint, { params: { page: p, size: s } })
      setRows(data.items || [])
      setTotal(data.total || 0)
      setPage(p)
    } catch {
      /* 网络错误由拦截器提示 */
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load(1, size)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [endpoint])

  // 加载 select 数据源
  useEffect(() => {
    fields
      .filter((f) => f.fetchUrl)
      .forEach((f) => {
        request
          .get(f.fetchUrl!)
          .then((data: any) => setOptions((prev) => ({ ...prev, [f.name]: data || [] })))
          .catch(() => {})
      })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const openCreate = () => {
    setEditing(null)
    form.resetFields()
    setOpen(true)
  }

  const openEdit = (row: any) => {
    setEditing(row)
    const init: any = { ...row }
    // 日期字符串 → dayjs（DatePicker 需要）；数组 → 逗号分隔（arrayString 字段）
    fields.forEach((f) => {
      if (f.type === 'date' && init[f.name]) init[f.name] = dayjs(init[f.name])
      if (f.arrayString && Array.isArray(init[f.name])) init[f.name] = init[f.name].join('，')
    })
    form.setFieldsValue(init)
    setOpen(true)
  }

  const submit = async () => {
    const values = await form.validateFields()
    // dayjs → ISO；arrayString → 数组
    fields.forEach((f) => {
      if (f.type === 'date') {
        const v = values[f.name]
        values[f.name] = v ? (typeof v.toISOString === 'function' ? v.toISOString() : v) : null
      }
      if (f.arrayString) {
        values[f.name] = String(values[f.name] || '')
          .split(/[,，]/)
          .map((s: string) => s.trim())
          .filter(Boolean)
      }
    })
    setSubmitting(true)
    try {
      if (editing) await request.put(`${endpoint}/${editing[rowKey]}`, values)
      else await request.post(endpoint, values)
      message.success('保存成功')
      setOpen(false)
      load(page)
    } catch (e: any) {
      message.error(e?.response?.data?.message || e.message || '保存失败')
    } finally {
      setSubmitting(false)
    }
  }

  const remove = async (row: any) => {
    try {
      await request.delete(`${endpoint}/${row[rowKey]}`)
      message.success('已删除（可到列表恢复启用）')
      load(page)
    } catch {
      message.error('删除失败')
    }
  }

  const actionCol = {
    title: '操作',
    key: '_action',
    width: 130,
    render: (_: any, row: any) => (
      <Space>
        <Button size="small" type="link" onClick={() => openEdit(row)}>
          编辑
        </Button>
        <Popconfirm title="确定删除？" onConfirm={() => remove(row)}>
          <Button size="small" type="link" danger>
            删除
          </Button>
        </Popconfirm>
      </Space>
    ),
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <h2 style={{ margin: 0, fontSize: 20, fontWeight: 600 }}>{title}</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
          新增
        </Button>
      </div>

      <Table
        rowKey={rowKey}
        columns={[...columns, actionCol]}
        dataSource={rows}
        loading={loading}
        scroll={{ x: 'max-content' }}
        pagination={{
          current: page,
          pageSize: size,
          total,
          showSizeChanger: true,
          showTotal: (t) => `共 ${t} 条`,
        }}
        onChange={(pg) => {
          setSize(pg.pageSize || 10)
          load(pg.current || 1, pg.pageSize || 10)
        }}
      />

      <Modal
        title={editing ? `编辑${title}` : `新增${title}`}
        open={open}
        onOk={submit}
        confirmLoading={submitting}
        onCancel={() => setOpen(false)}
        width={640}
        destroyOnClose
      >
        <Form form={form} layout="vertical" style={{ marginTop: 8 }}>
          {fields.map((f) => {
            const opts = f.options
              ? f.options
              : (options[f.name] || []).map((item) => ({
                  label: f.optionLabel ? f.optionLabel(item) : item.name ?? item.label,
                  value: f.optionValue ? f.optionValue(item) : item.id ?? item.value,
                }))
            return (
              <Form.Item
                key={f.name}
                name={f.name}
                label={f.label}
                valuePropName={f.type === 'switch' ? 'checked' : 'value'}
                rules={f.required ? [{ required: true, message: `请填写${f.label}` }] : []}
              >
                {renderField(f, opts)}
              </Form.Item>
            )
          })}
        </Form>
      </Modal>
    </div>
  )
}

function renderField(f: FieldCfg, opts: { label: any; value: any }[]) {
  switch (f.type) {
    case 'textarea':
      return <Input.TextArea rows={4} placeholder={f.placeholder} />
    case 'number':
      return <InputNumber style={{ width: '100%' }} />
    case 'switch':
      return <Switch />
    case 'select':
      return <Select options={opts} placeholder={f.placeholder} />
    case 'image':
      return <UploadImage />
    case 'images':
      return <ImagesUpload />
    case 'date':
      return <DatePicker showTime style={{ width: '100%' }} />
    default:
      return <Input placeholder={f.placeholder} />
  }
}
