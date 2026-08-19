"""部门表（系统类）：支持多级结构，parent_id 自引用。

外键：departments.parent_id 自引用，ON DELETE RESTRICT（删除含子部门的父部门被拦截）。
唯一：name。
"""
from __future__ import annotations

from sqlalchemy import Integer, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import AuditMixin


class Department(AuditMixin):
    """部门实体：多级树通过 parent_id 自引用实现。"""

    __tablename__ = "departments"

    # 主键：64 位自增（PG BIGSERIAL / SQLite INTEGER AUTOINCREMENT）
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 部门名称（唯一）
    name: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, comment="部门名称")
    # 上级部门：自引用外键，顶层部门为 NULL
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="RESTRICT"),
        nullable=True,
        comment="上级部门；顶层为 NULL",
    )

    # 自引用关系：parent -> children（可选，便于树形查询）
    children = relationship(
        "Department",
        backref="parent",
        remote_side=[id],
        lazy="selectin",
    )
