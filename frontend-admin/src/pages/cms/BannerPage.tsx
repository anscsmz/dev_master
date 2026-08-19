import { Image, Tag } from 'antd'
import CmsPage from './CmsPage'
import type { FieldCfg } from './CmsPage'

// 轮播 Banner 管理（对照 UI/UX §3.7：5 列）
const columns = [
  {
    title: '图片', dataIndex: 'image', width: 100,
    render: (v: string) => (v ? <Image src={v} width={56} height={40} style={{ objectFit: 'cover' }} /> : '-'),
  },
  { title: '标题', dataIndex: 'title' },
  { title: '链接', dataIndex: 'url', ellipsis: true },
  { title: '排序', dataIndex: 'sort', width: 70 },
  {
    title: '状态', dataIndex: 'is_activate', width: 80,
    render: (v: boolean) => (v ? <Tag color="gold">启用</Tag> : <Tag>禁用</Tag>),
  },
]

const fields: FieldCfg[] = [
  { name: 'image', label: '图片', type: 'image', required: true },
  { name: 'title', label: '标题', type: 'text', placeholder: '轮播标题文案（可空）' },
  { name: 'url', label: '跳转链接', type: 'text', placeholder: '前台页面或外链（可空）' },
  { name: 'sort', label: '排序（小在前）', type: 'number' },
  { name: 'is_activate', label: '启用', type: 'switch' },
]

export default function BannerPage() {
  return <CmsPage title="轮播 Banner" endpoint="/banners" columns={columns} fields={fields} />
}
