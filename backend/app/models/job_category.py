"""招聘类别表（分类/配置类）：社会招聘 / 校园招聘。

被 jobs.category_id 引用（RESTRICT）。唯一：name。
"""
from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin


class JobCategory(AuditMixin):
    """招聘类别实体。"""

    __tablename__ = "job_categories"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 类别名称（唯一）
    name: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, comment="类别名（社会招聘/校园招聘）")
