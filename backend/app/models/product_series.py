"""风格系列表（分类/配置类）：如 现代简约/轻奢/新中式/北欧/工业风/胡桃禮。

被 products.series_id 引用（RESTRICT）。唯一：name。
"""
from __future__ import annotations

from sqlalchemy import Integer, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class ProductSeries(AuditMixin):
    """风格系列实体。"""

    __tablename__ = "product_series"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 系列名称（唯一）
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, comment="系列名（现代简约/轻奢…）")
    # 排序，小在前
    sort: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="排序值，小在前")
