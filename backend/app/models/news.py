"""新闻/资讯表（内容类）：前台新闻中心。

外键：category_id RESTRICT。
- is_published：是否发布（与 is_activate 总开关并存）。
- is_top：置顶（仅影响排序）。
- 前台可见规则（§1.5）：is_activate=TRUE 且 is_published=TRUE 且 (expire_at IS NULL 或 expire_at>now())。
索引：category_id/is_published/is_top/is_activate+is_published+published_at。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Integer, Boolean, DateTime, ForeignKey, Index, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class News(AuditMixin):
    """新闻实体。"""

    __tablename__ = "news"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 分类
    category_id: Mapped[int] = mapped_column(
        ForeignKey("news_categories.id", ondelete="RESTRICT"), nullable=False, comment="分类"
    )
    # 标题
    title: Mapped[str] = mapped_column(String(128), nullable=False, comment="标题")
    # 封面图 URL
    cover_url: Mapped[str | None] = mapped_column(String(512), comment="封面图 URL")
    # 摘要
    summary: Mapped[str | None] = mapped_column(String(255), comment="摘要")
    # 正文（富文本 HTML）
    body: Mapped[str | None] = mapped_column(Text, comment="正文（富文本 HTML）")
    # 来源（转载标注）
    source: Mapped[str | None] = mapped_column(String(128), comment="来源")
    # 是否发布
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否发布")
    # 是否置顶/推荐
    is_top: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否置顶/推荐")
    # 发布时间（UTC）
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), comment="发布时间(UTC)")
    # 截止时间（UTC，可空）
    expire_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), comment="截止时间(UTC)")

    # 查询优化索引
    __table_args__ = (
        Index("ix_news_category_id", "category_id"),
        Index("ix_news_is_published", "is_published"),
        Index("ix_news_is_top", "is_top"),
        Index("ix_news_is_activate_published", "is_activate", "is_published", "published_at"),
    )
