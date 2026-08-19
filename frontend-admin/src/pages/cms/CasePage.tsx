import { Image, Tag } from 'antd'
import CmsPage from './CmsPage'
import type { FieldCfg } from './CmsPage'

// 案例管理（对照 UI/UX §3.7：7 列）
const columns = [
  { title: '标题', dataIndex: 'title' },
  {
    title: '封面', dataIndex: 'cover', width: 100,
    render: (v: string) => (v ? <Image src={v} width={56} height={40} style={{ objectFit: 'cover' }} /> : '-'),
  },
  {
    title: '标签', dataIndex: 'tags', width: 140,
    render: (v: string[]) => (Array.isArray(v) ? v.map((t) => <Tag key={t}>{t}</Tag>) : '-'),
  },
  {
    title: '发布时间', dataIndex: 'published_at', width: 170,
    render: (v: string) => (v ? new Date(v).toLocaleString('zh-CN') : '-'),
  },
  { title: '排序', dataIndex: 'sort', width: 70 },
  {
    title: '状态', dataIndex: 'is_activate', width: 80,
    render: (v: boolean) => (v ? <Tag color="gold">启用</Tag> : <Tag>禁用</Tag>),
  },
]

const fields: FieldCfg[] = [
  { name: 'title', label: '案例标题', type: 'text', required: true },
  { name: 'cover', label: '封面', type: 'image' },
  { name: 'gallery', label: '图册', type: 'images' },
  { name: 'tags', label: '标签', type: 'text', arrayString: true, placeholder: '逗号分隔，如：现代简约，120㎡' },
  { name: 'desc', label: '描述/亮点', type: 'textarea' },
  { name: 'published_at', label: '发布时间', type: 'date' },
  { name: 'sort', label: '排序（小在前）', type: 'number' },
  { name: 'is_activate', label: '启用', type: 'switch' },
]

export default function CasePage() {
  return <CmsPage title="案例管理" endpoint="/cases" columns={columns} fields={fields} />
}
