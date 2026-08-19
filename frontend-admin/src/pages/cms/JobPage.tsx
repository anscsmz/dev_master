import { Tag } from 'antd'
import CmsPage from './CmsPage'
import type { FieldCfg } from './CmsPage'

// 招聘职位管理（对照 UI/UX §3.7：7 列）
const columns = [
  { title: '职位', dataIndex: 'title' },
  {
    title: '类别', dataIndex: 'category_name', width: 100,
    render: (v: string) => (v ? <Tag color="blue">{v}</Tag> : '-'),
  },
  { title: '部门', dataIndex: 'department_name', width: 100, render: (v: string) => v || '-' },
  { title: '地点', dataIndex: 'location', width: 110, render: (v: string) => v || '-' },
  { title: '类型', dataIndex: 'type', width: 90, render: (v: string) => v || '-' },
  {
    title: '状态', dataIndex: 'status', width: 90,
    render: (v: string) => (v === 'published' ? <Tag color="gold">发布</Tag> : <Tag>草稿</Tag>),
  },
]

const fields: FieldCfg[] = [
  { name: 'title', label: '职位名称', type: 'text', required: true },
  {
    name: 'category_id', label: '招聘类别', type: 'select', required: true, fetchUrl: '/job-categories',
    optionLabel: (i) => i.name, optionValue: (i) => i.id,
  },
  {
    name: 'department_id', label: '用人部门', type: 'select', fetchUrl: '/departments',
    optionLabel: (i) => i.name, optionValue: (i) => i.id,
  },
  { name: 'location', label: '工作地点', type: 'text' },
  { name: 'type', label: '类型', type: 'text', placeholder: '全职/兼职/实习' },
  { name: 'desc', label: '职位描述', type: 'textarea' },
  {
    name: 'status', label: '状态', type: 'select',
    options: [
      { label: '发布 published', value: 'published' },
      { label: '草稿 draft', value: 'draft' },
    ],
  },
  { name: 'published_at', label: '发布时间', type: 'date' },
  { name: 'is_activate', label: '启用', type: 'switch' },
]

export default function JobPage() {
  return <CmsPage title="招聘职位管理" endpoint="/jobs" columns={columns} fields={fields} />
}
