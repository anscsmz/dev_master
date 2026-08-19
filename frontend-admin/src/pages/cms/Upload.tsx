import { Upload, message } from 'antd'
import { PlusOutlined } from '@ant-design/icons'
import request from '../../lib/request'

// 通用上传：POST /api/admin/upload，返回 { url }
async function uploadFile(file: File): Promise<string> {
  const fd = new FormData()
  fd.append('file', file)
  const data: any = await request.post('/admin/upload', fd)
  return data.url
}

/** 单图上传（封面/轮播图），受控组件：value=url，onChange(url) */
export function UploadImage({ value, onChange }: { value?: string; onChange?: (v: string) => void }) {
  const fileList = value
    ? [{ uid: '-1', name: 'image', status: 'done' as const, url: value }]
    : []
  return (
    <Upload
      listType="picture-card"
      fileList={fileList}
      maxCount={1}
      accept="image/*"
      customRequest={async ({ file, onSuccess, onError }) => {
        try {
          const url = await uploadFile(file as File)
          onChange?.(url)
          onSuccess?.({ url })
          message.success('上传成功')
        } catch (e) {
          onError?.(e as any)
          message.error('上传失败')
        }
      }}
      onRemove={() => {
        onChange?.('')
        return true
      }}
    >
      {value ? null : <PlusOutlined />}
    </Upload>
  )
}

/** 多图上传（图册/其它图片），受控组件：value=string[]，onChange(string[]) */
export function ImagesUpload({ value, onChange }: { value?: string[]; onChange?: (v: string[]) => void }) {
  const list = (value || []).map((url, i) => ({
    uid: String(i),
    name: `img-${i}`,
    status: 'done' as const,
    url,
  }))
  return (
    <Upload
      listType="picture-card"
      fileList={list}
      multiple
      accept="image/*"
      customRequest={async ({ file, onSuccess, onError }) => {
        try {
          const url = await uploadFile(file as File)
          onChange?.([...(value || []), url])
          onSuccess?.({ url })
          message.success('上传成功')
        } catch (e) {
          onError?.(e as any)
          message.error('上传失败')
        }
      }}
      onRemove={(f) => {
        onChange?.((value || []).filter((u) => u !== f.url))
        return true
      }}
    >
      <PlusOutlined />
    </Upload>
  )
}
