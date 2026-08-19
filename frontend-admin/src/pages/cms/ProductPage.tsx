import { Image, Tag } from 'antd'
import CmsPage from './CmsPage'
import type { FieldCfg } from './CmsPage'

const statusColor: Record<string, string> = { on_sale: 'red', off_shelf: 'default', draft: 'orange' }
const statusText: Record<string, string> = { on_sale: '在售', off_shelf: '下架', draft: '草稿' }

// 产品管理（对照 UI/UX §3.7：8 列）
const columns = [
  { title: '编号', dataIndex: 'product_no', width: 110 },
  { title: '名称', dataIndex: 'name' },
  { title: '系列', dataIndex: 'series_name', width: 90 },
  { title: '空间', dataIndex: 'space_name', width: 90 },
  {
    title: '状态', dataIndex: 'publish_status', width: 80,
    render: (v: string) => <Tag color={statusColor[v] || 'default'}>{statusText[v] || v}</Tag>,
  },
  {
    title: '封面', dataIndex: 'cover_url', width: 100,
    render: (v: string) => (v ? <Image src={v} width={56} height={40} style={{ objectFit: 'cover' }} /> : '-'),
  },
  { title: '排序', dataIndex: 'sort', width: 70 },
]

const fields: FieldCfg[] = [
  { name: 'product_no', label: '产品编号', type: 'text', required: true, placeholder: '唯一编号，如 TP-001' },
  { name: 'name', label: '产品名称', type: 'text', required: true },
  {
    name: 'series_id', label: '所属系列', type: 'select', required: true, fetchUrl: '/product-series',
    optionLabel: (i) => i.name, optionValue: (i) => i.id,
  },
  {
    name: 'space_id', label: '所属空间', type: 'select', required: true, fetchUrl: '/spaces',
    optionLabel: (i) => i.name, optionValue: (i) => i.id,
  },
  {
    name: 'publish_status', label: '发布状态', type: 'select', required: true,
    options: [
      { label: '在售 on_sale', value: 'on_sale' },
      { label: '下架 off_shelf', value: 'off_shelf' },
      { label: '草稿 draft', value: 'draft' },
    ],
  },
  { name: 'cover_url', label: '封面图', type: 'image' },
  { name: 'other_images', label: '其它图片', type: 'images' },
  { name: 'spec_params', label: '规格参数（JSON）', type: 'textarea', placeholder: '{"材质":"实木","尺寸":"2000×900mm"}' },
  { name: 'description', label: '产品描述', type: 'textarea' },
  { name: 'is_top', label: '置顶', type: 'switch' },
  { name: 'sort', label: '排序（小在前）', type: 'number' },
  { name: 'is_activate', label: '启用', type: 'switch' },
]

export default function ProductPage() {
  return <CmsPage title="产品管理" endpoint="/products" columns={columns} fields={fields} />
}
