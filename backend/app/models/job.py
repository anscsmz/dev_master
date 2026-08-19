"""招聘职位表（分类/配置类）：被简历投递（jobs 1—N resumes）。

外键：category_id RESTRICT；department_id SET NULL（删部门仅解除归属）。
status：业务发布状态 draft/published（与 is_activate 并存）。CHECK：status。
索引：category_id/department_id/status。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Integer, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin
from app.models.enums import JOB_DRAFT, JOB_STATUSES


class Job(AuditMixin):
    """招聘职位实体。"""

    __tablename__ = "jobs"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 招聘类别
    category_id: Mapped[int] = mapped_column(
        ForeignKey("job_categories.id", ondelete="RESTRICT"), nullable=False, comment="招聘类别"
    )
    # 职位名称
    title: Mapped[str] = mapped_column(String(128), nullable=False, comment="职位名称")
    # 用人部门（删部门置 NULL）
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, comment="用人部门"
    )
    # 工作地点
    location: Mapped[str | None] = mapped_column(String(64), comment="工作地点")
    # 类型（全职/兼职/实习）
    type: Mapped[str | None] = mapped_column(String(32), comment="类型")
    # 职位描述
    desc: Mapped[str | None] = mapped_column(Text, comment="职位描述")
    # 业务发布状态
    status: Mapped[str] = mapped_column(String(16), nullable=False, default=JOB_DRAFT, comment="草稿/发布")
    # 发布时间（UTC）
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), comment="发布时间(UTC)")

    # 状态约束 + 索引
    __table_args__ = (
        CheckConstraint(f"status IN {JOB_STATUSES}", name="ck_jobs_status"),
        Index("ix_jobs_category_id", "category_id"),
        Index("ix_jobs_department_id", "department_id"),
        Index("ix_jobs_status", "status"),
    )
