"""首页轮播表（分类/配置类）：前台首页 Banner。

前台可见性仅由 is_activate 控制。索引：is_activate+sort。
"""
from __future__ import annotations

from sqlalchemy import Integer, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class Banner(AuditMixin):
    """首页轮播实体。"""

    __tablename__ = "banners"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 图片 URL（上传或外链）
    image: Mapped[str] = mapped_column(String(512), nullable=False, comment="图片 URL")
    # 标题文案
    title: Mapped[str | None] = mapped_column(String(128), comment="标题文案")
    # 跳转链接（前台/外链）
    url: Mapped[str | None] = mapped_column(String(512), comment="跳转链接")
    # 排序，小在前
    sort: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="排序，小在前")

    # 查询优化索引
    __table_args__ = (
        Index("ix_banners_is_activate_sort", "is_activate", "sort"),
    )
