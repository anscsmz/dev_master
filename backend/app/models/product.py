"""产品表（内容类）：前台产品中心核心实体。

外键：space_id / series_id 均 RESTRICT（主数据被引用禁止删除）。
- publish_status：业务发布状态 on_sale/off_shelf/draft（与 is_activate 总开关并存）。
- is_top：置顶（仅影响排序，不参与可见性）。
- 前台可见规则（数据库设计文档 §1.5）：is_activate=TRUE 且 publish_status='on_sale'。
唯一：product_no。CHECK：publish_status。索引：space_id/series_id/publish_status/is_top/is_activate+sort。
"""
from __future__ import annotations

from sqlalchemy import Integer, Boolean, CheckConstraint, ForeignKey, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin
from app.models.enums import PRODUCT_DRAFT, PRODUCT_PUBLISH_STATUSES


class Product(AuditMixin):
    """产品实体。"""

    __tablename__ = "products"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 所属空间
    space_id: Mapped[int] = mapped_column(
        ForeignKey("spaces.id", ondelete="RESTRICT"), nullable=False, comment="所属空间"
    )
    # 所属系列
    series_id: Mapped[int] = mapped_column(
        ForeignKey("product_series.id", ondelete="RESTRICT"), nullable=False, comment="所属系列"
    )
    # 产品编号（唯一）
    product_no: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, comment="产品编号")
    # 产品名称
    name: Mapped[str] = mapped_column(String(128), nullable=False, comment="产品名称")
    # 产品描述（富文本）
    description: Mapped[str | None] = mapped_column(Text, comment="产品描述（富文本）")
    # 规格参数（JSON）
    spec_params: Mapped[dict | None] = mapped_column(JSON, comment="规格参数 JSON")
    # 封面图 URL
    cover_url: Mapped[str | None] = mapped_column(String(512), comment="封面图片 URL")
    # 其它图片 URL 数组（JSON）
    other_images: Mapped[list | None] = mapped_column(JSON, comment="其它图片 URL（JSON 数组）")
    # 发布状态
    publish_status: Mapped[str] = mapped_column(
        String(16), nullable=False, default=PRODUCT_DRAFT, comment="发布状态 on_sale/off_shelf/draft"
    )
    # 是否置顶
    is_top: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否置顶（影响排序）")
    # 排序
    sort: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="排序值，小在前")

    # 发布状态约束 + 查询优化索引
    __table_args__ = (
        CheckConstraint(f"publish_status IN {PRODUCT_PUBLISH_STATUSES}", name="ck_products_publish_status"),
        Index("ix_products_space_id", "space_id"),
        Index("ix_products_series_id", "series_id"),
        Index("ix_products_publish_status", "publish_status"),
        Index("ix_products_is_top", "is_top"),
        Index("ix_products_is_activate_sort", "is_activate", "sort"),
    )
