"""新案例表（内容类）：前台「新案例」展示。

前台可见性仅由 is_activate 控制（无独立发布状态）。图册/标签为 JSON。索引：is_activate+published_at。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Integer, DateTime, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class Case(AuditMixin):
    """案例实体。"""

    __tablename__ = "cases"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 案例标题
    title: Mapped[str] = mapped_column(String(128), nullable=False, comment="案例标题")
    # 封面
    cover: Mapped[str | None] = mapped_column(String(512), comment="封面")
    # 图册（JSON 数组）
    gallery: Mapped[list | None] = mapped_column(JSON, comment="图册")
    # 标签（风格/面积，JSON 数组）
    tags: Mapped[list | None] = mapped_column(JSON, comment="标签（风格/面积）")
    # 描述/亮点
    desc: Mapped[str | None] = mapped_column(Text, comment="描述/亮点")
    # 发布时间（UTC）
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), comment="发布时间(UTC)")
    # 排序
    sort: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="排序值，小在前")

    # 查询优化索引
    __table_args__ = (
        Index("ix_cases_is_activate_published", "is_activate", "published_at"),
    )
