"""空间维度表（分类/配置类）：如 客厅/卧室/餐厅/书房/儿童房/全屋定制。

被 products.space_id 引用（RESTRICT）。唯一：name。
"""
from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class Space(AuditMixin):
    """空间维度实体。"""

    __tablename__ = "spaces"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 空间名称（唯一）
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, comment="空间名（客厅/卧室…）")
