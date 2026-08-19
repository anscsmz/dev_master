import { Tag } from 'antd'
import CmsPage from './CmsPage'
import type { FieldCfg } from './CmsPage'

// 新闻管理（对照 UI/UX §3.7：4 列）
const columns = [
  { title: '标题', dataIndex: 'title' },
  {
    title: '分类', dataIndex: 'category_name', width: 110,
    render: (v: string) => (v ? <Tag color="gold">{v}</Tag> : '-'),
  },
  {
    title: '发布时间', dataIndex: 'published_at', width: 170,
    render: (v: string) => (v ? new Date(v).toLocaleString('zh-CN') : '-'),
  },
]

const fields: FieldCfg[] = [
  { name: 'title', label: '标题', type: 'text', required: true },
  {
    name: 'category_id', label: '分类', type: 'select', required: true, fetchUrl: '/news-categories',
    optionLabel: (i) => i.name, optionValue: (i) => i.id,
  },
  { name: 'cover_url', label: '封面图', type: 'image' },
  { name: 'summary', label: '摘要', type: 'text' },
  { name: 'body', label: '正文（富文本 HTML）', type: 'textarea' },
  { name: 'source', label: '来源', type: 'text' },
  { name: 'is_published', label: '发布', type: 'switch' },
  { name: 'is_top', label: '置顶', type: 'switch' },
  { name: 'published_at', label: '发布时间', type: 'date' },
  { name: 'expire_at', label: '截止时间', type: 'date' },
  { name: 'is_activate', label: '启用', type: 'switch' },
]

export default function NewsPage() {
  return <CmsPage title="新闻管理" endpoint="/news" columns={columns} fields={fields} />
}
