"""简历表（业务交互类）：访客投递的简历，关联招聘职位。

外键：job_id RESTRICT（删除职位被拦截，保护简历）。
注：delivered_at 原为 created_at，为避免与审计列冲突而重命名。
source：social/campus。status：pending/interview/hired/rejected。CHECK：status。
索引：job_id、status。
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Integer, CheckConstraint, DateTime, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AuditMixin
from app.models.enums import RESUME_PENDING, RESUME_SOURCES, RESUME_STATUSES


class Resume(AuditMixin):
    """简历实体。"""

    __tablename__ = "resumes"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # 应聘职位
    job_id: Mapped[int] = mapped_column(
        ForeignKey("jobs.id", ondelete="RESTRICT"), nullable=False, comment="应聘职位"
    )
    # 姓名
    name: Mapped[str] = mapped_column(String(64), nullable=False, comment="姓名")
    # 手机
    phone: Mapped[str] = mapped_column(String(20), nullable=False, comment="手机")
    # 邮箱
    email: Mapped[str | None] = mapped_column(String(128), comment="邮箱")
    # 简历附件 URL
    file_url: Mapped[str | None] = mapped_column(String(512), comment="简历附件 URL")
    # 来源 social/campus
    source: Mapped[str | None] = mapped_column(String(16), comment="来源 social/campus")
    # 简历状态
    status: Mapped[str] = mapped_column(String(16), default=RESUME_PENDING, nullable=False, comment="待筛/面试/录用/不合适")
    # 投递时间（UTC）
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), comment="投递时间(UTC)")

    # 约束 + 索引
    __table_args__ = (
        CheckConstraint(f"status IN {RESUME_STATUSES}", name="ck_resumes_status"),
        Index("ix_resumes_job_id", "job_id"),
        Index("ix_resumes_status", "status"),
    )
