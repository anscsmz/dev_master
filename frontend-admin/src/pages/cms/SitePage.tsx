import { useEffect, useState } from 'react'
import { Tabs, Form, Input, Button, message, Space, InputNumber } from 'antd'
import request from '../../lib/request'
import { UploadImage } from './Upload'

// 站点内容 Tab 配置：普通字段用 Form 编辑；history 为数组，用 JSON 编辑
const TABS: {
  key: string
  label: string
  json?: boolean
  fields?: { name: string; label: string; type: 'text' | 'textarea' | 'image' | 'number' }[]
}[] = [
  {
    key: 'about',
    label: '关于 TP',
    fields: [
      { name: 'summary', label: '企业简介', type: 'textarea' },
      { name: 'image', label: '配图', type: 'image' },
    ],
  },
  {
    key: 'brand',
    label: '品牌介绍',
    fields: [
      { name: 'slogan', label: '品牌口号', type: 'text' },
      { name: 'story', label: '品牌故事', type: 'textarea' },
    ],
  },
  { key: 'history', label: '发展历程', json: true },
  {
    key: 'contact',
    label: '联系我们',
    fields: [
      { name: 'address', label: '门店地址', type: 'text' },
      { name: 'hotline', label: '服务热线', type: 'text' },
      { name: 'email', label: '联系邮箱', type: 'text' },
      { name: 'map_embed', label: '地图嵌入代码', type: 'textarea' },
    ],
  },
]

/** 站点内容管理：按 key 编辑 value JSON（about/brand 表单；history JSON；contact 表单） */
export default function SitePage() {
  const [form] = Form.useForm()
  const [values, setValues] = useState<Record<string, any>>({})
  const [active, setActive] = useState('about')
  const [saving, setSaving] = useState(false)

  const load = async () => {
    const data: any = await request.get('/admin/site-contents')
    const map: Record<string, any> = {}
    ;(data || []).forEach((item: any) => {
      map[item.key] = item.value
    })
    setValues(map)
  }

  useEffect(() => {
    load()
  }, [])

  // 切换 Tab / 数据加载后回填表单
  useEffect(() => {
    const cfg = TABS.find((t) => t.key === active)
    if (!cfg) return
    if (cfg.json) {
      form.setFieldsValue({ json: JSON.stringify(values[active] || [], null, 2) })
    } else {
      form.setFieldsValue({ ...(values[active] || {}) })
    }
  }, [active, values, form])

  const save = async () => {
    const cfg = TABS.find((t) => t.key === active)
    if (!cfg) return
    let value: any = await form.validateFields()
    if (cfg.json) {
      try {
        value = JSON.parse(value.json || '[]')
      } catch {
        message.error('发展历程 JSON 格式错误')
        return
      }
    }
    setSaving(true)
    try {
      await request.put(`/admin/site-contents/${active}`, { value })
      message.success('保存成功')
      load()
    } catch (e: any) {
      message.error(e?.response?.data?.message || '保存失败')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <h2 style={{ margin: 0, fontSize: 20, fontWeight: 600 }}>站点内容（关于/品牌/历程/联系）</h2>
        <Button type="primary" loading={saving} onClick={save}>
          保存当前 Tab
        </Button>
      </div>
      <Tabs activeKey={active} onChange={setActive} items={TABS.map((t) => ({ key: t.key, label: t.label }))} />
      <div style={{ maxWidth: 720, marginTop: 8 }}>
        <Form form={form} layout="vertical">
          {(() => {
            const cfg = TABS.find((t) => t.key === active)
            if (!cfg) return null
            if (cfg.json) {
              return (
                <Form.Item name="json" label="发展历程（JSON 数组，[{year,event}]）">
                  <Input.TextArea rows={12} style={{ fontFamily: 'monospace' }} />
                </Form.Item>
              )
            }
            return cfg.fields!.map((f) => (
              <Form.Item key={f.name} name={f.name} label={f.label}>
                {f.type === 'textarea' ? (
                  <Input.TextArea rows={4} />
                ) : f.type === 'image' ? (
                  <UploadImage />
                ) : f.type === 'number' ? (
                  <InputNumber style={{ width: '100%' }} />
                ) : (
                  <Input />
                )}
              </Form.Item>
            ))
          })()}
        </Form>
      </div>
    </div>
  )
}
