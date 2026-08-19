import { useState } from 'react'

// 图片组件：加载失败（外链失效/缺图）时回退"无图"占位块
// 符合 UI/UX 规范：图片必须有 onError 兜底，避免破图
export default function Img({
  src,
  alt,
  className,
}: {
  src?: string
  alt?: string
  className?: string
}) {
  const [err, setErr] = useState(false)

  // 无 src 或加载失败 -> 占位
  if (!src || err) {
    return (
      <div
        className={`flex items-center justify-center bg-sand text-stone/60 text-xs ${className || ''}`}
      >
        无图
      </div>
    )
  }

  return (
    <img
      src={src}
      alt={alt || ''}
      className={className}
      loading="lazy"
      onError={() => setErr(true)}
    />
  )
}
